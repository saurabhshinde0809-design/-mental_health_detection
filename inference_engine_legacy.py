import math
from logic.scoring_config import SCORING_CONFIG

class InferenceEngine:
    def __init__(self, config=None):
        # Load configuration
        self.config = config if config is not None else SCORING_CONFIG
        
        # Cache for maximum possible scores
        self._max_scores_cache = {}

    def calculate_scores(self, answers, question_db, **kwargs):
        """
        Calculates scores based on the weights in question_db.
        Enhanced with sigmoid normalization, clinical thresholds, and validation.
        
        Args:
            answers: dict {question_id: answer_value}
            question_db: dict (the full json content)
        
        Returns:
            dict with 'scores', 'predictions', 'contributors'
        """
        scores = {
            "Anxiety": 0, "Depression": 0, "Burnout": 0, 
            "Social Anxiety": 0, "Panic Disorder": 0, "Sleep Issues": 0, "Stress": 0
        }
        
        contributors = {k: [] for k in scores.keys()} # For XAI: What contributed to this score?
        
        questions = question_db.get("questions", {})
        
        # Apply User-Specific Learning Adjustments
        user_id = kwargs.get('user_id')
        adjustments = self._get_user_adjustments(user_id) if user_id else {}

        # STEP 1: Accumulate raw scores from answers
        for q_id, answer_value in answers.items():
            question_def = questions.get(q_id)
            if not question_def:
                continue
                
            # UNIVERSAL WEIGHT HANDLING
            # If the question has a 'weight' property, apply it if the answer is positive
            # For 'statement', positive is 'yes'. For other types, any selection is considered positive 
            
            is_positive = False
            if question_def.get("type") == "statement":
                is_positive = (answer_value == "yes")
            else:
                # For group_single etc, we assume if it's answered, it's a contributor
                is_positive = True 

            if is_positive and "weight" in question_def:
                weights = question_def.get("weight", {})
                for category, weight_val in weights.items():
                    if category in scores:
                        # Apply dampening/amplification factor from learning profile
                        adj_factor = adjustments.get(category, 1.0)
                        final_weight = weight_val * adj_factor
                        
                        scores[category] += final_weight
                        if final_weight > 0:
                            contributors[category].append({
                                "factor": f"{question_def.get('text')}",
                                "weight": final_weight
                            })
            
            # LOGIC FOR LEGACY/STANDARD OPTIONS (If weights are inside options)
            if "options" in question_def:
                for opt in question_def.get("options", []):
                    if isinstance(opt, dict) and opt.get("value") == answer_value:
                        if "weight" in opt:
                            weights = opt.get("weight", {})
                            for category, weight_val in weights.items():
                                if category in scores:
                                    # Apply dampening/amplification factor from learning profile
                                    adj_factor = adjustments.get(category, 1.0)
                                    final_weight = weight_val * adj_factor
                                    
                                    scores[category] += final_weight
                                    if final_weight > 0:
                                        contributors[category].append({
                                            "factor": f"{question_def.get('text')} ({opt.get('text')})",
                                            "weight": final_weight
                                        })

        # STEP 2: Normalize scores using sigmoid transformation
        normalized_results = []
        for cat, raw_score in scores.items():
            # Calculate maximum possible score for this condition
            max_possible = self._calculate_max_possible_score(question_db, cat)
            
            # Apply sigmoid normalization
            probability = self._normalize_score(raw_score, max_possible, cat)
            
            # Cap at 100 and floor at 0
            probability = min(100, max(0, probability))
            
            # Include ALL conditions (even with low scores) to show complete picture
            # Sort contributors for this category
            top_contributors = sorted(contributors[cat], key=lambda x: x['weight'], reverse=True)
            
            normalized_results.append({
                "condition": cat,
                "probability": round(probability, 1),
                "severity": self._get_severity(probability, cat),
                "contributors": [c['factor'] for c in top_contributors[:3]]
            })
        
        # Sort by probability (descending)
        normalized_results.sort(key=lambda x: x['probability'], reverse=True)
        
        # Filter to only show significant findings (probability > 5)
        # This prevents showing conditions with essentially zero scores
        significant_results = [r for r in normalized_results if r['probability'] > 5]
        
        # If no significant results, show top 3 anyway to provide feedback
        if not significant_results:
            significant_results = normalized_results[:3]
        
        top_prob = significant_results[0]["probability"] if significant_results else 0
        status = self._get_status_color(top_prob)
        
        # Calculate Confidence Score (Simple heuristic: signal strength vs noise)
        confidence_score = 85 # Base high confidence
        if len(significant_results) > 1:
            # If top two are close, confidence drops (ambiguous symptoms)
            diff = significant_results[0]['probability'] - significant_results[1]['probability']
            if diff < 15: confidence_score -= 20
        if top_prob < 30: confidence_score -= 10 # Low signal is harder to be sure about
        
        # Ensure confidence is bounded
        confidence_score = max(0, min(100, confidence_score))
        
        # --- EXPLAINABILITY & TREND ANALYSIS ---
        explanation_data = {
            "summary": "Based on your current responses.",
            "factors": [],
            "history_note": "First assessment recorded.",
            "trend_direction": "New"
        }
        
        # Get top contributors from the calculation loop
        if significant_results:
            top_cond = significant_results[0]['condition']
            top_factors = significant_results[0]['contributors']
            explanation_data['factors'] = top_factors
            
            if top_prob > 15:
                explanation_data['summary'] = f"Your responses indicate elevated {top_cond} levels, driven by {', '.join(top_factors[:2]).lower()}."
            else:
                explanation_data['summary'] = "Your responses suggest overall emotional stability with minor concerns."

        if user_id and significant_results:
            try:
                from models import UserMentalProfile
                profile = UserMentalProfile.query.filter_by(user_id=user_id).first()
                
                if profile:
                    top_cond = significant_results[0]['condition']
                    
                    # 1. Compare with dominant condition
                    if profile.dominant_condition == top_cond:
                        explanation_data['trend_direction'] = "Persistent"
                        explanation_data['history_note'] = f"Consistent with your history of {top_cond}."
                        
                        # Check severity trend
                        if profile.severity_trend and len(profile.severity_trend) > 0:
                            last_entry = profile.severity_trend[-1]
                            last_score = last_entry.get('score', 0) * 100
                            
                            diff = top_prob - last_score
                            if diff > 10:
                                explanation_data['trend_direction'] = "Worsening"
                                explanation_data['history_note'] = "Symptoms have intensified since last check-in."
                            elif diff < -10:
                                explanation_data['trend_direction'] = "Improving"
                                explanation_data['history_note'] = "You are showing positive improvement."
                            else:
                                explanation_data['trend_direction'] = "Stable"
                                explanation_data['history_note'] = "Severity has remained stable."
                    
                    elif profile.dominant_condition:
                        explanation_data['trend_direction'] = "Shift"
                        explanation_data['history_note'] = f"Shift from previous {profile.dominant_condition} patterns."
                        
            except Exception as e:
                print(f"Explainability Error: {e}")
            
        return {
            "predictions": significant_results,
            "status": status,
            "confidence_score": confidence_score,
            "raw_scores": scores,
            "explanation": explanation_data['summary'] + " " + explanation_data['history_note'], # Legacy string
            "explanation_data": explanation_data # New structured object
        }

    def _get_user_adjustments(self, user_id):
        """
        Fetch weight multipliers from UserLearningProfile.
        """
        try:
            from models import UserLearningProfile
            profiles = UserLearningProfile.query.filter_by(user_id=user_id).all()
            return {p.condition: p.weight_adjustment for p in profiles}
        except:
            return {}

    def _get_severity(self, score, condition=None):
        """
        Map scores to clinical severity levels using evidence-based thresholds.
        
        Args:
            score: Normalized score (0-100)
            condition: Condition name (optional, uses default if not provided)
        
        Returns:
            str: Severity level
        """
        # Get thresholds for this condition
        thresholds = self.config["severity_thresholds"].get(
            condition,
            {"Minimal": 0, "Mild": 25, "Moderate": 50, "Severe": 75}  # Default
        )
        
        # Sort thresholds by value (descending) to find the right level
        sorted_levels = sorted(thresholds.items(), key=lambda x: x[1], reverse=True)
        
        for level, threshold in sorted_levels:
            if score >= threshold:
                return level
        
        return "Minimal"

    def _get_status_color(self, score):
        if score > 75: return "Red"
        if score > 50: return "Orange"
        if score > 25: return "Yellow"
        return "Green"
    
    def _calculate_max_possible_score(self, question_db, condition):
        """
        Calculate the maximum possible score for a given condition.
        This sums all positive weights across all questions.
        
        Args:
            question_db: Full question database
            condition: Condition name (e.g., "Anxiety", "Depression")
        
        Returns:
            float: Maximum possible score
        """
        # Check cache first
        if condition in self._max_scores_cache:
            return self._max_scores_cache[condition]
        
        max_score = 0
        questions = question_db.get("questions", {})
        
        for q_id, question_def in questions.items():
            # Check question-level weights
            if "weight" in question_def:
                weights = question_def.get("weight", {})
                if condition in weights:
                    weight_val = weights[condition]
                    if weight_val > 0:
                        max_score += weight_val
            
            # Check option-level weights
            if "options" in question_def:
                max_option_weight = 0
                for opt in question_def.get("options", []):
                    if isinstance(opt, dict) and "weight" in opt:
                        weights = opt.get("weight", {})
                        if condition in weights:
                            weight_val = weights[condition]
                            if weight_val > max_option_weight:
                                max_option_weight = weight_val
                
                max_score += max_option_weight
        
        # Cache the result
        self._max_scores_cache[condition] = max_score
        return max_score
    
    def _normalize_score(self, raw_score, max_possible, condition):
        """
        Transform raw weighted scores into calibrated 0-100 values using sigmoid function.
        
        Args:
            raw_score: Raw accumulated score
            max_possible: Maximum possible score for this condition
            condition: Condition name
        
        Returns:
            float: Normalized score (0-100)
        """
        if max_possible == 0:
            return 0
        
        # Calculate score as percentage of maximum possible
        score_ratio = (raw_score / max_possible) * 100
        
        # Apply sigmoid transformation for realistic distribution
        # sigmoid(x) = 100 / (1 + e^(-k*(x - m)))
        # where k = steepness, m = midpoint
        midpoint = self.config["normalization"]["sigmoid_midpoint"]
        steepness = self.config["normalization"]["sigmoid_steepness"]
        
        normalized = 100 / (1 + math.exp(-steepness * (score_ratio - midpoint)))
        
        # Ensure bounds [0, 100]
        return min(100, max(0, normalized))

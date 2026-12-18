import numpy as np
import os
import json
from logic.neural_network import SimpleMLP
from logic.scoring_config import SCORING_CONFIG


class NeuralInferenceEngine:
    def __init__(self, model_path=None, questions_path=None):
        self.config = SCORING_CONFIG
        self.categories = [
            "Anxiety", "Depression", "Burnout",
            "Social Anxiety", "Panic Disorder", "Sleep Issues", "Stress"
        ]

        # Paths
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.model_path = model_path or os.path.join(base_dir, "data", "neural_weights.json")
        self.questions_path = questions_path or os.path.join(base_dir, "data", "questions.json")

        # Load questions for feature mapping
        try:
            with open(self.questions_path, 'r', encoding='utf-8') as f:
                self.question_db = json.load(f)
        except Exception as e:
            print(f"Warning: Could not load questions file: {e}")
            self.question_db = {"questions": {}, "flow_order": []}

        self.question_ids = sorted(self.question_db["questions"].keys())
        self.input_size = len(self.question_ids)
        self.output_size = len(self.categories)

        # Load or initialize model — validate dimensions match
        self.model = self._load_validated_model()

    def _load_validated_model(self):
        """Load model only if its dimensions match current question set."""
        model = SimpleMLP.load_weights(self.model_path)
        if model is not None:
            if model.input_size == self.input_size and model.output_size == self.output_size:
                return model
            else:
                print(
                    f"Neural model dimension mismatch (expected {self.input_size}→{self.output_size}, "
                    f"got {model.input_size}→{model.output_size}). Re-initializing."
                )
        # Initialize fresh skeleton
        model = SimpleMLP(self.input_size, 64, self.output_size)
        return model

    def _get_feature_vector(self, answers):
        """Convert answers dict to numerical feature vector aligned to current question IDs."""
        features = np.zeros((1, self.input_size))
        questions = self.question_db["questions"]

        for i, q_id in enumerate(self.question_ids):
            if q_id in answers:
                val = answers[q_id]
                q_def = questions.get(q_id, {})
                q_type = q_def.get("type", "")

                if q_type == "statement":
                    if val == "yes":
                        features[0, i] = 1.0
                    elif val == "no":
                        features[0, i] = 0.0
                    else:  # "dk" → uncertain
                        features[0, i] = 0.3
                elif q_type == "group_single":
                    options = q_def.get("options", [])
                    for opt_idx, opt in enumerate(options):
                        if opt.get("value") == val or opt.get("val") == val:
                            features[0, i] = (opt_idx + 1) / max(len(options), 1)
                            break
                else:
                    features[0, i] = 0.5

        return features

    def _rule_based_scores(self, answers):
        """
        Reliable fallback scoring using question weights from questions.json.
        This produces meaningful scores even when the neural net is untrained.
        """
        questions = self.question_db["questions"]
        raw = {cat: 0.0 for cat in self.categories}
        max_possible = {cat: 0.0 for cat in self.categories}

        for q_id, val in answers.items():
            q_def = questions.get(q_id, {})
            q_type = q_def.get("type", "")

            # Determine answer weight multiplier
            multiplier = 0.0
            if q_type == "statement":
                if val == "yes":
                    multiplier = 1.0
                elif val == "dk":
                    multiplier = 0.4
                # "no" = 0
            elif q_type == "group_single":
                options = q_def.get("options", [])
                for opt in options:
                    if opt.get("value") == val or opt.get("val") == val:
                        opt_weight = opt.get("weight", {})
                        for cat, w in opt_weight.items():
                            if cat in raw:
                                raw[cat] += w
                        multiplier = None  # Already applied
                        break

            if multiplier is not None:
                # Apply question-level weights
                q_weights = q_def.get("weight", {})
                for cat, w in q_weights.items():
                    if cat in raw:
                        raw[cat] += w * multiplier

            # Track max possible for normalization
            q_weights = q_def.get("weight", {})
            for cat, w in q_weights.items():
                if cat in max_possible and w > 0:
                    max_possible[cat] += w

        # Normalize to 0-100
        normalized = {}
        for cat in self.categories:
            max_val = max_possible.get(cat, 1.0)
            if max_val <= 0:
                max_val = 1.0
            score = (raw.get(cat, 0.0) / max_val) * 100.0
            normalized[cat] = min(100.0, max(0.0, score))

        return normalized

    def _is_model_trained(self):
        """Check if the saved model file exists and has valid dimensions."""
        if not os.path.exists(self.model_path):
            return False
        try:
            with open(self.model_path, 'r') as f:
                data = json.load(f)
            return (
                data.get("input_size") == self.input_size and
                data.get("output_size") == self.output_size
            )
        except Exception:
            return False

    def calculate_scores(self, answers, question_db=None, **kwargs):
        """
        Calculates scores using rule-based engine (always reliable) blended
        with neural network output when the model is properly trained.
        """
        if not answers:
            # No answers yet — return zeroed result
            return self._empty_result()

        # Update question_db if a new one was provided
        if question_db and question_db != self.question_db:
            self.question_db = question_db
            self.question_ids = sorted(self.question_db["questions"].keys())
            self.input_size = len(self.question_ids)
            self.model = self._load_validated_model()

        # Always compute rule-based scores (reliable ground-truth)
        rule_scores = self._rule_based_scores(answers)

        # Try neural network if model is trained and dims match
        nn_scores = None
        if self._is_model_trained() and self.model.input_size == self.input_size:
            try:
                X = self._get_feature_vector(answers)
                raw_output = self.model.forward(X)[0]
                nn_scores = {cat: float(raw_output[i]) * 100
                             for i, cat in enumerate(self.categories)}
            except Exception as e:
                print(f"Neural forward pass failed: {e}")
                nn_scores = None

        # Blend: 60% rule-based + 40% neural (if available)
        scores = {}
        for cat in self.categories:
            r = rule_scores.get(cat, 0.0)
            if nn_scores:
                n = nn_scores.get(cat, 0.0)
                scores[cat] = round(0.6 * r + 0.4 * n, 1)
            else:
                scores[cat] = round(r, 1)

        # Build predictions list
        predictions = []
        for cat in self.categories:
            prob = scores[cat]
            predictions.append({
                "condition": cat,
                "probability": round(prob, 1),
                "severity": self._get_severity(prob, cat),
                "contributors": self._get_contributors(answers, cat)
            })

        # Sort by probability descending
        predictions.sort(key=lambda x: x['probability'], reverse=True)

        # Filter to significant (>5%) or keep top 3
        significant = [r for r in predictions if r['probability'] > 5]
        if not significant:
            significant = predictions[:3]

        top_prob = significant[0]["probability"] if significant else 0
        status = self._get_status_color(top_prob)
        confidence_score = self._calculate_confidence(significant)

        return {
            "predictions": significant,
            "status": status,
            "confidence_score": confidence_score,
            "raw_scores": scores,
            "explanation": self._generate_explanation(significant)
        }

    def _empty_result(self):
        return {
            "predictions": [],
            "status": "Green",
            "confidence_score": 50,
            "raw_scores": {cat: 0 for cat in self.categories},
            "explanation": "No data yet."
        }

    def _get_severity(self, score, condition):
        thresholds = self.config["severity_thresholds"].get(
            condition,
            {"Minimal": 0, "Mild": 25, "Moderate": 50, "Severe": 75}
        )
        sorted_levels = sorted(thresholds.items(), key=lambda x: x[1], reverse=True)
        for level, threshold in sorted_levels:
            if score >= threshold:
                return level
        return "Minimal"

    def _get_status_color(self, score):
        if score > 70:
            return "Red"
        if score > 45:
            return "Orange"
        if score > 20:
            return "Yellow"
        return "Green"

    def _calculate_confidence(self, results):
        if not results:
            return 50
        base_confidence = 85
        if len(results) > 1:
            diff = results[0]['probability'] - results[1]['probability']
            if diff < 10:
                base_confidence -= 15
        return max(40, min(98, base_confidence))

    def _get_contributors(self, answers, category):
        """Identify key answers that influenced this category based on question weights."""
        contributors = []
        questions = self.question_db["questions"]

        for q_id, val in answers.items():
            q_def = questions.get(q_id)
            if not q_def:
                continue

            # Check direct question weights
            weight = q_def.get("weight", {}).get(category, 0)
            if weight > 0:
                if val == "yes" or (q_def.get("type") != "statement"):
                    label = q_def.get("text", q_id)
                    contributors.append(label)

            # Check option-level weights
            if q_def.get("type") == "group_single":
                for opt in q_def.get("options", []):
                    if (opt.get("value") == val or opt.get("val") == val):
                        opt_w = opt.get("weight", {}).get(category, 0)
                        if opt_w > 0:
                            label = q_def.get("text", q_id)
                            if label not in contributors:
                                contributors.append(label)

        return contributors[:3]

    def _generate_explanation(self, results):
        if not results:
            return "Analysis inconclusive."
        top = results[0]
        if top['probability'] < 15:
            return "Your responses suggest overall emotional stability with minimal concerns."
        return (
            f"Analysis indicates a {top['severity'].lower()} level of {top['condition']}, "
            f"primarily influenced by the symptom patterns identified in your responses."
        )

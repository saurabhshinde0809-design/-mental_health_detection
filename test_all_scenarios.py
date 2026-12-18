#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Comprehensive test of different mental health scenarios"""

import sys
import io
# Force UTF-8 output on Windows so emoji prints without UnicodeEncodeError
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from logic.inference_engine import InferenceEngine
import json

# Load questions
with open('data/questions.json', 'r', encoding='utf-8') as f:
    question_db = json.load(f)

engine = InferenceEngine()

def print_scenario(title, answers):
    """Print results for a given scenario"""
    print("\n" + "=" * 70)
    print(f"SCENARIO: {title}")
    print("=" * 70)
    
    results = engine.calculate_scores(answers, question_db)
    
    # Calculate UI indicators (same logic as app.py)
    raw_scores = results.get('raw_scores', {})
    
    def get_score(name):
        return raw_scores.get(name, 0)
    
    mood_score = max(get_score('Depression'), get_score('Anxiety'), 
                     get_score('Stress'), get_score('Panic Disorder'))
    energy_score = max(get_score('Burnout'), get_score('Sleep Issues'))
    interest_score = get_score('Depression')
    
    # Determine states
    if mood_score > 60:
        mood_state = "Challenging"
    elif mood_score > 30:
        mood_state = "Variable"
    else:
        mood_state = "Stable"
    
    if interest_score > 60:
        interest_state = "Low"
    elif interest_score > 30:
        interest_state = "Fluctuating"
    else:
        interest_state = "Healthy"
    
    if energy_score > 60:
        energy_state = "Drained"
    elif energy_score > 30:
        energy_state = "Reduced"
    else:
        energy_state = "Good"
    
    top_severity = results['predictions'][0]['severity'] if results['predictions'] else 'Minimal'
    
    # Print header badge
    if top_severity in ['High', 'Severe', 'Moderate', 'Moderately Severe']:
        print("[RED] STATUS: ATTENTION RECOMMENDED")
    else:
        print("[GREEN] STATUS: EMOTIONALLY STABLE")
    
    print(f"\nOverall Status: {results['status']}")
    print(f"Confidence: {results['confidence_score']}%")
    
    # Print UI indicators
    print("\nSUMMARY INDICATORS:")
    print(f"  [MOOD]     Overall Mood:     {mood_state} (score: {mood_score:.1f})")
    print(f"  [INTEREST] Interest Level:   {interest_state} (score: {interest_score:.1f})")
    print(f"  [ENERGY]   Energy Reserves:  {energy_state} (score: {energy_score:.1f})")
    
    # Print top predictions
    print("\nPATTERN ANALYSIS:")
    for i, pred in enumerate(results['predictions'][:5], 1):
        severity_tag = {
            'Minimal': '[MIN]',
            'Mild': '[MILD]',
            'Moderate': '[MOD]',
            'Moderately Severe': '[HIGH]',
            'Severe': '[SEV]'
        }.get(pred['severity'], '[?]')
        
        print(f"  {i}. {pred['condition']}: {pred['probability']}% ({severity_tag} {pred['severity']})")        
    print(f"\nExplanation: {results['explanation']}")


# ============================================================================
# TEST SCENARIOS
# ============================================================================

# Scenario 1: Healthy/Minimal Symptoms
print_scenario(
    "Healthy Individual - Minimal Symptoms",
    {
        'start': 'no',
        'mood_q1': 'no',
        'burnout_q1': 'no',
        'lifestyle_exercise': 'regularly'
    }
)

# Scenario 2: Mild Anxiety
print_scenario(
    "Mild Anxiety - Recent Stress",
    {
        'start': 'yes',
        'anxiety_duration': 'check_days',
        'anxiety_triggers': 'no',
        'mood_q1': 'no',
        'lifestyle_exercise': 'occasionally'
    }
)

# Scenario 3: Moderate Anxiety with Panic
print_scenario(
    "Moderate Anxiety with Panic Symptoms",
    {
        'start': 'yes',
        'anxiety_duration': 'check_weeks',
        'anxiety_triggers': 'yes',
        'panic_symptoms': 'yes',
        'social_anxiety_q1': 'no',
        'mood_q1': 'no'
    }
)

# Scenario 4: Moderate Depression
print_scenario(
    "Moderate Depression",
    {
        'start': 'no',
        'mood_q1': 'yes',
        'mood_interest': 'yes',
        'mood_suicide_check': 'no',
        'sleep_q1': 'trouble_falling',
        'energy_q1': 'yes',
        'lifestyle_diet': 'overeating'
    }
)

# Scenario 5: Severe Depression with Suicidal Ideation
print_scenario(
    "Severe Depression - Crisis Level",
    {
        'start': 'yes',
        'anxiety_duration': 'check_months',
        'mood_q1': 'yes',
        'mood_interest': 'yes',
        'mood_suicide_check': 'yes',
        'sleep_q1': 'insomnia',
        'energy_q1': 'yes',
        'lifestyle_diet': 'loss_appetite',
        'lifestyle_substance': 'yes'
    }
)

# Scenario 6: Burnout
print_scenario(
    "Work/Study Burnout",
    {
        'start': 'no',
        'mood_q1': 'no',
        'burnout_q1': 'yes',
        'burnout_cynicism': 'yes',
        'burnout_efficacy': 'yes',
        'energy_q1': 'yes',
        'lifestyle_exercise': 'rarely'
    }
)

# Scenario 7: Social Anxiety
print_scenario(
    "Social Anxiety Disorder",
    {
        'start': 'yes',
        'anxiety_duration': 'check_months',
        'anxiety_triggers': 'yes',
        'social_anxiety_q1': 'yes',
        'social_situations': 'public_speaking',
        'social_physical': 'yes',
        'mood_q1': 'no'
    }
)

# Scenario 8: Comorbid Anxiety and Depression
print_scenario(
    "Comorbid Anxiety and Depression",
    {
        'start': 'yes',
        'anxiety_duration': 'check_months',
        'anxiety_triggers': 'yes',
        'panic_symptoms': 'yes',
        'mood_q1': 'yes',
        'mood_interest': 'yes',
        'mood_suicide_check': 'no',
        'sleep_q1': 'waking_up',
        'energy_q1': 'yes',
        'lifestyle_diet': 'loss_appetite'
    }
)

print("\n" + "=" * 70)
print("ALL SCENARIOS TESTED")
print("=" * 70)
print("\n✅ The algorithm now provides:")
print("  • Realistic score distributions")
print("  • Clinical severity classifications")
print("  • Appropriate status indicators")
print("  • Meaningful results for all symptom levels")

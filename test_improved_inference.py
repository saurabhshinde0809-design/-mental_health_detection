#!/usr/bin/env python
"""Quick test of the improved inference engine"""

from logic.neural_inference_engine import NeuralInferenceEngine
import json

# Load questions
with open('data/questions.json', 'r', encoding='utf-8') as f:
    question_db = json.load(f)

# Test Case 1: Moderate anxiety
print("=" * 60)
print("TEST CASE 1: Moderate Anxiety Symptoms")
print("=" * 60)

test_answers_1 = {
    'start': 'yes',  # Anxious/worried
    'anxiety_duration': 'check_weeks',  # More than 2 weeks
    'anxiety_triggers': 'yes',  # Panic triggers
    'mood_q1': 'no'  # Not depressed
}

engine = NeuralInferenceEngine()
results = engine.calculate_scores(test_answers_1, question_db)

print(f'Status: {results["status"]}')
print(f'Confidence: {results["confidence_score"]}%')
print(f'\nTop Predictions:')
for pred in results['predictions'][:5]:
    print(f'  {pred["condition"]}: {pred["probability"]}% ({pred["severity"]})')
print(f'\nExplanation: {results["explanation"]}')

# Test Case 2: Minimal symptoms (emotionally stable)
print("\n" + "=" * 60)
print("TEST CASE 2: Minimal Symptoms (Emotionally Stable)")
print("=" * 60)

test_answers_2 = {
    'start': 'no',  # Not anxious
    'mood_q1': 'no',  # Not depressed
    'burnout_q1': 'no'  # Not burned out
}

results2 = engine.calculate_scores(test_answers_2, question_db)

print(f'Status: {results2["status"]}')
print(f'Confidence: {results2["confidence_score"]}%')
print(f'\nTop Predictions:')
for pred in results2['predictions'][:5]:
    print(f'  {pred["condition"]}: {pred["probability"]}% ({pred["severity"]})')
print(f'\nExplanation: {results2["explanation"]}')

# Test Case 3: Severe depression
print("\n" + "=" * 60)
print("TEST CASE 3: Severe Depression Symptoms")
print("=" * 60)

test_answers_3 = {
    'start': 'no',
    'mood_q1': 'yes',  # Depressed
    'mood_interest': 'yes',  # Lost interest
    'mood_suicide_check': 'yes',  # Suicidal thoughts
    'sleep_q1': 'insomnia',  # Severe insomnia
    'energy_q1': 'yes',  # Fatigued
    'lifestyle_diet': 'loss_appetite'  # Loss of appetite
}

results3 = engine.calculate_scores(test_answers_3, question_db)

print(f'Status: {results3["status"]}')
print(f'Confidence: {results3["confidence_score"]}%')
print(f'\nTop Predictions:')
for pred in results3['predictions'][:5]:
    print(f'  {pred["condition"]}: {pred["probability"]}% ({pred["severity"]})')
print(f'\nExplanation: {results3["explanation"]}')

print("\n" + "=" * 60)
print("TESTS COMPLETED")
print("=" * 60)

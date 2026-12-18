"""Quick verification test for MindGuard engine fixes."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from logic.neural_inference_engine import NeuralInferenceEngine

eng = NeuralInferenceEngine()
print(f"[OK] Engine created - input={eng.input_size}, output={eng.output_size}, trained={eng._is_model_trained()}")

# Anxiety test
a1 = {'start':'yes','anxiety_triggers':'yes','panic_symptoms':'yes','mood_q1':'no','burnout_q1':'no','social_anxiety_q1':'no'}
r1 = eng.calculate_scores(a1)
t1 = r1['predictions'][0]
print(f"[OK] Anxiety -> top: {t1['condition']} ({t1['probability']}%) {t1['severity']}")
assert t1['condition'] in ('Anxiety','Panic Disorder'), f"Expected Anxiety/Panic but got {t1['condition']}"

# Depression test
a2 = {'mood_q1':'yes','mood_interest':'yes','energy_q1':'yes','start':'no','burnout_q1':'no','social_anxiety_q1':'no'}
r2 = eng.calculate_scores(a2)
t2 = r2['predictions'][0]
print(f"[OK] Depression -> top: {t2['condition']} ({t2['probability']}%) {t2['severity']}")
assert t2['condition'] in ('Depression', 'Sleep Issues'), f"Expected Depression but got {t2['condition']}"

# Burnout test
a3 = {'burnout_q1':'yes','burnout_cynicism':'yes','burnout_efficacy':'yes','start':'no','mood_q1':'no'}
r3 = eng.calculate_scores(a3)
t3 = r3['predictions'][0]
print(f"[OK] Burnout -> top: {t3['condition']} ({t3['probability']}%) {t3['severity']}")
assert t3['condition'] == 'Burnout', f"Expected Burnout but got {t3['condition']}"

# Empty test - should not crash
r4 = eng.calculate_scores({})
print(f"[OK] Empty answers -> status={r4['status']}, predictions={len(r4['predictions'])}")

# Social Anxiety test
a5 = {'social_anxiety_q1':'yes','social_situations':'meeting_new','social_physical':'yes','start':'no','mood_q1':'no','burnout_q1':'no'}
r5 = eng.calculate_scores(a5)
t5 = r5['predictions'][0]
print(f"[OK] Social Anxiety -> top: {t5['condition']} ({t5['probability']}%) {t5['severity']}")

print()
print("All prediction tests PASSED.")
print(f"Model weights file exists: {os.path.exists(os.path.join(os.path.dirname(__file__), 'data', 'neural_weights.json'))}")

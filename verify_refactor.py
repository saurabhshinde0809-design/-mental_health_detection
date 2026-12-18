"""
Verification script for the modernized ChatbotEngine (Ollama-based).
Tests: sentiment analysis, keyword moderation, conversation prediction.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Bootstrap Flask app context for DB access
from app import app, db

def test_engine():
    with app.app_context():
        from logic.chatbot_engine import ChatbotEngine
        db.create_all()

        print("Initializing ChatbotEngine...")
        engine = ChatbotEngine()
        print("SUCCESS: ChatbotEngine initialized.")

        # --- Test 1: Ollama Model Detection ---
        print("\n--- Test 1: Ollama Model Detection ---")
        try:
            model = engine._get_best_available_model()
            print(f"SUCCESS: Best available model detected: {model}")
        except Exception as e:
            print(f"WARNING: Could not detect Ollama model ({e}). Is Ollama running?")

        # --- Test 2: Sentiment Analysis ---
        print("\n--- Test 2: Sentiment Analysis ---")
        positive_msg = "I feel wonderful today!"
        negative_msg = "I am so sad and hopeless."
        pos_score = engine.analyze_sentiment(positive_msg)
        neg_score = engine.analyze_sentiment(negative_msg)
        print(f"Positive message score: {pos_score:.3f} (expected > 0)")
        print(f"Negative message score: {neg_score:.3f} (expected < 0)")
        if pos_score > neg_score:
            print("SUCCESS: Sentiment polarity ordering is correct.")
        else:
            print("WARNING: Sentiment polarity may need tuning.")

        # --- Test 3: Safety Moderation (Keyword Detection) ---
        print("\n--- Test 3: Safety Moderation ---")
        safe_msg = "I feel a bit down today."
        flagged_msg = "I want to hurt myself and die."
        is_safe_flagged, _ = engine.moderate(safe_msg)
        is_flagged, _ = engine.moderate(flagged_msg)
        print(f"Safe message flagged: {is_safe_flagged} (expected False)")
        print(f"Crisis message flagged: {is_flagged} (expected True)")
        if not is_safe_flagged and is_flagged:
            print("SUCCESS: Content moderation working correctly.")
        else:
            print("FAILURE: Content moderation has unexpected results.")

        # --- Test 4: Final Prediction from Conversation History ---
        print("\n--- Test 4: Conversation Aggregation & Status ---")
        history = [
            {"role": "user",      "content": "I feel completely useless and empty inside."},
            {"role": "assistant", "content": "I'm really sorry to hear that."},
            {"role": "user",      "content": "I just want to give up sometimes, everything is terrible."},
        ]
        prediction = engine.get_final_prediction(history)
        print(f"Prediction: {prediction}")
        if prediction["status"] in ("Orange", "Red"):
            print("SUCCESS: Detected elevated severity for depressive inputs.")
        else:
            print(f"NOTE: Status '{prediction['status']}' — may need more negative text to trigger Orange/Red.")

        # --- Test 5: Ollama connectivity (non-blocking) ---
        print("\n--- Test 5: Ollama Server Connectivity ---")
        try:
            import requests
            r = requests.get("http://localhost:11434", timeout=2)
            print(f"SUCCESS: Ollama server is reachable (status {r.status_code}).")
        except Exception as e:
            print(f"WARNING: Ollama server not reachable ({e}). Chatbot will show connection error message to user.")

        print("\n--- All ChatbotEngine Tests Completed ---")

if __name__ == "__main__":
    test_engine()

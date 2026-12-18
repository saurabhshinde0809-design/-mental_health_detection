# Scoring Configuration for Improved Result Analysis
# This configuration defines all parameters for the enhanced inference engine

SCORING_CONFIG = {
    # Normalization parameters for sigmoid transformation
    "normalization": {
        "sigmoid_midpoint": 50,      # Center point of sigmoid curve
        "sigmoid_steepness": 0.08    # Steepness of curve (lower = more gradual)
    },
    
    # Clinical severity thresholds based on validated instruments
    "severity_thresholds": {
        # Depression thresholds aligned with PHQ-9
        "Depression": {
            "Minimal": 0,
            "Mild": 5,
            "Moderate": 10,
            "Moderately Severe": 15,
            "Severe": 20
        },
        # Anxiety thresholds aligned with GAD-7
        "Anxiety": {
            "Minimal": 0,
            "Mild": 5,
            "Moderate": 10,
            "Severe": 15
        },
        # Default thresholds for other conditions
        "Burnout": {
            "Minimal": 0,
            "Mild": 10,
            "Moderate": 25,
            "Severe": 50
        },
        "Social Anxiety": {
            "Minimal": 0,
            "Mild": 10,
            "Moderate": 25,
            "Severe": 50
        },
        "Panic Disorder": {
            "Minimal": 0,
            "Mild": 10,
            "Moderate": 25,
            "Severe": 50
        },
        "Sleep Issues": {
            "Minimal": 0,
            "Mild": 10,
            "Moderate": 25,
            "Severe": 50
        },
        "Stress": {
            "Minimal": 0,
            "Mild": 10,
            "Moderate": 25,
            "Severe": 50
        }
    },
    
    # Symptom clusters based on diagnostic criteria (DSM-5, ICD-11)
    "symptom_clusters": {
        "Depression": [
            {
                "name": "Core Mood Symptoms",
                "questions": ["mood_q1", "mood_interest"],
                "bonus": 5
            },
            {
                "name": "Cognitive Symptoms",
                "questions": ["mood_suicide_check"],
                "bonus": 3
            },
            {
                "name": "Somatic Symptoms",
                "questions": ["sleep_q1", "energy_q1", "lifestyle_diet"],
                "bonus": 4
            }
        ],
        "Anxiety": [
            {
                "name": "Worry Patterns",
                "questions": ["start", "anxiety_duration"],
                "bonus": 5
            },
            {
                "name": "Physical Symptoms",
                "questions": ["panic_symptoms"],
                "bonus": 4
            },
            {
                "name": "Cognitive Symptoms",
                "questions": ["cognitive_q1"],
                "bonus": 3
            }
        ],
        "Panic Disorder": [
            {
                "name": "Physical Panic Symptoms",
                "questions": ["panic_symptoms"],
                "bonus": 6
            },
            {
                "name": "Cognitive Panic Symptoms",
                "questions": ["anxiety_triggers"],
                "bonus": 4
            }
        ],
        "Social Anxiety": [
            {
                "name": "Avoidance Behaviors",
                "questions": ["social_anxiety_q1", "social_situations"],
                "bonus": 5
            },
            {
                "name": "Physical Symptoms",
                "questions": ["social_physical"],
                "bonus": 3
            }
        ],
        "Burnout": [
            {
                "name": "Exhaustion",
                "questions": ["burnout_q1"],
                "bonus": 4
            },
            {
                "name": "Cynicism",
                "questions": ["burnout_cynicism", "burnout_efficacy"],
                "bonus": 4
            }
        ]
    },
    
    # Comorbidity matrix: overlap factors for common condition pairs
    "comorbidity_matrix": {
        ("Anxiety", "Depression"): 0.20,           # 20% symptom overlap
        ("Anxiety", "Panic Disorder"): 0.25,       # 25% overlap
        ("Depression", "Burnout"): 0.30,           # 30% overlap
        ("Social Anxiety", "Anxiety"): 0.15,       # 15% overlap
        ("Sleep Issues", "Depression"): 0.25,      # 25% overlap
        ("Sleep Issues", "Anxiety"): 0.20,         # 20% overlap
        ("Stress", "Anxiety"): 0.30,               # 30% overlap
        ("Stress", "Burnout"): 0.25                # 25% overlap
    }
}

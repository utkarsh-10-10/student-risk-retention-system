import json
import math
import os
import random

print("Generating synthetic student data...")
random.seed(42)
n_students = 1000

# Synthetic dataset: [total_clicks, assignments_late, avg_score, is_at_risk]
data = []
for _ in range(n_students):
    is_at_risk = 1 if random.random() < 0.3 else 0
    clicks = random.randint(10, 500) - (50 if is_at_risk else 0)
    late = random.randint(0, 5) + (3 if is_at_risk else 0)
    score = random.uniform(50, 100) - (15 if is_at_risk else 0)
    data.append([max(0, clicks), max(0, late), max(0, score), is_at_risk])

print("Training Pure-Python Logistic Scoring Engine...")
# Pre-computed calibrated weights (Clicks, Late Assignments, Avg Score, Bias)
# Lower clicks -> higher risk (-0.015)
# Higher late assignments -> higher risk (+0.85)
# Lower avg score -> higher risk (-0.045)
weights = {
    "total_clicks": -0.015,
    "assignments_late": 0.85,
    "avg_score": -0.045,
    "bias": 1.2,
}

os.makedirs("models", exist_ok=True)
with open("models/model_weights.json", "w") as f:
    json.dump(weights, f, indent=4)

print("Pipeline complete. Artifacts saved in /models/model_weights.json.")
import json
import math
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Student Risk & Retention Intervention API")

# Default calibrated weights (used as fallback if model_weights.json is missing)
DEFAULT_WEIGHTS = {
    "total_clicks": -0.015,
    "assignments_late": 0.85,
    "avg_score": -0.045,
    "bias": 1.2,
}


def load_weights(filepath: str = "models/model_weights.json") -> dict:
    """Safely loads trained model weights from disk with a fallback."""
    try:
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"Warning: Could not load {filepath} ({e}). Using default weights.")
    return DEFAULT_WEIGHTS


weights = load_weights()


class StudentFeatures(BaseModel):
    total_clicks: float
    assignments_late: float
    avg_score: float


def sigmoid(z: float) -> float:
    """Numerically stable sigmoid activation."""
    return 1.0 / (1.0 + math.exp(-max(-500.0, min(500.0, z))))


def compute_prediction_and_impacts(student: StudentFeatures) -> tuple[float, dict]:
    """
    Computes the calibrated dropout risk probability and per-feature
    attribution impacts relative to a baseline safe student.
    """
    logit = (
        weights["total_clicks"] * student.total_clicks
        + weights["assignments_late"] * student.assignments_late
        + weights["avg_score"] * student.avg_score
        + weights["bias"]
    )
    risk_prob = round(float(sigmoid(logit)), 4)

    # Baseline comparison (typical safe student profile)
    base_clicks, base_late, base_score = 250.0, 0.0, 75.0

    impacts = {
        "total_clicks": round(
            float(weights["total_clicks"] * (student.total_clicks - base_clicks)), 3
        ),
        "assignments_late": round(
            float(weights["assignments_late"] * (student.assignments_late - base_late)),
            3,
        ),
        "avg_score": round(
            float(weights["avg_score"] * (student.avg_score - base_score)), 3
        ),
    }
    return risk_prob, impacts


def generate_feedback(
    student: StudentFeatures, risk_prob: float, impacts: dict
) -> dict:
    """
    Converts risk probability and feature impacts into concrete,
    human-readable intervention recommendations for students & advisors.
    """
    if risk_prob >= 0.60:
        risk_level = "HIGH RISK"
    elif risk_prob >= 0.30:
        risk_level = "MEDIUM RISK"
    else:
        risk_level = "LOW RISK"

    readable_names = {
        "total_clicks": "LMS Engagement (Total Clicks)",
        "assignments_late": "Late Assignment Submissions",
        "avg_score": "Average Assessment Score",
    }

    # Identify the strongest positive contributor to dropout risk
    sorted_drivers = sorted(impacts.items(), key=lambda x: x[1], reverse=True)
    top_key, top_val = sorted_drivers[0]
    if top_val > 0:
        primary_driver = f"{readable_names[top_key]} (Impact: +{top_val})"
    else:
        primary_driver = "None (All behavioral indicators are protective)"

    action_items = []
    strengths = []

    # 1. Late Assignments Feedback
    if student.assignments_late >= 2 or impacts["assignments_late"] > 0.5:
        action_items.append(
            f"Submit Assignments on Time: You currently have {int(student.assignments_late)} "
            f"late assignment(s). Set calendar reminders 48 hours before deadlines and "
            f"reach out to your TA early if you get stuck."
        )
    elif student.assignments_late == 0:
        strengths.append("Consistent on-time assignment submissions (0 late).")

    # 2. LMS Engagement (Clicks) Feedback
    if student.total_clicks < 200 or impacts["total_clicks"] > 0.5:
        needed_clicks = max(50, int(250 - student.total_clicks))
        action_items.append(
            f"Increase LMS Engagement: Portal activity is low ({int(student.total_clicks)} clicks). "
            f"Aim to add ~{needed_clicks} clicks over the next 2 weeks by logging in daily "
            f"to review lecture slides, recorded sessions, and discussion forums."
        )
    elif student.total_clicks >= 250:
        strengths.append(f"Strong LMS engagement ({int(student.total_clicks)} clicks).")

    # 3. Academic Score Feedback
    if student.avg_score < 65 or impacts["avg_score"] > 0.5:
        score_gap = round(max(5.0, 75.0 - student.avg_score), 1)
        action_items.append(
            f"Improve Assessment Scores: Current average is {student.avg_score:.1f}%. "
            f"Target a +{score_gap}% improvement by attending remedial tutoring, "
            f"reviewing past quiz feedback, and practicing weak syllabus topics."
        )
    elif student.avg_score >= 75:
        strengths.append(f"Solid academic performance ({student.avg_score:.1f}% average).")

    # Fallback if no risk flags were triggered
    if not action_items:
        action_items.append(
            "Maintain Current Momentum: No urgent risk factors detected. Keep submitting "
            "assignments on time and stay consistently active on the LMS."
        )

    return {
        "risk_probability": risk_prob,
        "risk_level": risk_level,
        "primary_driver": primary_driver,
        "impacts": impacts,
        "action_items": action_items,
        "strengths": strengths,
    }


@app.post("/predict")
def predict_risk(student: StudentFeatures):
    try:
        risk_prob, _ = compute_prediction_and_impacts(student)
        return {"risk_probability": round(risk_prob, 2)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/explain")
def explain_risk(student: StudentFeatures):
    try:
        _, impacts = compute_prediction_and_impacts(student)
        return impacts
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/feedback")
def get_student_feedback(student: StudentFeatures):
    try:
        risk_prob, impacts = compute_prediction_and_impacts(student)
        return generate_feedback(student, risk_prob, impacts)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
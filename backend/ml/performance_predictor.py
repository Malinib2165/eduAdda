from pathlib import Path
from typing import Dict, List
import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = BASE_DIR / "artifacts"
FEATURES = ["attendance_pct", "assignment_ratio", "prev_avg_score", "study_hours_weekly"]


def predict_performance(attendance_pct: float, assignment_ratio: float, subject_scores: Dict[str, float], study_hours_weekly: float = 8.0) -> Dict:
    reg_path = ARTIFACTS_DIR / "performance_regressor.joblib"
    clf_path = ARTIFACTS_DIR / "risk_classifier.joblib"
    if not reg_path.exists() or not clf_path.exists():
        from ml.train_performance import train_all
        train_all()

    reg = joblib.load(reg_path)
    clf = joblib.load(clf_path)

    scores = list(subject_scores.values()) if subject_scores else [70.0]
    avg_score = float(np.mean(scores))
    X = pd.DataFrame([{
        "attendance_pct": float(attendance_pct),
        "assignment_ratio": float(assignment_ratio),
        "prev_avg_score": avg_score,
        "study_hours_weekly": float(study_hours_weekly),
    }])[FEATURES]

    pred = float(np.clip(reg.predict(X)[0], 0.0, 100.0))
    risk = str(clf.predict(X)[0])
    weak: List[str] = [k for k, v in subject_scores.items() if float(v) < 65.0]
    recs: List[str] = []
    if attendance_pct < 75:
        recs.append("Improve attendance above 75%.")
    if assignment_ratio < 0.8:
        recs.append("Complete assignments consistently before deadlines.")
    if weak:
        recs.append(f"Prioritize revision for: {', '.join(weak)}.")
    if not recs:
        recs.append("Keep up steady weekly study and mock tests.")

    return {
        "predicted_score": round(pred, 2),
        "average_score": round(avg_score, 2),
        "risk_level": risk,
        "weak_subjects": weak,
        "recommendations": recs,
        "chart_data": [{"subject": k, "score": v} for k, v in subject_scores.items()],
    }
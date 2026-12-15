from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "datasets" / "student_performance.csv"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
FEATURES = ["attendance_pct", "assignment_ratio", "prev_avg_score", "study_hours_weekly"]


def train_all():
    df = pd.read_csv(DATA_PATH)
    X = df[FEATURES]
    X_tr, X_te, y_reg_tr, y_reg_te, y_clf_tr, y_clf_te = train_test_split(
        X, df["next_term_score"], df["risk_label"], test_size=0.25, random_state=42
    )

    reg = Pipeline([("scaler", StandardScaler()), ("rf", RandomForestRegressor(n_estimators=100, random_state=42))])
    reg.fit(X_tr, y_reg_tr)
    reg_preds = reg.predict(X_te)

    clf = Pipeline([("scaler", StandardScaler()), ("rf", RandomForestClassifier(n_estimators=100, random_state=42))])
    clf.fit(X_tr, y_clf_tr)
    clf_preds = clf.predict(X_te)

    joblib.dump(reg, ARTIFACTS_DIR / "performance_regressor.joblib")
    joblib.dump(clf, ARTIFACTS_DIR / "risk_classifier.joblib")
    print(f"MAE={mean_absolute_error(y_reg_te, reg_preds):.2f} | R2={r2_score(y_reg_te, reg_preds):.3f} | Acc={accuracy_score(y_clf_te, clf_preds):.2%}")


if __name__ == "__main__":
    train_all()
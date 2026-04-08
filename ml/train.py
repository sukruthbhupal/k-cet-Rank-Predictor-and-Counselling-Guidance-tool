import os
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

MODEL_DIR = Path(__file__).parent
MODEL_PATH = MODEL_DIR / "model.pkl"
os.makedirs(MODEL_DIR, exist_ok=True)

rng = np.random.default_rng(42)
N = 5000
physics = rng.integers(0, 61, size=N)
chemistry = rng.integers(0, 61, size=N)
maths = rng.integers(0, 61, size=N)
kcet_score = physics + chemistry + maths
board_pct = np.clip((kcet_score / 180) * 100 + rng.normal(0, 5, size=N), 0, 100)

base = 200000 - (kcet_score * 900) - (board_pct * 300)
noise = rng.normal(0, 3500, size=N)
rank = np.clip((base + noise).astype(int), 1, 200000)

df = pd.DataFrame({
    "kcet_score": kcet_score,
    "board_percentage": board_pct,
    "physics_marks": physics,
    "chemistry_marks": chemistry,
    "math_marks": maths,
    "rank": rank
})

X = df[["kcet_score", "board_percentage", "physics_marks", "chemistry_marks", "math_marks"]].values
y = df["rank"].values

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.15, random_state=42)

model = RandomForestRegressor(n_estimators=150, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)

preds = model.predict(X_test)
mae = mean_absolute_error(y_test, preds)
print(f"Trained RandomForestRegressor — MAE: {mae:.1f}")

with open(MODEL_PATH, "wb") as f:
    pickle.dump(model, f)
print(f"Saved model to {MODEL_PATH}")
# train_model.py
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor

# ================= LOAD DATA =================
df = pd.read_csv("data/cleaned_weather_water_data.csv")
df["date"] = pd.to_datetime(df["date"])

# ================= FEATURE ENGINEERING =================
df = df.sort_values("date")

df["usage_lag_1"] = df["usage_liters"].shift(1)
df["usage_lag_7"] = df["usage_liters"].shift(7)
df["rolling_mean_7"] = df["usage_liters"].rolling(7).mean()
df["rolling_mean_14"] = df["usage_liters"].rolling(14).mean()

df["dayofweek"] = df["date"].dt.dayofweek
df["month"] = df["date"].dt.month

# Drop rows with NaNs from lag features
df = df.dropna()

# ================= PREPARE FEATURES =================
X = df.drop(columns=["usage_liters", "date", "zone_name"])
X = pd.get_dummies(X, columns=["zone"])

y = df["usage_liters"]

# ================= TRAIN MODEL =================
model = RandomForestRegressor(
    n_estimators=300,
    max_depth=12,
    random_state=42,
    n_jobs=-1
)

model.fit(X, y)

# ================= SAVE MODEL =================
joblib.dump(model, "models/water_demand_model.pkl")
joblib.dump(list(X.columns), "models/model_features.pkl")

print("✅ Model retrained successfully")
print("Features used:", len(X.columns))

import pandas as pd
import joblib
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error

df = pd.read_csv("data/final_featured_data.csv")

X = df.drop(columns=['usage_liters', 'date', 'zone_name'])
y = df['usage_liters']

X = pd.get_dummies(X, columns=['zone'], drop_first=True)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, shuffle=False
)

model = XGBRegressor(
    n_estimators=300,
    learning_rate=0.05,
    max_depth=6,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42
)

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

print("MAE:", mean_absolute_error(y_test, y_pred))
rmse = mean_squared_error(y_test, y_pred) ** 0.5
print("RMSE:", rmse)


joblib.dump(model, "models/water_demand_model.pkl")
joblib.dump(X.columns.tolist(), "models/model_features.pkl")

print("Model saved successfully")

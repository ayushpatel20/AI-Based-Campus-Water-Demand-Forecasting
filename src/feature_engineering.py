import pandas as pd

df = pd.read_csv("data/cleaned_weather_water_data.csv")
df['date'] = pd.to_datetime(df['date'])
df = df.sort_values(['zone', 'date']).reset_index(drop=True)

df['usage_lag_1'] = df.groupby('zone')['usage_liters'].shift(1)
df['usage_lag_7'] = df.groupby('zone')['usage_liters'].shift(7)

df['rolling_mean_7'] = (
    df.groupby('zone')['usage_liters']
    .rolling(7)
    .mean()
    .reset_index(0, drop=True)
)

df['rolling_mean_14'] = (
    df.groupby('zone')['usage_liters']
    .rolling(14)
    .mean()
    .reset_index(0, drop=True)
)

df['dayofweek'] = df['date'].dt.dayofweek
df['month'] = df['date'].dt.month

df.dropna(inplace=True)

df.to_csv("data/final_featured_data.csv", index=False)
print("Feature engineering completed")

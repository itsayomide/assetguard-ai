import pandas as pd
from prophet import Prophet

def build_market_history(base_rent: float, growth_rate: float):
    years = ["2020", "2021", "2022", "2023", "2024"]

    rents = [
        round(base_rent / ((1 + growth_rate) ** 4), 2),
        round(base_rent / ((1 + growth_rate) ** 3), 2),
        round(base_rent / ((1 + growth_rate) ** 2), 2),
        round(base_rent / (1 + growth_rate), 2),
        round(base_rent, 2),
    ]

    return pd.DataFrame({
        "ds": pd.to_datetime(years),
        "y": rents
    })

def forecast_rent(df_clean: pd.DataFrame, periods: int = 2):
    model = Prophet()
    model.fit(df_clean)

    future = model.make_future_dataframe(periods=periods, freq="Y")
    forecast = model.predict(future)

    return forecast
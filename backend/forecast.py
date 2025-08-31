import numpy as np
import pandas as pd
from typing import Dict
from sklearn.preprocessing import MinMaxScaler
from sklearn.neural_network import MLPRegressor

# --- Przygotowanie serii ---
def _prep_series(df: pd.DataFrame) -> pd.Series:
    """Czyści dane: usuwa NaN, ustawia index na rok (int), sortuje."""
    s = df.dropna(subset=["value"]).set_index("date")["value"].sort_index()
    s.index = s.index.astype(int)
    return s

# --- Holt-Winters (dla porównania / awaryjnie) ---
from statsmodels.tsa.holtwinters import ExponentialSmoothing

def holt_forecast(df: pd.DataFrame, horizon: int = 5) -> pd.DataFrame:
    s = _prep_series(df)
    if s.size < 5:
        return None

    start_year = int(s.index.max()) + 1
    model = ExponentialSmoothing(s, trend="add", seasonal=None, damped_trend=True,
                                 initialization_method="estimated")
    fit = model.fit(optimized=True, use_brute=True)
    fc = fit.forecast(horizon)

    hist = s.reset_index()
    hist.columns = ["date", "value"]
    hist["type"] = "actual"

    fut = pd.DataFrame({
        "date": list(range(start_year, start_year + horizon)),
        "value": fc.values,
        "type": "forecast"
    })
    return pd.concat([hist, fut], ignore_index=True)

# --- AI: MLPRegressor ---
def mlp_forecast(df: pd.DataFrame, horizon: int = 5, n_lags: int = 3) -> pd.DataFrame:
    """Prognoza z użyciem lekkiego MLPRegressor (szybkie AI)."""
    s = _prep_series(df)
    if len(s) <= n_lags:
        return None  # za mało danych

    # Normalizacja
    scaler = MinMaxScaler()
    values = s.values.reshape(-1,1)
    scaled = scaler.fit_transform(values)

    # Tworzenie sekwencji X, y
    X, y = [], []
    for i in range(len(scaled) - n_lags):
        X.append(scaled[i:i+n_lags].flatten())
        y.append(scaled[i+n_lags])
    X = np.array(X)
    y = np.array(y).ravel()

    # Lekkie MLP
    model = MLPRegressor(hidden_layer_sizes=(16,), activation="relu",
                         solver="adam", max_iter=500, random_state=42)
    model.fit(X, y)

    # Prognozowanie krok po kroku
    last_seq = scaled[-n_lags:].flatten().reshape(1, -1)
    preds = []
    for _ in range(horizon):
        next_val = model.predict(last_seq)[0]
        preds.append(next_val)
        last_seq = np.roll(last_seq, -1)
        last_seq[0, -1] = next_val

    # Odwrotna transformacja
    preds = scaler.inverse_transform(np.array(preds).reshape(-1,1)).flatten()

    # Historia
    hist = s.reset_index()
    hist.columns = ["date", "value"]
    hist["type"] = "actual"

    start_year = int(s.index.max()) + 1
    fut = pd.DataFrame({
        "date": list(range(start_year, start_year + horizon)),
        "value": preds,
        "type": "forecast"
    })

    return pd.concat([hist, fut], ignore_index=True)

# --- Wrapper per country ---
def forecast_per_country(merged_df: pd.DataFrame, horizon: int = 5, method: str = "mlp") -> Dict[str, pd.DataFrame]:
    """
    Tworzy prognozy dla wielu krajów.
    method = "mlp" (AI) albo "holt" (klasyczna)
    """
    out = {}
    for iso, g in merged_df.groupby("countryiso3code"):
        if method == "holt":
            fdf = holt_forecast(g, horizon=horizon)
        else:
            fdf = mlp_forecast(g, horizon=horizon)
        if fdf is not None:
            out[iso] = fdf
    return out

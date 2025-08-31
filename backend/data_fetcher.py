from __future__ import annotations
import os
import requests
import pandas as pd
from typing import List

# Adres bazowy API Banku Światowego
WB_BASE = "https://api.worldbank.org/v2"

def _wb_get(url: str, params: dict, max_pages: int = 50) -> list:
    """Pobiera dane z API Banku Światowego (stronicowane odpowiedzi JSON)."""
    out = []  # lista wyników
    page = 1  # numer strony
    while page <= max_pages:
        # dodajemy parametr strony
        p = dict(params)
        p["page"] = page
        resp = requests.get(url, params=p, timeout=30)
        resp.raise_for_status()
        data = resp.json()

        # jeśli odpowiedź nie ma poprawnego formatu, przerywamy
        if not isinstance(data, list) or len(data) < 2:
            break

        meta, rows = data[0], data[1]
        out.extend(rows)

        # sprawdzamy, czy pobraliśmy już wszystkie strony
        total = meta.get("total", 0)
        per_page = meta.get("per_page", 0)
        if per_page * page >= total:
            break
        page += 1
    return out

def fetch_indicator(country_iso3: str, indicator_code: str, per_page: int = 20000) -> pd.DataFrame:
    """Pobiera dane dla jednego wskaźnika i jednego kraju.
    Zwraca DataFrame z kolumnami: country, countryiso3code, indicator, date, value.
    """
    url = f"{WB_BASE}/country/{country_iso3}/indicator/{indicator_code}"
    rows = _wb_get(url, {"format": "json", "per_page": per_page})

    # jeśli brak danych – zwróć pustą ramkę
    if not rows:
        return pd.DataFrame(columns=["country", "countryiso3code", "indicator", "date", "value"])

    # przetwarzanie danych do DataFrame
    df = pd.DataFrame([{
        "country": r.get("country", {}).get("value"),
        "countryiso3code": r.get("countryiso3code"),
        "indicator": r.get("indicator", {}).get("id"),
        "date": int(r.get("date")) if str(r.get("date")).isdigit() else None,
        "value": r.get("value")
    } for r in rows])

    # usunięcie pustych dat i sortowanie
    df = df.dropna(subset=["date"]).sort_values("date")
    return df

def cache_path(base_dir: str, country_iso3: str, indicator_code: str) -> str:
    """Tworzy bezpieczną ścieżkę pliku CSV dla kraju i wskaźnika."""
    safe = f"{country_iso3}_{indicator_code}".replace(".", "_")
    return os.path.join(base_dir, f"{safe}.csv")

def fetch_and_cache(country_iso3: str, indicator_code: str, data_dir: str = "data", force: bool = False) -> pd.DataFrame:
    """Pobiera dane wskaźnika i zapisuje w pliku CSV (cache).
    Jeśli plik istnieje i force=False – wczyta dane z pliku zamiast pobierać.
    """
    os.makedirs(data_dir, exist_ok=True)  # utworzenie katalogu na dane, jeśli nie istnieje
    path = cache_path(data_dir, country_iso3, indicator_code)

    # jeśli plik istnieje i nie wymuszono odświeżenia – wczytaj z pliku
    if (not force) and os.path.exists(path):
        return pd.read_csv(path)

    # w przeciwnym wypadku – pobierz z API i zapisz
    df = fetch_indicator(country_iso3, indicator_code)
    df.to_csv(path, index=False)
    return df

def merge_countries(indicator_code: str, countries: List[str], data_dir: str = "data", force: bool = False) -> pd.DataFrame:
    """Pobiera wskaźnik dla wielu krajów i scala je w jeden DataFrame."""
    frames = []
    for iso in countries:
        # pobranie i cache danych dla każdego kraju
        df = fetch_and_cache(iso, indicator_code, data_dir=data_dir, force=force)
        frames.append(df.assign(indicator=indicator_code))  # przypisanie wskaźnika (dla spójności)

    # jeśli brak danych – zwróć pustą ramkę
    if not frames:
        return pd.DataFrame(columns=["country", "countryiso3code", "indicator", "date", "value"])

    # scalanie wszystkich danych i sortowanie po kraju i dacie
    return pd.concat(frames, ignore_index=True).sort_values(["country", "date"])

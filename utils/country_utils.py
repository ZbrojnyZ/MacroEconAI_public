import requests
import pandas as pd

WB_BASE = "https://api.worldbank.org/v2"

# Minimalny słownik PL
PL_COUNTRY_NAMES = {
    "POL": "Polska",
    "DEU": "Niemcy",
    "FRA": "Francja",
    "ESP": "Hiszpania",
    "ITA": "Włochy",
    "PRT": "Portugalia",
    "NLD": "Holandia",
    "BEL": "Belgia",
    "AUT": "Austria",
    "CZE": "Czechy",
    "SVK": "Słowacja",
    "HUN": "Węgry",
    "LTU": "Litwa",
    "LVA": "Łotwa",
    "EST": "Estonia",
    "SWE": "Szwecja",
    "NOR": "Norwegia",
    "DNK": "Dania",
    "FIN": "Finlandia",
    "IRL": "Irlandia",
    "GBR": "Wielka Brytania",
    "UKR": "Ukraina",
    "ROU": "Rumunia",
    "BGR": "Bułgaria",
    "HRV": "Chorwacja",
    "SVN": "Słowenia",
    "SRB": "Serbia",
    "BIH": "Bośnia i Hercegowina",
    "MNE": "Czarnogóra",
    "MKD": "Macedonia Północna",
    "ALB": "Albania",
    "MDA": "Mołdawia",
    "BLR": "Białoruś",
    "RUS": "Rosja",
    "TUR": "Turcja",
    "GRC": "Grecja",
    "CHE": "Szwajcaria",
    "ISL": "Islandia",
    "USA": "Stany Zjednoczone",
    "CAN": "Kanada",
    "MEX": "Meksyk",
    "BRA": "Brazylia",
    "ARG": "Argentyna",
    "CHL": "Chile",
    "COL": "Kolumbia",
    "PER": "Peru",
    "URY": "Urugwaj",
    "PRY": "Paragwaj",
    "BOL": "Boliwia",
    "ECU": "Ekwador",
    "VEN": "Wenezuela",
    "CHN": "Chiny",
    "JPN": "Japonia",
    "KOR": "Korea Południowa",
    "PRK": "Korea Północna",
    "TWN": "Tajwan",
    "HKG": "Hongkong",
    "MAC": "Makau",
    "IND": "Indie",
    "IDN": "Indonezja",
    "THA": "Tajlandia",
    "VNM": "Wietnam",
    "PHL": "Filipiny",
    "MYS": "Malezja",
    "SGP": "Singapur",
    "PAK": "Pakistan",
    "BGD": "Bangladesz",
    "NPL": "Nepal",
    "LKA": "Sri Lanka",
    "AUS": "Australia",
    "NZL": "Nowa Zelandia",
    "EGY": "Egipt",
    "MAR": "Maroko",
    "DZA": "Algieria",
    "TUN": "Tunezja",
    "ZAF": "RPA",
    "NGA": "Nigeria",
    "ETH": "Etiopia",
    "KEN": "Kenia",
    "GHA": "Ghana",
    "CIV": "Wybrzeże Kości Słoniowej",
    "SEN": "Senegal",
    "TZA": "Tanzania",
    "UGA": "Uganda",
    "RWA": "Rwanda",
    "ZMB": "Zambia",
    "ZWE": "Zimbabwe",
    "AGO": "Angola",
    "CMR": "Kamerun",
    "COD": "DR Konga",
    "COG": "Kongo",
    "TCD": "Czad",
    "QAT": "Katar",
    "KWT": "Kuwejt",
    "OMN": "Oman",
    "BHR": "Bahrajn",
    "SAU": "Arabia Saudyjska",
    "ARE": "ZEA",
    "IRN": "Iran",
    "IRQ": "Irak",
    "ISR": "Izrael",
    "JOR": "Jordania",
    "LBN": "Liban"
}


def fetch_countries(include_aggregates=False):
    """
    Pobierz listę krajów z World Bank API.
    Zwraca DataFrame: id (ISO3), name (EN), name_pl (PL), region, incomeLevel.
    """
    params = {"format": "json", "per_page": 400}
    url = f"{WB_BASE}/country"
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    rows = []
    for c in data[1]:
        if (not include_aggregates) and c.get("region", {}).get("id") == "NA":
            continue
        iso3 = c["id"]
        en = c["name"]
        pl = PL_COUNTRY_NAMES.get(iso3, en)
        rows.append({
            "id": iso3,
            "name": en,
            "name_pl": pl,
            "region": c.get("region", {}).get("value"),
            "incomeLevel": c.get("incomeLevel", {}).get("value")
        })

    df = pd.DataFrame(rows).sort_values("name_pl").reset_index(drop=True)
    return df


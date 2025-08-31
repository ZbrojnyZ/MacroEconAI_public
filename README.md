# MacroEconAI

Aplikacja do analizy i porównywania wskaźników makroekonomicznych różnych krajów na podstawie danych z **World Bank API**.

## Funkcjonalności

* Pobieranie danych makroekonomicznych z World Bank API
* Zapisywanie danych w lokalnym folderze `/data`
* Interaktywny interfejs webowy oparty na **Streamlit**
* Porównywanie wskaźników pomiędzy krajami
* **Prognozowanie wartości wskaźników przy użyciu AI (MLPRegressor, scikit-learn)**
* Generowanie raportów PDF/Excel (moduł `report.py`)

## Struktura projektu

```
MacroEconAI/
│
├── assets/           
│   ├── Arial.TTF
│   └── Arial-Bold.TTF
│
├── backend/
│   ├── data_fetcher.py
│   ├── forecast.py
│   └── report.py
│
├── data/
│
├── utils/
│   ├── __init__.py
│   └── country_utils.py
│
├── app.py
│
├── README.md
├── DOCUMENTATION.md
├── requirements.txt
```

## Instalacja i uruchomienie

1. Sklonuj repozytorium:

   ```bash
   git clone https://github.com/ZbrojnyZ/MacroEconAI.git
   cd MacroEconAI
   ```

2. Utwórz wirtualne środowisko i zainstaluj zależności:

   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux/macOS
   venv\Scripts\activate      # Windows
   pip install -r requirements.txt
   ```

3. Uruchom aplikację:

   ```bash
   streamlit run app.py
   ```

## Przykład użycia

* Porównanie inflacji Polska vs Niemcy
* Analiza wzrostu PKB USA, Chin i Indii
* Prognozowanie inflacji lub PKB przy użyciu AI
* Generowanie raportów PDF z danymi makroekonomicznymi

## Technologie

* Python 3.10+
* Streamlit
* Pandas / NumPy
* Matplotlib / Plotly
* scikit-learn (MLPRegressor do prognoz AI)
* Statsmodels (klasyczne szereg czasowy: Holt-Winters)
* Requests / httpx
* ReportLab / openpyxl
* World Bank API

## Autor

Projekt stworzony przez Maksymiliana Zbroja

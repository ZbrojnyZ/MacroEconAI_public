# Dokumentacja techniczna projektu

**Nazwa projektu:** MacroEconAI  
**Autor:** Maksymilian Zbroja

---

## 1. Wstęp  

Projekt służy do **analizy i porównywania wskaźników makroekonomicznych** różnych krajów w oparciu o dane udostępniane przez **World Bank API**.  
Aplikacja umożliwia pobieranie i lokalne zapisywanie danych, prognozowanie wskaźników gospodarczych oraz generowanie raportów.

---

## 2. Architektura systemu  

```
Użytkownik → [Frontend: Streamlit (app.py)]
           → [Utils: country_utils.py]
           → [Backend: data_fetcher.py | forecast.py | report.py]
           → [World Bank API]
           → [Lokalny folder: /data]
```

- **Frontend (app.py)** – główny interfejs użytkownika (Streamlit).  
- **Utils (country_utils.py)** – funkcje pomocnicze do obsługi danych o krajach/wskaźnikach.  
- **Backend (data_fetcher.py, forecast.py, report.py)** – logika pobierania danych, prognozowania (AI i klasyczne metody) oraz generowania raportów.  
- **World Bank API** – zewnętrzne źródło danych makroekonomicznych.  
- **/data** – lokalne repozytorium danych.  

---

## 3. Technologie  

- **Python 3.10+**  
- **Streamlit** – interfejs użytkownika  
- **Requests / httpx** – komunikacja z API  
- **Pandas / NumPy** – analiza i transformacja danych  
- **Matplotlib / Plotly** – wizualizacje  
- **scikit-learn** – prognozowanie AI (MLPRegressor)  
- **Statsmodels** – klasyczne prognozy szeregów czasowych (Holt-Winters)  
- **ReportLab / Pillow** – generowanie raportów PDF  
- **World Bank API** – źródło danych  

---

## 4. Struktura katalogów  

```
MacroEconAI/
│
├── assets/                      # zasoby dodatkowe (np. czcionki do wykresów/raportów)
│   ├── Arial.TTF
│   └── Arial-Bold.TTF
│
├── backend/                     # logika backendowa
│   ├── data_fetcher.py           # pobieranie danych z World Bank API i zapis do /data
│   ├── forecast.py               # moduł prognozowania wskaźników makroekonomicznych
│   └── report.py                 # generowanie raportów na podstawie danych
│
├── data/                        # lokalna baza danych (pobrane wskaźniki w CSV)
│
├── utils/                       # funkcje pomocnicze
│   └── country_utils.py          # narzędzia do obsługi danych krajów i wskaźników
│
├── app.py                       # frontend Streamlit – główny interfejs użytkownika
│
├── README.md                    # podstawowy opis projektu
├── DOCUMENTATION.md             # dokumentacja techniczna
├── requirements.txt             # zależności projektu
```

---

## 5. Opis modułów  

### 5.1. backend/data_fetcher.py  
- Pobiera dane z **World Bank API**.  
- Obsługuje różne wskaźniki makroekonomiczne dla wybranych krajów.  
- Dane są zapisywane w folderze `/data` w formacie CSV.  

### 5.2. backend/forecast.py  
- Moduł prognozowania wartości wskaźników makroekonomicznych.  
- **Metody prognozowania:**  
  - **AI (MLPRegressor, scikit-learn)** – szybkie i stabilne przewidywanie wartości wskaźników.  
  - **Holt-Winters (statsmodels)** – klasyczna metoda analizy szeregów czasowych.  
- Zwraca przewidywane wartości na kolejne okresy i łączy je z historią danych.  

### 5.3. backend/report.py  
- Generuje raporty PDF podsumowujące dane.  
- Raporty zawierają wykresy i tabele danych.  

### 5.4. utils/country_utils.py  
- Funkcje pomocnicze do pracy z krajami i wskaźnikami.  
- Przykłady:  
  - mapowanie kodów ISO na nazwy państw,  
  - walidacja wejściowych danych o krajach/wskaźnikach.  

### 5.5. app.py  
- Frontend Streamlit:  
  - wybór krajów i wskaźników,  
  - analiza i wizualizacja danych,  
  - obsługa prognoz (AI lub Holt-Winters),  
  - obsługa raportów (PDF).  

---

## 6. Instrukcja instalacji i uruchomienia  

1. Sklonuj repozytorium:  
   ```bash
   git clone https://github.com/ZbrojnyZ/MacroEconAI.git
   cd MacroEconAI
   ```

2. Stwórz wirtualne środowisko i zainstaluj zależności:  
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

---

## 7. API World Bank – integracja  

- Endpoint bazowy: `http://api.worldbank.org/v2/`  
- Format odpowiedzi: JSON / XML  
- Przykład zapytania:  
  ```bash
  http://api.worldbank.org/v2/country/PL/indicator/NY.GDP.MKTP.CD?format=json
  ```
  → Zwraca dane o PKB (NY.GDP.MKTP.CD) dla Polski.  

---

## 8. Przykłady użycia  

- Porównanie inflacji (CPI) Polska vs Niemcy w latach 2000–2022.  
- Wizualizacja wzrostu PKB USA, Chin i Indii w ostatnich 30 latach.  
- Prognozowanie inflacji w Polsce na lata 2025–2030 przy użyciu AI (MLPRegressor).  
- Generowanie raportu PDF z danymi o bezrobociu we Francji i Hiszpani.
from datetime import datetime
import streamlit as st
import plotly.express as px

from backend.data_fetcher import merge_countries
from backend.forecast import forecast_per_country
from backend.report import generate_pdf_report
from utils.country_utils import fetch_countries

st.set_page_config(page_title="MacroEconAI", layout="wide")

st.title("MacroEconAI")
st.caption("Narzędzie do makroekonomicznej analizy krajów na podstawie danych World Bank")

INDICATORS = {
    "PKB (USD bieżące)": "NY.GDP.MKTP.CD",
    "PKB per capita (USD bieżące)": "NY.GDP.PCAP.CD",
    "Inflacja (CPI, % rocznie)": "FP.CPI.TOTL.ZG",
    "Bezrobocie (% siły roboczej)": "SL.UEM.TOTL.ZS",
    "Eksport dóbr i usług (USD)": "NE.EXP.GNFS.CD",
    "Import dóbr i usług (USD)": "NE.IMP.GNFS.CD",
    "Dług publiczny (% PKB)": "GC.DOD.TOTL.GD.ZS"
}

with st.sidebar:
    st.header("⚙️ Ustawienia")
    countries_df = fetch_countries(include_aggregates=False)
    # Mapy nazw
    iso_by_name_pl = dict(zip(countries_df["name_pl"], countries_df["id"]))
    name_pl_by_iso = dict(zip(countries_df["id"], countries_df["name_pl"]))

    selected_countries_pl = st.multiselect(
        "Wybierz kraje",
        options=countries_df["name_pl"].tolist(),
        default=["Polska", "Niemcy"]
    )

    indicator_label = st.selectbox("Wybierz wskaźnik", options=list(INDICATORS.keys()))
    indicator_code = INDICATORS[indicator_label]

    # Rok od–do (World Bank: zwykle 1960+)
    year_min = 1960
    year_max = datetime.now().year
    year_from, year_to = st.slider("Zakres lat", min_value=year_min, max_value=year_max, value=(1990, year_max))

    horizon = st.slider("Horyzont prognozy (lata)", 1, 10, 5)

    method = st.radio("Metoda prognozy", ["AI (MLP, szybki)", "Holt-Winters"], index=0)
    method_key = "mlp" if method.startswith("AI") else "holt"

    force_refresh = st.checkbox("Wymuś odświeżenie cache", value=False)
    run_button = st.button("Pobierz dane i przelicz")

st.markdown("---")

# --- Sekcja pobierania i przetwarzania danych ---
if run_button and selected_countries_pl and indicator_code.strip():
    iso_list = [iso_by_name_pl[n] for n in selected_countries_pl if n in iso_by_name_pl]
    with st.spinner("Pobieram dane z World Bank API..."):
        data = merge_countries(indicator_code.strip(), iso_list, data_dir="data", force=force_refresh)
    if data.empty:
        st.warning("Brak danych dla zadanych parametrów.")
        st.stop()

    # Zamiana nazw krajów na polskie
    data["country"] = data["countryiso3code"].map(name_pl_by_iso).fillna(data["country"])

    # Filtrowanie lat
    data = data[(data["date"] >= year_from) & (data["date"] <= year_to)]

    # Dodanie kolumny zmiany procentowej względem poprzedniego roku
    data = data.sort_values(["country", "date"])
    data["change_%"] = data.groupby("country")["value"].pct_change() * 100

    # Zapis do session_state
    st.session_state.data = data
    st.session_state.indicator_label = indicator_label

    # --- Wykres i tabela ---
    st.subheader("📈 Wykres porównawczy")
    fig = px.line(
        data.sort_values("date"), x="date", y="value", color="country",
        labels={"date": "Rok", "value": "Wartość", "country": "Kraj"},
        title=f"Wskaźnik: {indicator_label}"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("🧮 Tabela danych")
    st.dataframe(data, use_container_width=True)

    # --- Prognozy ---
    st.subheader("🔮 Prognozy gospodarcze")
    forecasts = forecast_per_country(data, horizon=horizon, method=method_key)
    st.session_state.forecasts = forecasts if forecasts else {}

    if not forecasts:
        st.info("Za mało danych do prognozowania.")
    else:
        tabs = st.tabs([f"{name_pl_by_iso.get(k, k)}" for k in forecasts.keys()])
        for tab, (iso, fdf) in zip(tabs, forecasts.items()):
            with tab:
                g = fdf.sort_values("date")
                g["segment"] = g["type"].map({"actual": "Historyczne", "forecast": "Prognoza"})

                # Dodanie kolumny zmiany procentowej
                g["change_%"] = g.groupby("segment")["value"].pct_change() * 100

                ffig = px.line(
                    g, x="date", y="value", color="segment",
                    labels={"date": "Rok", "value": "Wartość"},
                    title=f"{indicator_label} — {name_pl_by_iso.get(iso, iso)}"
                )
                st.plotly_chart(ffig, use_container_width=True)
                st.dataframe(g, use_container_width=True)

    # --- Generowanie PDF ---
    if st.session_state.get("forecasts") and st.session_state.get("data") is not None:
        st.subheader("📝 Raport PDF")

        # Jeden przycisk do generowania i pobrania
        pdf_file_name = f"Raport_{st.session_state.indicator_label}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        try:
            pdf_buffer = generate_pdf_report(
                st.session_state.indicator_label,
                st.session_state.data,
                st.session_state.forecasts,
                name_pl_by_iso
            )
            st.download_button(
                label="📥 Generuj i pobierz raport PDF A4",
                data=pdf_buffer,
                file_name=pdf_file_name,
                mime="application/pdf"
            )
        except Exception as e:
            st.error(f"Błąd generowania raportu: {e}")
else:
    st.info("Wybierz kraje (po polsku), wskaźnik z listy oraz zakres lat, następnie kliknij **Pobierz dane i przelicz**.")
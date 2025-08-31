from __future__ import annotations
from typing import Dict
import pandas as pd
from io import BytesIO
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors
import os


def generate_pdf_report(indicator_label: str, data: pd.DataFrame, forecasts: Dict[str, pd.DataFrame], name_map: Dict[str, str]) -> BytesIO:
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    margin = 2*cm

    # Rejestracja Arial z folderu ../assets
    project_root = os.path.dirname(os.path.dirname(__file__))  # cofamy się o jeden katalog z backend
    assets_dir = os.path.join(project_root, "assets")
    pdfmetrics.registerFont(TTFont("Arial", os.path.join(assets_dir, "Arial.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-Bold", os.path.join(assets_dir, "Arial-Bold.ttf")))

    # Nagłówek
    c.setFont("Arial-Bold", 16)
    c.drawString(margin, height - margin, f"Raport makroekonomiczny MacroEconAI: {indicator_label}")
    c.setFont("Arial", 10)

    # Przedział czasowy danych historycznych
    min_year = int(data['date'].min())
    max_year = int(data['date'].max())

    # Maksymalna długość prognozy
    max_forecast_year = max(
        (fdf['date'].max() for fdf in forecasts.values()),
        default=max_year
    )
    forecast_years = max_forecast_year - max_year

    c.drawString(
        margin,
        height - margin - 14,
        f"Dane historyczne: {min_year}–{max_year}, Prognoza: {forecast_years} lat"
    )

    # Ostatnie wartości
    latest = (data.dropna(subset=["value"])
              .sort_values(["country", "date"])
              .groupby("country", as_index=False)
              .tail(1)[["country", "date", "value"]])

    c.setFont("Arial-Bold", 12)
    y_pos = height - margin - 50
    c.drawString(margin, y_pos, "Ostatnie dostępne wartości:")
    y_pos -= 20
    c.setFont("Arial", 10)
    for _, row in latest.iterrows():
        c.drawString(margin, y_pos, f"{row['country']}: {row['value']:.2f} ({int(row['date'])})")
        y_pos -= 14
        if y_pos < 100:
            c.showPage()
            y_pos = height - margin
    y_pos -= 20

    # Wspólny wykres porównawczy
    if y_pos < 250:  # nowa strona jeśli brakuje miejsca
        c.showPage()
        y_pos = height - margin

    c.setFont("Arial-Bold", 12)
    c.drawString(margin, y_pos, "Porównanie krajów:")
    y_pos -= 14

    fig, ax = plt.subplots(figsize=(7,4))
    for country, g in data.groupby("country"):
        g = g.sort_values("date")
        ax.plot(g["date"], g["value"], label=country)
    ax.set_title(f"{indicator_label} — porównanie krajów")
    ax.set_xlabel("Rok")
    ax.set_ylabel("Wartość")
    ax.legend()
    fig.tight_layout()

    img_buffer = BytesIO()
    fig.savefig(img_buffer, format="PNG", dpi=150)
    plt.close(fig)
    img_buffer.seek(0)

    c.drawImage(ImageReader(img_buffer), margin, y_pos - 250,
                width=width - 2*margin, height=250, preserveAspectRatio=True)
    y_pos -= 270

    # Prognozy + tabelka
    for iso, fdf in forecasts.items():
        if y_pos < 280:
            c.showPage()
            y_pos = height - margin
        g = fdf.sort_values("date")
        c.setFont("Arial-Bold", 12)
        c.drawString(margin, y_pos, f"Prognoza wskaźnika dla {name_map.get(iso, iso)}")
        y_pos -= 14

        # wykres
        fig, ax = plt.subplots(figsize=(7,4))
        hist = g[g['type'] == 'actual']
        fc = g[g['type'] == 'forecast']
        if not hist.empty:
            ax.plot(hist['date'], hist['value'], label='Historyczne')
        if not fc.empty:
            ax.plot(fc['date'], fc['value'], linestyle='--', label='Prognoza')
        ax.set_title(f"{indicator_label} - {name_map.get(iso, iso)}")
        ax.set_xlabel('Rok')
        ax.set_ylabel('Wartość')
        ax.legend()
        fig.tight_layout()

        img_buffer = BytesIO()
        fig.savefig(img_buffer, format='PNG', dpi=150)
        plt.close(fig)
        img_buffer.seek(0)

        c.drawImage(ImageReader(img_buffer), margin, y_pos - 200,
                    width=width - 2*margin, height=200, preserveAspectRatio=True)
        y_pos -= 210

        # tabelka z prognozami i zmianą %
        hist_last = g[g['type'] == 'actual'].sort_values('date').tail(1)
        previous_value = hist_last['value'].values[0] if not hist_last.empty else None

        fc = g[g['type'] == 'forecast'].sort_values('date')
        if not fc.empty:
            table_data = [["Rok", "Prognozowana wartość", "Zmiana (%)"]]
            for _, row in fc.iterrows():
                value = row['value']
                if previous_value is None:
                    change = "-"
                else:
                    change_val = ((value - previous_value) / previous_value) * 100
                    change = f"{change_val:.1f}%"
                table_data.append([str(int(row["date"])), f"{value:.2f}", change])
                previous_value = value  # aktualizujemy dla kolejnego wiersza

            table = Table(table_data, colWidths=[2.5 * cm, 4 * cm, 4 * cm])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Arial"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ]))

            w, h = table.wrapOn(c, width - 2 * margin, height)
            table.drawOn(c, margin, y_pos - h)
            y_pos -= h + 20

    c.save()
    buffer.seek(0)
    return buffer

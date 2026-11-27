import json
import os
import tempfile
import pandas as pd
from fpdf import FPDF
import matplotlib.pyplot as plt


def limpiar_texto_pdf(texto):
    if texto is None:
        return "-"
    return str(texto).encode("latin-1", "replace").decode("latin-1")


class PDFReporteReal(FPDF):
    def header(self):
        self.set_font("Arial", "B", 14)
        self.set_fill_color(30, 60, 90)
        self.set_text_color(255, 255, 255)
        self.cell(0, 12, "  REPORTE EJECUTIVO DE DATOS REALES DE OPERACION", ln=True, fill=True)
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "I", 9)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Pagina {self.page_no()}", align="C")


def procesar_datos_reales():
    archivo_json = "datos_transporte.json"
    temp_dir = tempfile.gettempdir()

    if not os.path.exists(archivo_json):
        print("No se encontro 'datos_transporte.json'. Exportalo desde la app para generar el PDF real.")
        return

    with open(archivo_json, "r", encoding="utf-8") as f:
        datos = json.load(f)

    if not datos:
        print("'datos_transporte.json' esta vacio.")
        return

    df = pd.DataFrame(datos)

    pdf = PDFReporteReal()
    pdf.add_page()

    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 6, limpiar_texto_pdf("Resumen Consolidado de Registros Capturados"), ln=True)
    pdf.ln(3)

    df_iave = df[df["tipo"] == "iave"].copy() if "tipo" in df.columns else pd.DataFrame()

    if not df_iave.empty:
        df_iave["monto_num"] = pd.to_numeric(df_iave.get("monto", 0), errors="coerce").fillna(0.0)

        pdf.set_font("Arial", "B", 10)
        pdf.set_fill_color(220, 220, 220)
        pdf.cell(40, 7, "Operador", border=1, fill=True)
        pdf.cell(55, 7, "Caseta / Ruta", border=1, fill=True)
        pdf.cell(40, 7, "Monto Peaje ($)", border=1, fill=True)
        pdf.cell(55, 7, "Fecha/Hora", border=1, fill=True, ln=True)

        pdf.set_font("Arial", "", 9)
        for _, row in df_iave.iterrows():
            pdf.cell(40, 6, limpiar_texto_pdf(row.get("operador", "-"))[:22], border=1)
            pdf.cell(55, 6, limpiar_texto_pdf(row.get("detalles", "-"))[:32], border=1)
            pdf.cell(40, 6, f"${row['monto_num']:.2f} MXN", border=1)
            pdf.cell(55, 6, limpiar_texto_pdf(row.get("fecha", "-"))[:19], border=1, ln=True)
        pdf.ln(6)

        resumen_gastos = df_iave.groupby("operador")["monto_num"].sum()

        fig, ax = plt.subplots(figsize=(6, 2.8))
        resumen_gastos.plot(kind="bar", color="#1e3c72", ax=ax)
        ax.set_title("Gasto Acumulado Real en Peajes por Operador ($ MXN)")
        ax.set_ylabel("Monto Total ($)")
        plt.xticks(rotation=0)

        chart_path = os.path.join(temp_dir, "grafica_real.png")
        plt.savefig(chart_path, bbox_inches="tight")
        plt.close()

        pdf.image(chart_path, x=35, w=135)
    else:
        pdf.set_font("Arial", "", 10)
        pdf.cell(0, 8, "No hay registros de tipo 'iave' en el archivo JSON.", ln=True)

    pdf_output = os.path.join(temp_dir, "Reporte_Ejecutivo_Real.pdf")
    pdf.output(pdf_output)
    print(f"PDF Ejecutivo Generado con exito. Ubicacion: {pdf_output}")


if __name__ == "__main__":
    procesar_datos_reales()
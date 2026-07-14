from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fpdf import FPDF
import sqlite3
import os

app = FastAPI(title="VulnVision API")

# Habilitamos CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ruta a la base de datos
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'database', 'vulnvision.db'))

@app.get("/")
def inicio():
    return {"mensaje": "API de VulnVision en línea 🟢"}

@app.get("/api/escaneos")
def obtener_escaneos():
    conexion = sqlite3.connect(DB_PATH)
    conexion.row_factory = sqlite3.Row 
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM escaneos ORDER BY fecha DESC")
    escaneos = [dict(row) for row in cursor.fetchall()]
    conexion.close()
    return {"total_escaneos": len(escaneos), "historial": escaneos}

@app.get("/api/escaneos/{escaneo_id}/servicios")
def obtener_servicios(escaneo_id: int):
    conexion = sqlite3.connect(DB_PATH)
    conexion.row_factory = sqlite3.Row 
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM servicios WHERE escaneo_id = ?", (escaneo_id,))
    servicios = [dict(row) for row in cursor.fetchall()]
    conexion.close()
    return servicios

# --- RUTA DEL PDF AGREGADA ---
@app.get("/api/escaneos/{escaneo_id}/pdf")
def descargar_pdf(escaneo_id: int):
    conexion = sqlite3.connect(DB_PATH)
    conexion.row_factory = sqlite3.Row
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM escaneos WHERE id = ?", (escaneo_id,))
    escaneo = cursor.fetchone()
    cursor.execute("SELECT * FROM servicios WHERE escaneo_id = ?", (escaneo_id,))
    servicios = [dict(row) for row in cursor.fetchall()]
    conexion.close()

    if not escaneo: return {"error": "Escaneo no encontrado"}

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", 'B', 16)
    pdf.cell(0, 10, txt="Reporte VulnVision", ln=True, align='C')
    pdf.set_font("helvetica", '', 12)
    pdf.cell(0, 10, txt=f"Objetivo: {escaneo['objetivo']}", ln=True)
    pdf.ln(5)
    
    # Encabezados
    pdf.set_font("helvetica", 'B', 12)
    pdf.cell(30, 10, "Puerto", border=1, align='C')
    pdf.cell(40, 10, "Servicio", border=1, align='C')
    pdf.cell(30, 10, "Estado", border=1, align='C')
    pdf.ln()
    
    # Datos
    pdf.set_font("helvetica", '', 12)
    for s in servicios:
        pdf.cell(30, 10, str(s['puerto']), border=1, align='C')
        pdf.cell(40, 10, str(s['servicio']), border=1, align='C')
        pdf.cell(30, 10, s['estado'], border=1, align='C')
        pdf.ln()

    nombre_archivo = f"Reporte_{escaneo_id}.pdf"
    pdf.output(nombre_archivo)
    return FileResponse(nombre_archivo, media_type='application/pdf', filename=nombre_archivo)
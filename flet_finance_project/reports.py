from openpyxl import Workbook
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime
from pathlib import Path

def export_transactions_to_excel(transactions, path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Transacciones"
    ws.append(["ID","Tipo","Monto","Fecha","Descripcion","Categoria","Fuente"])
    for t in transactions:
        ws.append([t.get('id'), t.get('tipo'), t.get('monto'), t.get('fecha'), t.get('descripcion'), t.get('categoria_nombre'), t.get('fuente')])
    wb.save(path)
    return Path(path).absolute()

def export_report_pdf(title, lines, path):
    c = canvas.Canvas(path, pagesize=letter)
    width, height = letter
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, height - 40, title)
    c.setFont("Helvetica", 10)
    y = height - 70
    for line in lines:
        c.drawString(40, y, line)
        y -= 14
        if y < 60:
            c.showPage()
            y = height - 40
    c.save()
    return Path(path).absolute()

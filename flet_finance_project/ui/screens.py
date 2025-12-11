from flet import (
    Column, Row, Text, ElevatedButton,
    DataTable, DataRow, DataCell, DataColumn,
    Page, AlertDialog, TextButton, Dropdown,
    dropdown, TextField, DatePicker, Icons, Container
)
from database import get_connection

# Exportación
import platform
import subprocess
from openpyxl import Workbook
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


# ======================================================
# DASHBOARD
# ======================================================
def dashboard_view(page: Page):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            SUM(CASE WHEN tipo='INGRESO' THEN monto ELSE 0 END) AS total_ing,
            SUM(CASE WHEN tipo='GASTO' THEN monto ELSE 0 END) AS total_gas
        FROM transacciones
        WHERE fecha >= date('now', '-30 days')
    """)
    row = cur.fetchone()
    conn.close()

    total_ing = row["total_ing"] or 0
    total_gas = row["total_gas"] or 0
    saldo = total_ing - total_gas

    panel = Container(
        content=Column(
            [
                Text("Dashboard financiero", size=22, weight="bold"),
                Text(f"Saldo del último mes: {saldo:.2f}", size=16),
                Text(f"Ingresos: {total_ing:.2f}   |   Gastos: {total_gas:.2f}", size=14),
            ],
            spacing=15,
            horizontal_alignment="center"
        ),
        padding=20,
        width=900,
        bgcolor="#ffffff",
        border_radius=20
    )

    return Row([panel], alignment="center", expand=True)


# ======================================================
# EXPORTAR A EXCEL
# ======================================================
def exportar_transacciones_excel(page: Page):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT t.fecha, t.tipo, t.monto, c.nombre AS categoria, t.descripcion
        FROM transacciones t
        LEFT JOIN categorias c ON c.id = t.categoria_id
        ORDER BY fecha DESC
    """)
    rows = cur.fetchall()
    conn.close()

    wb = Workbook()
    ws = wb.active
    ws.title = "Transacciones"

    ws.append(["Fecha", "Tipo", "Monto", "Categoría", "Descripción"])

    for r in rows:
        ws.append([
            r["fecha"],
            r["tipo"],
            float(r["monto"]),
            r["categoria"] or "",
            r["descripcion"] or ""
        ])

    filename = "transacciones.xlsx"
    wb.save(filename)

    page.snack_bar = Text("Excel generado correctamente.")
    page.snack_bar.open = True
    page.update()

    if platform.system() == "Windows":
        subprocess.Popen(["start", filename], shell=True)


# ======================================================
# EXPORTAR A PDF
# ======================================================
def exportar_transacciones_pdf(page: Page):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT t.fecha, t.tipo, t.monto, c.nombre AS categoria, t.descripcion
        FROM transacciones t
        LEFT JOIN categorias c ON c.id = t.categoria_id
        ORDER BY fecha DESC
    """)
    rows = cur.fetchall()
    conn.close()

    filename = "transacciones.pdf"
    pdf = canvas.Canvas(filename, pagesize=letter)

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(30, 760, "Reporte de Transacciones")

    y = 740
    pdf.setFont("Helvetica", 10)

    for r in rows:
        if y < 50:
            pdf.showPage()
            pdf.setFont("Helvetica", 10)
            y = 750

        pdf.drawString(30, y, r["fecha"])
        pdf.drawString(120, y, r["tipo"])
        pdf.drawString(180, y, f"{float(r['monto']):.2f}")
        pdf.drawString(250, y, r["categoria"] or "")
        pdf.drawString(350, y, r["descripcion"] or "")
        y -= 20

    pdf.save()

    page.snack_bar = Text("PDF generado correctamente.")
    page.snack_bar.open = True
    page.update()

    if platform.system() == "Windows":
        subprocess.Popen(["start", filename], shell=True)


# ======================================================
# TRANSACCIONES (CRUD)
# ======================================================
def transactions_view(page: Page):

    tipo_dd = Dropdown(
        label="Tipo",
        options=[dropdown.Option("INGRESO"), dropdown.Option("GASTO")],
        width=230,
        value="INGRESO"
    )

    monto_tf = TextField(label="Monto", width=230)
    desc_tf = TextField(label="Descripción", width=350)

    # FECHA CORREGIDA
    fecha_tf = TextField(label="Fecha", read_only=True, width=230)

    def actualizar_fecha(e):
        fecha_tf.value = e.control.value
        page.update()

    fecha_dp = DatePicker(on_change=actualizar_fecha)

    def abrir_datepicker(e):
        page.open(fecha_dp)

    btn_fecha = ElevatedButton(
        "Seleccionar fecha",
        icon=Icons.DATE_RANGE,
        on_click=abrir_datepicker
    )

    # CATEGORÍAS
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, nombre FROM categorias ORDER BY nombre")
    categorias = cur.fetchall()
    conn.close()

    categoria_dd = Dropdown(
        label="Categoría",
        options=[dropdown.Option(str(c["id"]), c["nombre"]) for c in categorias],
        width=230
    )

    edit_id = None

    # TABLA
    dt = DataTable(
        columns=[
            DataColumn(label=Text("Fecha")),
            DataColumn(label=Text("Tipo")),
            DataColumn(label=Text("Monto")),
            DataColumn(label=Text("Categoría")),
            DataColumn(label=Text("Descripción")),
            DataColumn(label=Text("Editar")),
            DataColumn(label=Text("Eliminar")),
        ],
        rows=[]
    )


    # ======================================================
    # CARGAR TABLA
    # ======================================================
    def cargar_tabla():
        dt.rows.clear()

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT t.*, c.nombre AS categoria_nombre
            FROM transacciones t
            LEFT JOIN categorias c ON c.id = t.categoria_id
            ORDER BY fecha DESC
        """)
        registros = cur.fetchall()
        conn.close()

        for r in registros:
            dt.rows.append(
                DataRow(
                    cells=[
                        DataCell(Text(r["fecha"])),
                        DataCell(Text(r["tipo"])),
                        DataCell(Text(f"{r['monto']:.2f}")),
                        DataCell(Text(r["categoria_nombre"] or "")),
                        DataCell(Text(r["descripcion"] or "")),
                        DataCell(ElevatedButton("✏️", on_click=lambda e, r=r: cargar_para_editar(r))),
                        DataCell(ElevatedButton("🗑️", on_click=lambda e, r=r: eliminar_transaccion(r["id"]))),
                    ]
                )
            )

        page.update()


    # ======================================================
    # EDITAR
    # ======================================================
    def cargar_para_editar(r):
        nonlocal edit_id
        edit_id = r["id"]
        tipo_dd.value = r["tipo"]
        monto_tf.value = str(r["monto"])
        desc_tf.value = r["descripcion"]
        categoria_dd.value = str(r["categoria_id"])
        fecha_tf.value = r["fecha"]
        guardar_btn.text = "Actualizar"
        page.update()


    # ======================================================
    # ELIMINAR (CORREGIDO Y FUNCIONAL)
    # ======================================================
    def eliminar_transaccion(id):

        def confirmar(e):
            import traceback
            try:
                conn = get_connection()
                cur = conn.cursor()

                # 1) Comprobar existencia
                cur.execute("SELECT COUNT(*) as c FROM transacciones WHERE id = ?", (id,))
                row = cur.fetchone()
                existe = (
                    row["c"] if isinstance(row, dict) or hasattr(row, 'keys') else row[0]) if row is not None else 0

                if not existe:
                    # cerrar diálogo si estaba abierto
                    try:
                        page.dialog.open = False
                        page.update()
                    except:
                        pass
                    page.snack_bar = Text("Registro no encontrado (ya fue eliminado o id inválido).")
                    page.snack_bar.open = True
                    page.update()
                    return

                # 2) Intentar borrar
                cur.execute("DELETE FROM transacciones WHERE id = ?", (id,))
                conn.commit()
                affected = cur.rowcount
                conn.close()

                # 3) Cerrar diálogo y refrescar tabla
                try:
                    page.dialog.open = False
                    page.update()
                except:
                    pass

                cargar_tabla()

                # 4) Mensaje según resultado
                if affected and affected > 0:
                    page.snack_bar = Text("Transacción eliminada correctamente.")
                    page.snack_bar.open = True
                    page.update()
                else:
                    page.snack_bar = Text("No se eliminaron filas (posible bloqueo o permiso). Revisa 'elim_log.txt'.")
                    page.snack_bar.open = True
                    page.update()

            except Exception as ex:
                # escribir log con traceback para depurar
                try:
                    with open("elim_log.txt", "a", encoding="utf-8") as f:
                        f.write("=== Eliminar error ===\n")
                        f.write(str(ex) + "\n")
                        traceback.print_exc(file=f)
                        f.write("\n")
                except:
                    pass

                # cerrar diálogo si posible
                try:
                    page.dialog.open = False
                    page.update()
                except:
                    pass

                page.snack_bar = Text(f"Error al eliminar (ver elim_log.txt): {ex}")
                page.snack_bar.open = True
                page.update()

        # crear diálogo de confirmación
        page.dialog = AlertDialog(
            title=Text("Eliminar transacción"),
            content=Text("¿Deseas eliminar este registro? Esta acción es irreversible."),
            actions=[
                TextButton("Cancelar", on_click=lambda e: setattr(page.dialog, "open", False)),
                TextButton("Eliminar", on_click=confirmar),
            ]
        )
        page.dialog.open = True
        page.update()

    # ======================================================
    # GUARDAR
    # ======================================================
    def guardar_transaccion(e):
        nonlocal edit_id

        if not monto_tf.value or not fecha_tf.value:
            return

        conn = get_connection()
        cur = conn.cursor()

        if edit_id is None:
            cur.execute("""
                INSERT INTO transacciones (tipo, monto, fecha, descripcion, categoria_id)
                VALUES (?, ?, ?, ?, ?)
            """, (
                tipo_dd.value,
                float(monto_tf.value),
                fecha_tf.value,
                desc_tf.value,
                categoria_dd.value
            ))
        else:
            cur.execute("""
                UPDATE transacciones
                SET tipo=?, monto=?, fecha=?, descripcion=?, categoria_id=?
                WHERE id=?
            """, (
                tipo_dd.value,
                float(monto_tf.value),
                fecha_tf.value,
                desc_tf.value,
                categoria_dd.value,
                edit_id
            ))
            edit_id = None
            guardar_btn.text = "Registrar"

        conn.commit()
        conn.close()

        monto_tf.value = ""
        fecha_tf.value = ""
        desc_tf.value = ""

        cargar_tabla()


    guardar_btn = ElevatedButton("Registrar", on_click=guardar_transaccion)
    btn_excel = ElevatedButton("Exportar Excel", icon=Icons.FILE_PRESENT, on_click=lambda e: exportar_transacciones_excel(page))
    btn_pdf = ElevatedButton("Exportar PDF", icon=Icons.PICTURE_AS_PDF, on_click=lambda e: exportar_transacciones_pdf(page))

    cargar_tabla()

    panel = Container(
        content=Column(
            [
                Text("Gestión de Transacciones", size=22, weight="bold"),

                Row([tipo_dd, monto_tf, Column([fecha_tf, btn_fecha])], spacing=25),
                Row([categoria_dd, desc_tf], spacing=25),
                Row([guardar_btn], spacing=20),
                Row([btn_excel, btn_pdf], spacing=30),
                dt
            ],
            spacing=30,
            horizontal_alignment="center"
        ),
        padding=25,
        width=960,
        bgcolor="#ffffff",
        border_radius=20
    )

    return Row([panel], alignment="center", expand=True)


# ======================================================
# CATEGORÍAS
# ======================================================
def categories_view(page: Page):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM categorias ORDER BY nombre")
    filas = cur.fetchall()
    conn.close()

    panel = Container(
        content=Column(
            [Text("Categorías", size=22, weight="bold")] +
            [Text("• " + r["nombre"], size=16) for r in filas],
            spacing=12,
            horizontal_alignment="center"
        ),
        padding=25,
        width=900,
        bgcolor="#ffffff",
        border_radius=20
    )

    return Row([panel], alignment="center", expand=True)


# ======================================================
# ALERTAS
# ======================================================
def alerts_view(page: Page):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.*, c.nombre AS categoria_nombre
        FROM alertas a
        LEFT JOIN categorias c ON c.id = a.categoria_id
        ORDER BY creado_en DESC
        LIMIT 50
    """)
    filas = cur.fetchall()
    conn.close()

    panel = Container(
        content=Column(
            [Text("Alertas recientes", size=22, weight="bold")] +
            [Text(f"[{r['creado_en']}] {r['mensaje']}", size=14) for r in filas],
            spacing=12,
            horizontal_alignment="center"
        ),
        padding=25,
        width=900,
        bgcolor="#ffffff",
        border_radius=20
    )

    return Row([panel], alignment="center", expand=True)

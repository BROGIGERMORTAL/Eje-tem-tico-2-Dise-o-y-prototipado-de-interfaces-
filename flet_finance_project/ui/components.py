from flet import (
    Row, Text, IconButton, Icons, Column,
    AlertDialog, TextButton
)

def create_transaction_row(tx):
    # Fila simple para listas (el DataTable se maneja en screens)
    r = Row([
        Text(str(tx.get('fecha'))),
        Text(tx.get('tipo')),
        Text(f"{tx.get('monto'):.2f}")
    ], alignment='spaceBetween')
    return r


def confirm_dialog(title, content, on_confirm):
    dlg = AlertDialog(
        title=Text(title),
        content=Text(content),
        actions=[
            TextButton("Cancelar"),
            TextButton("Confirmar", on_click=on_confirm),
        ],
        actions_alignment='end'
    )
    return dlg

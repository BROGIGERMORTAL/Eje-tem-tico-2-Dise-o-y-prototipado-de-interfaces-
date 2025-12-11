from datetime import datetime

def validar_monto(value: str):
    try:
        v = float(value)
        return v >= 0, None
    except:
        return False, "El campo monto debe ser numérico."

def validar_fecha_iso(value: str):
    try:
        datetime.fromisoformat(value)
        return True, None
    except:
        return False, "Formato de fecha inválido. Use YYYY-MM-DD."

def validar_texto(value: str, min_len=1, max_len=255):
    if value is None:
        return False, "El texto no puede estar vacío."
    l = len(value.strip())
    if l < min_len:
        return False, f"El texto debe tener al menos {min_len} caracteres."
    if l > max_len:
        return False, f"El texto no puede exceder {max_len} caracteres."
    return True, None

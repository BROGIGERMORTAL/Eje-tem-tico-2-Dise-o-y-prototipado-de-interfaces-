from dataclasses import dataclass
from typing import Optional

@dataclass
class Categoria:
    id: Optional[int]
    nombre: str

@dataclass
class Transaccion:
    id: Optional[int]
    tipo: str   # 'INGRESO' o 'GASTO'
    monto: float
    fecha: str  # ISO yyyy-mm-dd
    descripcion: str
    categoria_id: Optional[int]
    fuente: Optional[str]

@dataclass
class Alerta:
    id: Optional[int]
    categoria_id: Optional[int]
    mensaje: str
    creado_en: str
    leido: bool = False

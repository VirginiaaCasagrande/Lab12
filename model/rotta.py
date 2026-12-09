from dataclasses import dataclass
from decimal import Decimal

@dataclass
class Rotta:
    id1 : int
    id2 : int
    distanza : Decimal
    tipo_strada : str
    anno: int

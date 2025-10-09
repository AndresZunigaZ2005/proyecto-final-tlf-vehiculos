# models.py
from dataclasses import dataclass, asdict
from typing import Optional

@dataclass
class Owner:
    nombre: str
    cedula: str

@dataclass
class Vehicle:
    placa: str
    vin: str
    marca: str
    modelo: str
    anio: int
    color: Optional[str]
    tipo: str
    numero_motor: Optional[str]
    propietario: Owner

    def to_dict(self):
        d = asdict(self)
        d['propietario'] = asdict(self.propietario)
        return d

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from math import isfinite

class WellError(ValueError):
    pass

def check_rate(q):
    q = float(q)
    if not isfinite(q) or q < 0:
        raise WellError("Расход должен быть конечным и >= 0")
    return q

class Well(ABC):
    def __init__(self, name):
        if not isinstance(name, str) or not name.strip():
            raise WellError("Нет имени скважины")
        self.name = name.strip()

    def __repr__(self):
        return f"{type(self).__name__}({self.name!r})"

    @abstractmethod
    def oil_rate(self):
        pass

class Producer(Well):
    def __init__(self, name, q_liq, wct=0.0):
        super().__init__(name)
        self.q_liq = check_rate(q_liq)
        self.wct = wct

    @property
    def wct(self):
        return self._wct

    @wct.setter
    def wct(self, value):
        value = float(value)
        if not isfinite(value) or not 0 <= value <= 1:
            raise WellError("Доля воды вне диапазона [0, 1]")
        self._wct = value

    def oil_rate(self):
        return self.q_liq * (1 - self.wct)

    def water_rate(self):
        return self.q_liq * self.wct

    @classmethod
    def from_percent(cls, name, q_liq, percent):
        return cls(name, q_liq, percent / 100)

class Injector(Well):
    def __init__(self, name, q_inj):
        super().__init__(name)
        self.q_inj = check_rate(q_inj)

    def oil_rate(self):
        return 0.0

@dataclass
class Bush:
    name: str
    wells: list[Well] = field(default_factory=list)

    def total_oil(self):
        return sum(w.oil_rate() for w in self.wells)

@dataclass
class Field:
    name: str
    bushes: list[Bush] = field(default_factory=list)

    def total_oil(self):
        return sum(b.total_oil() for b in self.bushes)

class IdleWell(Well):
    def oil_rate(self):
        return 0.0
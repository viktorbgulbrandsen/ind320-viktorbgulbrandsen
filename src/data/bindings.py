from dataclasses import dataclass
from datetime import date

AREAS = ["NO", "NO1", "NO2", "NO3", "NO4", "NO5", "VASS1", "VASS2", "VASS3"]


#shared key of every source : area and week
@dataclass(frozen=True)
class Bindings:
    area: str   #instance of str : AREAS
    year: int   #impose format iso_aar
    week: int   #impose format iso_uke

    def __post_init__(self):
        if self.area not in AREAS:
            raise ValueError(f"unknown area {self.area}")
        #impose week exists in year
        self.sunday()

    #week as date : its sunday = dato_Id
    def sunday(self):
        return date.fromisocalendar(self.year, self.week, 7)

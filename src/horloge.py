# -*- coding: utf-8 -*-
"""L'heure de Paris, changement d'heure compris ; réelle, ou simulée pour l'essai."""
from __future__ import annotations
import datetime as dt
import os
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")


class Horloge:
    def maintenant(self) -> dt.datetime:
        return dt.datetime.now(PARIS)

    def avancer(self, secondes: float) -> None:   # sans effet sur l'horloge réelle
        pass


class HorlogeSimulee(Horloge):
    def __init__(self, t: dt.datetime):
        self.t = t.astimezone(PARIS)

    def maintenant(self) -> dt.datetime:
        return self.t

    def avancer(self, secondes: float) -> None:
        self.t = self.t + dt.timedelta(seconds=secondes)


def depuis_env() -> Horloge:
    v = os.environ.get("INCONSCIEL_MAINTENANT")
    if v:
        t = dt.datetime.fromisoformat(v)
        if t.tzinfo is None:
            t = t.replace(tzinfo=PARIS)
        return HorlogeSimulee(t)
    return Horloge()


def hhmm_minutes(s: str) -> int:
    h, m = s.split(":")
    return int(h) * 60 + int(m)

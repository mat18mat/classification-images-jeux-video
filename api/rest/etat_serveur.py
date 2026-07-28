"""État partagé du serveur FastAPI."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from api.services.dataset import DatasetPrepare

CibleClassification = str


@dataclass
class EtatServeur:
    dossier_jeu: Path | None = None
    dataset: DatasetPrepare | None = None
    cible: CibleClassification = "genre"
    resolution: int = 64
    charge: bool = False


_etat = EtatServeur()


def lire_etat_serveur() -> EtatServeur:
    return _etat


def reinitialiser_etat_serveur() -> None:
    global _etat
    _etat = EtatServeur()


def mettre_a_jour_etat(**kwargs) -> EtatServeur:
    global _etat
    for cle, valeur in kwargs.items():
        if hasattr(_etat, cle):
            setattr(_etat, cle, valeur)
    return _etat

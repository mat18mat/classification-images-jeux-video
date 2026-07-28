"""Chemins de résultats C++ et métriques livrables par cible gameplay."""

from __future__ import annotations

from pathlib import Path

from api.config import DOSSIER_RESULTATS, racine_projet

CibleClassification = str

DOSSIER_METRIQUES = racine_projet() / "docs" / "metriques"
DOSSIER_GRAPHIQUES_LIVRABLES = racine_projet() / "docs" / "graphiques"


def dossier_resultats_pour_cible(cible: CibleClassification) -> Path:
    """Modèles entraînés (poids, CSV C++) — runtime."""
    return DOSSIER_RESULTATS / cible


def dossier_metriques_pour_cible(cible: CibleClassification) -> Path:
    """Métriques organisées pour le rendu (`docs/metriques/{cible}`)."""
    return DOSSIER_METRIQUES / cible

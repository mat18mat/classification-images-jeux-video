"""
Phase 2 — entraînement optimisé sur 80 % du dataset (~700 vecteurs).

À lancer UNIQUEMENT après le rapport pilote (phase 1).
Comprend réglage d'hyperparamètres, epochs accrus, essais multiples — hors scope du pilote.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from api.config import dossier_brute_gameplay
from api.services.pilot_gameplay import FICHIER_COMPARATIF
from api.services.partition_jeu import (
    NOM_INDICES_PILOT_TEST,
    NOM_INDICES_PILOT_TRAIN,
    contexte_pilot,
)
from api.services.resolution_gameplay import (
    charger_matrices_resolution,
    ecrire_resolution_active,
    lire_resolution_active,
    publier_fichiers_canoniques,
)

def rapport_pilote_existe() -> bool:
    """Phase 1 terminée si le comparatif JSON pilote est présent."""
    return FICHIER_COMPARATIF.is_file()


def preparer_partition_optimisation_80pct(
    dossier: Path | None = None,
    *,
    resolution: int | None = None,
    fraction: float = 0.8,
    graine: int = 42,
) -> tuple[int, int]:
    """
    Prépare indices_train/test sur `fraction` du jeu complet (hors indices pilote).
    Ne doit pas être appelé pendant la phase pilote.
    """
    brut = dossier or dossier_brute_gameplay()
    res = resolution if resolution is not None else lire_resolution_active()
    publier_fichiers_canoniques(brut, res)
    ecrire_resolution_active(res)

    for nom in (NOM_INDICES_PILOT_TRAIN, NOM_INDICES_PILOT_TEST):
        chemin = brut / nom
        if chemin.is_file():
            chemin.unlink()

    from api.services.partition_jeu import NOM_INDICES_TEST, NOM_INDICES_TRAIN, separer_indices_stratifies

    for nom in (NOM_INDICES_TRAIN, NOM_INDICES_TEST):
        chemin = brut / nom
        if chemin.is_file():
            chemin.unlink()

    with contexte_pilot(False):
        _, y_genre, _ = charger_matrices_resolution(brut, res)
        train, test = separer_indices_stratifies(y_genre, fraction=fraction, graine=graine)
        np.save(brut / NOM_INDICES_TRAIN, train)
        np.save(brut / NOM_INDICES_TEST, test)

    return len(train), len(test)


def lister_etapes_phase2() -> tuple[str, ...]:
    """Commandes recommandées après le pilote (sans les exécuter)."""
    return (
        "python scripts/preparer_phase2_gameplay.py --resolution 32",
        "python scripts/reentrainer_brute.py --description \"baseline 80% res 32\"",
        "python scripts/reentrainer_brute.py --tous --description \"comparaison complète\"",
    )


def verifier_preconditions_optimisation() -> list[str]:
    """Retourne la liste des blocages avant de lancer la phase 2."""
    blocages: list[str] = []
    if not FICHIER_COMPARATIF.is_file():
        blocages.append("Comparatif pilote absent (datasets/sujet/pilot/comparatif_pilot_32_64.json).")
    return blocages

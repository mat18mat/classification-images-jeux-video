#!/usr/bin/env python3
"""Assemble X.npy depuis les vecteurs individuels dans vecteurs/32 et vecteurs/64."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from api.config import dossier_brute_gameplay, s_assurer_racine_dans_path
from api.services.consolidation_vecteurs import (
    compter_vecteurs_individuels,
    consolider_toutes_resolutions,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Consolide les vecteurs individuels (sous-dossiers) en X.npy / y_*.npy.",
    )
    parser.add_argument(
        "--dossier",
        type=Path,
        default=None,
        help="Dossier brute (défaut : datasets/brute ou datasets/sujet/brute).",
    )
    parser.add_argument(
        "--forcer",
        action="store_true",
        help="Réécrit X.npy même si déjà présent.",
    )
    args = parser.parse_args()

    s_assurer_racine_dans_path()
    dossier = args.dossier or dossier_brute_gameplay()
    print(f"Dossier : {dossier}")

    for res in (32, 64):
        nb = compter_vecteurs_individuels(dossier, res)
        print(f"  vecteurs/{res}/ : {nb} fichier(s) dans les sous-dossiers")

    resumes = consolider_toutes_resolutions(dossier, forcer=args.forcer)
    if not resumes:
        print(
            "\nAucun vecteur individuel trouvé.\n"
            "Structure attendue :\n"
            "  vecteurs/32/FPS/Solo/<fichier>.npy\n"
            "  vecteurs/32/FPS/Multijoueur/...\n"
            "  vecteurs/64/MOBA/Solo/...\n"
            "(idem pour MOBA, RTS)"
        )
        return 1

    for r in resumes:
        print(
            f"\nRésolution {r.resolution}×{r.resolution} : {r.nb_echantillons} échantillons "
            f"({r.nb_fichiers} fichiers) — genre {r.distribution_genre}, mode {r.distribution_mode}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

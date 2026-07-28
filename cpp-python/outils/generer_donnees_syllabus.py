#!/usr/bin/env python3
"""
Génère les 12 jeux CSV du syllabus (cas de tests synthétiques).

Les tableaux proviennent de `api.donnees.cas_tests_reference` — même code que
`notebooks/Démonstration.ipynb`.
"""

from __future__ import annotations

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

import numpy as np

from api.donnees.cas_tests_reference import TOUS_LES_CAS, tableau_csv
from api.donnees.chemins_jeux import assurer_chemins_cas_tests


def _enregistrer_csv(chemin: Path, tableau: np.ndarray) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    np.savetxt(chemin, tableau, delimiter=",", fmt="%.6g")


def generer_cas_de_tests() -> Path:
    """Douze CSV alignés sur le notebook de référence (validation C++)."""
    dossier = RACINE / "datasets" / "cas de tests"
    for jeu in TOUS_LES_CAS:
        _enregistrer_csv(dossier / jeu.fichier_csv, tableau_csv(jeu))
    assurer_chemins_cas_tests(dossier)
    return dossier


def main() -> int:
    dossier = generer_cas_de_tests()
    print(f"12 cas de tests régénérés dans {dossier}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

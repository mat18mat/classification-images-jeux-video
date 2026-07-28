"""Génération des PNG à partir des CSV C++."""

from __future__ import annotations

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from api.config import DOSSIER_GRAPHIQUES, DOSSIER_RESULTATS
from api.services.rapport_entrainement import generer_graphiques


def main() -> int:
    print(f"Résultats : {DOSSIER_RESULTATS}")
    produits = generer_graphiques()
    print(f"{len(produits)} graphique(s) dans {DOSSIER_GRAPHIQUES}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

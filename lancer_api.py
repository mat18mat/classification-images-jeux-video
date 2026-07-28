#!/usr/bin/env python3
"""Lance l'API REST FastAPI (rendu 3 — client/serveur)."""

from __future__ import annotations

import sys
from pathlib import Path

racine_projet = Path(__file__).resolve().parent
chemin_racine = str(racine_projet)
if chemin_racine not in sys.path:
    sys.path.insert(0, chemin_racine)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api.rest.app:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
    )

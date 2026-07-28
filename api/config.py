"""Chemins et constantes partagés par la lib `api`."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def racine_projet() -> Path:
    """Racine du dépôt (dossier contenant api/, cpp_lib/, client/)."""
    return Path(__file__).resolve().parents[1]


# --- Dossiers principaux (ne pas renommer : utilisés partout) ---
DOSSIER_CPP_LIB = racine_projet() / "cpp_lib"
DOSSIER_BUILD = DOSSIER_CPP_LIB / "build"
DOSSIER_RESULTATS = racine_projet() / "cpp-python" / "resultats"
DOSSIER_GRAPHIQUES = racine_projet() / "docs" / "graphiques" / "convergence_locaux"
DOSSIER_RAPPORTS = racine_projet() / "cpp-python" / "rapports"
DOSSIER_DATASETS = racine_projet() / "datasets"
DOSSIER_BRUTE_ALTERNATIF = DOSSIER_DATASETS / "brute"
DOSSIER_SUJET_BRUTE = DOSSIER_DATASETS / "sujet" / "brute"
DOSSIER_SUJET_TRAITE = DOSSIER_DATASETS / "sujet" / "traite"
DOSSIER_RUNS_GAMEPLAY = DOSSIER_DATASETS / "sujet" / "runs"
FICHIER_INDEX_RUNS_GAMEPLAY = DOSSIER_DATASETS / "sujet" / "index_runs_gameplay.json"
FICHIER_HISTORIQUE_RUNS = DOSSIER_DATASETS / "sujet" / "historique_runs.csv"
DOSSIER_SCRIPTS_IMAGE_VECTEURS = DOSSIER_DATASETS / "sujet" / "scripts_image_vers_vecteurs"
FICHIER_REDIMENSIONNEMENT_IMAGE = DOSSIER_SCRIPTS_IMAGE_VECTEURS / "redimensionner_image.py"
FICHIER_VECTORISER_IMAGES = DOSSIER_SCRIPTS_IMAGE_VECTEURS / "vectoriser_images.py"

EXTENSIONS_IMAGE = {".jpg", ".jpeg", ".png", ".webp"}
TAILLE_IMAGE_DEFAUT = (128, 128)
DIM_VECTEUR_GAMEPLAY = TAILLE_IMAGE_DEFAUT[0] * TAILLE_IMAGE_DEFAUT[1] * 3


def executable_ml(nom: str) -> Path:
    """Chemin vers un binaire ml_* (ajoute .exe sous Windows)."""
    suffixe = ".exe" if os.name == "nt" else ""
    return DOSSIER_BUILD / f"{nom}{suffixe}"


def dossier_brute_gameplay() -> Path:
    """
    Dossier gameplay effectif : `datasets/brute/` si présent, sinon `datasets/sujet/brute/`.
    Les vecteurs peuvent être dans `vecteurs/32/` et `vecteurs/64/` (fichiers ou sous-dossiers).
    """
    for candidat in (DOSSIER_BRUTE_ALTERNATIF, DOSSIER_SUJET_BRUTE):
        if (candidat / "vecteurs" / "32").is_dir() or (candidat / "vecteurs" / "64").is_dir():
            return candidat
    return DOSSIER_SUJET_BRUTE


def s_assurer_racine_dans_path() -> Path:
    """Permet les imports api.* quand on lance un script hors de la racine."""
    racine = racine_projet()
    racine_str = str(racine)
    if racine_str not in sys.path:
        sys.path.insert(0, racine_str)
    return racine


def dossiers_bin_msys2() -> list[Path]:
    """Dossiers contenant les DLL MinGW (libstdc++, libgcc…) des binaires ml_*."""
    candidats = (
        Path(r"C:\msys64\ucrt64\bin"),
        Path(r"C:\msys64\mingw64\bin"),
        Path(r"C:\msys32\mingw32\bin"),
    )
    return [chemin for chemin in candidats if chemin.is_dir()]


def environnement_sous_processus_cpp() -> dict[str, str]:
    """Copie os.environ en ajoutant MSYS2/MinGW au PATH (Windows + Jupyter)."""
    environ = os.environ.copy()
    nb_threads = environ.get("OMP_NUM_THREADS") or str(os.cpu_count() or 4)
    environ.setdefault("OMP_NUM_THREADS", nb_threads)
    environ.setdefault("OMP_PROC_BIND", "true")
    environ.setdefault("OMP_PLACES", "cores")
    if os.name != "nt":
        return environ
    prefixes = [str(chemin) for chemin in dossiers_bin_msys2()]
    if not prefixes:
        return environ
    actuel = environ.get("PATH", "")
    manquants = [prefix for prefix in prefixes if prefix.lower() not in actuel.lower()]
    if manquants:
        environ["PATH"] = ";".join(manquants + ([actuel] if actuel else []))
    return environ


def configurer_parallélisme_cpu(nb_threads: int | None = None) -> int:
    """
    Configure OpenMP / BLAS pour utiliser tous les cœurs disponibles.
    À appeler au démarrage des scripts d'entraînement lourds.
    """
    n = max(1, int(nb_threads or os.cpu_count() or 4))
    os.environ["OMP_NUM_THREADS"] = str(n)
    os.environ["OMP_PROC_BIND"] = "true"
    os.environ["OMP_PLACES"] = "cores"
    os.environ.setdefault("OPENBLAS_NUM_THREADS", str(n))
    os.environ.setdefault("MKL_NUM_THREADS", str(n))
    os.environ.setdefault("NUMEXPR_NUM_THREADS", str(n))
    try:
        from threadpoolctl import threadpool_limits

        threadpool_limits(n)
    except ImportError:
        pass
    return n


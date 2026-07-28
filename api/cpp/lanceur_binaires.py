"""Lancement des binaires C++ (cpp_lib/build/ml_*)."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

from api.config import DOSSIER_BUILD, environnement_sous_processus_cpp, executable_ml
from api.registre_algorithmes import AlgorithmeMl

# Liste attendue par le client (panneau « binaires manquants »)
BINAIRES_ATTENDUS: tuple[str, ...] = (
    "ml_classif",
    "ml_regression",
    "ml_msv",
    "ml_rbf",
    "ml_pmc",
    "ml_pmc_relu",
    "ml_pmc_sigm",
    "ml_custom",
    "ml_runner",
)


@dataclass
class ResultatExecution:
    code_retour: int
    stdout: str
    stderr: str
    executable: Path
    dossier_donnees: Path | None = None


def binaires_disponibles() -> dict[str, bool]:
    return {nom: executable_ml(nom).is_file() for nom in BINAIRES_ATTENDUS}


def executer_binaire(
    nom_executable: str,
    dossier_jeu: Path,
    *,
    timeout: float | None = None,
) -> ResultatExecution:
    exe = executable_ml(nom_executable)
    if not exe.is_file():
        return ResultatExecution(
            code_retour=127,
            stdout="",
            stderr=f"Binaire absent : {exe}",
            executable=exe,
            dossier_donnees=dossier_jeu,
        )
    try:
        proc = subprocess.run(
            [str(exe), str(dossier_jeu.resolve())],
            cwd=str(DOSSIER_BUILD.parent.parent),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            env=environnement_sous_processus_cpp(),
        )
        return ResultatExecution(
            code_retour=proc.returncode,
            stdout=proc.stdout,
            stderr=proc.stderr,
            executable=exe,
            dossier_donnees=dossier_jeu,
        )
    except subprocess.TimeoutExpired as erreur:
        return ResultatExecution(
            code_retour=124,
            stdout=erreur.stdout or "",
            stderr=str(erreur),
            executable=exe,
            dossier_donnees=dossier_jeu,
        )


def entrainer_algorithme(
    algorithme: AlgorithmeMl,
    dossier_jeu: Path,
    *,
    timeout: float | None = None,
    cible: str = "genre",
) -> ResultatExecution:
    from api.cpp.ml_core_entrainement import entrainer_via_ml_core

    resultat = entrainer_via_ml_core(algorithme, dossier_jeu, cible=cible)
    if resultat is not None:
        return resultat
    return executer_binaire(algorithme.executable_cpp, dossier_jeu, timeout=timeout)


def entrainer_tous_binaires(
    dossier_jeu: Path,
    *,
    timeout: float | None = None,
) -> ResultatExecution:
    return executer_binaire("ml_runner", dossier_jeu, timeout=timeout)

"""Orchestration entraînement C++ + archivage rapports et runs gameplay."""

from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path

from api.config import DOSSIER_RESULTATS
from api.cpp.resultats import MetriquesModele, lire_metriques
from api.cpp.lanceur_binaires import ResultatExecution, entrainer_algorithme, entrainer_tous_binaires
from api.donnees.csv_fusion import synchroniser_fusions
from api.registre_algorithmes import AlgorithmeMl, lister_algorithmes
from api.services.archivage_gameplay import ArchiveRunGameplay, archiver_run_gameplay
from api.services.modeles_cible import (
    dossier_metriques_pour_cible,
    dossier_resultats_pour_cible,
)
from api.services.partition_jeu import assurer_partition
from api.services.rapport_entrainement import RapportEntrainement, archiver_rapport_entrainement

CibleClassification = str


@dataclass
class ResultatEntrainement:
    modele: AlgorithmeMl | None
    execution: ResultatExecution
    metriques: list[MetriquesModele] = field(default_factory=list)
    rapports: list[RapportEntrainement] = field(default_factory=list)
    cas_de_test: dict | None = None
    cible: CibleClassification = "genre"
    archive: ArchiveRunGameplay | None = None


def _promouvoir_resultats_cible(algorithme: AlgorithmeMl, cible: str) -> Path:
    """Copie les CSV C++ globaux vers resultats/<cible>/ et docs/metriques/<cible>/."""
    destination = dossier_resultats_pour_cible(cible)
    destination.mkdir(parents=True, exist_ok=True)
    metriques_dir = dossier_metriques_pour_cible(cible)
    metriques_dir.mkdir(parents=True, exist_ok=True)
    prefixe = algorithme.prefixe_resultats
    for fichier in DOSSIER_RESULTATS.glob(f"{prefixe}_*"):
        if not fichier.is_file():
            continue
        shutil.copy2(fichier, destination / fichier.name)
        if fichier.name.endswith(("_metrics.csv", "_parametres.csv", "_profil.json")):
            shutil.copy2(fichier, metriques_dir / fichier.name)
    return destination


def _lire_metriques_cible(algorithme: AlgorithmeMl, cible: str) -> MetriquesModele:
    """Préfère docs/metriques/<cible>, sinon resultats/<cible>."""
    for dossier in (
        dossier_metriques_pour_cible(cible),
        dossier_resultats_pour_cible(cible),
    ):
        m = lire_metriques(algorithme, dossier)
        if m.chemin is not None:
            return m
    return lire_metriques(algorithme, dossier_resultats_pour_cible(cible))


def _preparer_dossier_pour_cpp(dossier_jeu: Path, cible: str) -> None:
    train, _ = assurer_partition(dossier_jeu)
    synchroniser_fusions(dossier_jeu, cible=cible, indices_entrainement=train)


def _archiver_si_gameplay(
    dossier_jeu: Path,
    *,
    cible: str,
    algorithmes: list[AlgorithmeMl],
    rapports: list[RapportEntrainement],
    execution: ResultatExecution,
    description: str,
    archiver_run: bool,
) -> ArchiveRunGameplay | None:
    if not archiver_run:
        return None
    return archiver_run_gameplay(
        dossier_jeu,
        cible=cible,
        rapports=rapports,
        algorithmes=algorithmes,
        code_retour=execution.code_retour,
        description=description,
    )


def entrainer_modele(
    modele: AlgorithmeMl,
    dossier_jeu: Path,
    *,
    cible: CibleClassification = "genre",
    description: str = "",
    archiver_run: bool = True,
) -> ResultatEntrainement:
    _preparer_dossier_pour_cpp(dossier_jeu, cible)
    execution = entrainer_algorithme(modele, dossier_jeu, cible=cible)
    dossier_resultats = _promouvoir_resultats_cible(modele, cible)
    del dossier_resultats
    metriques = _lire_metriques_cible(modele, cible)
    rapport = archiver_rapport_entrainement(modele, dossier_jeu, cible=cible)
    archive = _archiver_si_gameplay(
        dossier_jeu,
        cible=cible,
        algorithmes=[modele],
        rapports=[rapport],
        execution=execution,
        description=description,
        archiver_run=archiver_run,
    )
    return ResultatEntrainement(
        modele=modele,
        execution=execution,
        metriques=[metriques],
        rapports=[rapport],
        cible=cible,
        archive=archive,
    )


def entrainer_tous(
    dossier_jeu: Path,
    *,
    cible: CibleClassification = "genre",
    description: str = "",
    archiver_run: bool = True,
) -> ResultatEntrainement:
    _preparer_dossier_pour_cpp(dossier_jeu, cible)
    execution = entrainer_tous_binaires(dossier_jeu)
    dossier_resultats = dossier_resultats_pour_cible(cible)
    dossier_resultats.mkdir(parents=True, exist_ok=True)
    for algorithme in lister_algorithmes():
        _promouvoir_resultats_cible(algorithme, cible)
    algorithmes = lister_algorithmes()
    metriques = [_lire_metriques_cible(algo, cible) for algo in algorithmes]
    rapports = [
        archiver_rapport_entrainement(algo, dossier_jeu, cible=cible) for algo in algorithmes
    ]
    archive = _archiver_si_gameplay(
        dossier_jeu,
        cible=cible,
        algorithmes=algorithmes,
        rapports=rapports,
        execution=execution,
        description=description,
        archiver_run=archiver_run,
    )
    return ResultatEntrainement(
        modele=None,
        execution=execution,
        metriques=metriques,
        rapports=rapports,
        cible=cible,
        archive=archive,
    )

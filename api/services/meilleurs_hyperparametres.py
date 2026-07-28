#!/usr/bin/env python3
"""Registre des meilleurs hyperparamètres (genre + mode) issus des journaux d'optimisation."""

from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from api.config import DOSSIER_BUILD, DOSSIER_CPP_LIB, DOSSIER_DATASETS, environnement_sous_processus_cpp
from api.cpp.resultats import synchroniser_profil_inference
from api.registre_algorithmes import AlgorithmeMl, depuis_libelle_client
from api.services.modeles_cible import dossier_resultats_pour_cible

Cible = Literal["genre", "mode"]

FICHIER_REGISTRE = (
    Path(__file__).resolve().parents[2]
    / "docs"
    / "metriques"
    / "registre"
    / "meilleurs_hyperparametres.json"
)
FICHIER_TUNING = DOSSIER_CPP_LIB / "include" / "gameplay_cycle_tuning.hpp"
DOSSIER_GRAPH_FINAL = (
    Path(__file__).resolve().parents[2] / "docs" / "graphiques" / "comparaison_finale"
)

JOURNAUX: dict[tuple[str, Cible], str] = {
    ("classification_lineaire", "genre"): "journal_classification_lineaire_genre_899.json",
    ("classification_lineaire", "mode"): "journal_classification_lineaire_mode_899.json",
    ("msv", "genre"): "journal_msv_genre_899.json",
    ("msv", "mode"): "journal_msv_mode_899.json",
    ("rbf", "genre"): "journal_rbf_genre_899.json",
    ("rbf", "mode"): "journal_rbf_mode_899.json",
    ("pmc_tanh", "genre"): "journal_pmc_tanh_899.json",
    ("pmc_tanh", "mode"): "journal_pmc_tanh_mode_899.json",
    ("algorithme_personnalise", "genre"): "journal_algorithme_personnalise_genre_899.json",
    ("algorithme_personnalise", "mode"): "journal_algorithme_personnalise_mode_899.json",
}

ARCHIVES: dict[tuple[str, Cible], str] = {
    ("classification_lineaire", "genre"): "optimisation_classification_lineaire_genre",
    ("classification_lineaire", "mode"): "optimisation_classification_lineaire_mode",
    ("msv", "genre"): "optimisation_msv_genre",
    ("msv", "mode"): "optimisation_msv_mode",
    ("rbf", "genre"): "optimisation_rbf_genre",
    ("rbf", "mode"): "optimisation_rbf_mode",
    ("pmc_tanh", "genre"): "optimisation_pmc",
    ("pmc_tanh", "mode"): "optimisation_pmc_mode",
    ("algorithme_personnalise", "genre"): "optimisation_algorithme_personnalise_genre",
    ("algorithme_personnalise", "mode"): "optimisation_algorithme_personnalise_mode",
}

CLES_PROFIL = (
    "cycle",
    "facteur_lambda_l2",
    "facteur_lambda_msv",
    "facteur_sigma_rbf",
    "facteur_k_rbf",
    "rbf_normalisation_l2",
    "linear_normalisation_l2",
    "pmc_essais_binaires",
    "k_knn_force",
    "desactiver_norm_knn",
    "facteur_lr_pmc",
    "facteur_neurones_pmc",
    "facteur_nb_essais_pmc",
    "facteur_kmax_pmc",
    "graine",
    "fraction",
    "threads",
)

LIBELLES_CLIENT: dict[str, str] = {
    "classification_lineaire": "Classification linéaire",
    "msv": "SVM (MSV)",
    "rbf": "RBF",
    "pmc_tanh": "PMC (tanh)",
    "algorithme_personnalise": "k-NN (groupe)",
}

PartitionClient = Literal["pilote_10", "cas_de_tests", "train_80", "test_20"]

LIBELLES_PARTITION: dict[PartitionClient, str] = {
    "pilote_10": "Essai rapide (10 %)",
    "cas_de_tests": "Cas de tests (cours)",
    "train_80": "Entraînement (80 %)",
    "test_20": "Validation (20 %)",
}


@dataclass(frozen=True)
class MeilleurModele:
    identifiant: str
    cible: Cible
    libelle: str
    iteration: int
    train_accuracy: float
    test_accuracy: float
    profil: dict[str, Any]
    journal: str
    dossier_archive: str | None
    courbe_csv: str | None
    phase: str


def _bool_cpp(valeur: bool) -> str:
    return "true" if valeur else "false"


def profil_defaut(cycle: int = 1) -> dict[str, Any]:
    return {
        "cycle": cycle,
        "facteur_lambda_l2": 1.0,
        "facteur_lambda_msv": 1.0,
        "facteur_sigma_rbf": 1.0,
        "facteur_k_rbf": 1.0,
        "rbf_normalisation_l2": False,
        "linear_normalisation_l2": False,
        "pmc_essais_binaires": True,
        "k_knn_force": 0,
        "desactiver_norm_knn": False,
        "facteur_lr_pmc": 1.0,
        "facteur_neurones_pmc": 1.0,
        "facteur_nb_essais_pmc": 1.0,
        "facteur_kmax_pmc": 1.0,
        "graine": 42,
        "fraction": 0.8,
        "threads": 16,
    }


def normaliser_profil(brut: dict | None, *, cycle: int | None = None) -> dict[str, Any]:
    base = profil_defaut(cycle or 1)
    if brut:
        for cle in CLES_PROFIL:
            if cle in brut:
                base[cle] = brut[cle]
    if cycle is not None:
        base["cycle"] = cycle
    return base


def _trouver_courbe(archive: str, iteration: int, cible: Cible, prefixe: str) -> str | None:
    racine = DOSSIER_DATASETS / "sujet" / archive / f"iter_{iteration:02d}"
    for sous in ("resultats", cible, "genre", "mode"):
        p = racine / sous / f"{prefixe}_courbe.csv"
        if p.is_file():
            return str(p)
    return None


def _prefixe_depuis_id(identifiant: str) -> str:
    return {
        "classification_lineaire": "classification_lineaire",
        "msv": "msv",
        "rbf": "rbf",
        "pmc_tanh": "pmc_tanh",
        "algorithme_personnalise": "algorithme_personnalise",
    }.get(identifiant, identifiant)


def extraire_meilleur_depuis_journal(
    chemin_journal: Path,
    *,
    identifiant: str,
    cible: Cible,
) -> MeilleurModele | None:
    if not chemin_journal.is_file():
        return None
    data = json.loads(chemin_journal.read_text(encoding="utf-8"))
    meilleur: tuple[float, float, int, dict] | None = None
    for dec in data.get("decisions", []):
        if dec.get("statut") != "ok":
            continue
        for met in dec.get("metriques", []):
            if met.get("cible") != cible:
                continue
            te = float(met.get("test_accuracy") or 0.0)
            tr = float(met.get("train_accuracy") or 0.0)
            if meilleur is None or te > meilleur[0] or (te == meilleur[0] and tr > meilleur[1]):
                meilleur = (te, tr, int(dec["id"]), dict(dec.get("profil") or {}))
    if meilleur is None:
        return None
    te, tr, iteration, profil_brut = meilleur
    archive = ARCHIVES.get((identifiant, cible))
    courbe = _trouver_courbe(archive, iteration, cible, _prefixe_depuis_id(identifiant)) if archive else None
    return MeilleurModele(
        identifiant=identifiant,
        cible=cible,
        libelle=LIBELLES_CLIENT.get(identifiant, identifiant),
        iteration=iteration,
        train_accuracy=tr,
        test_accuracy=te,
        profil=normaliser_profil(profil_brut, cycle=iteration),
        journal=chemin_journal.name,
        dossier_archive=archive,
        courbe_csv=courbe,
        phase=str((profil_brut or {}).get("phase_suite") or "optimisation"),
    )


def reconstruire_registre() -> dict[str, Any]:
    sujet = DOSSIER_DATASETS / "sujet"
    sorties: dict[str, Any] = {"version": 1, "cibles": {"genre": {}, "mode": {}}}
    for (identifiant, cible), nom_journal in JOURNAUX.items():
        modele = extraire_meilleur_depuis_journal(
            sujet / nom_journal,
            identifiant=identifiant,
            cible=cible,
        )
        if modele is None:
            continue
        sorties["cibles"][cible][identifiant] = {
            "libelle": modele.libelle,
            "iteration": modele.iteration,
            "train_accuracy": modele.train_accuracy,
            "test_accuracy": modele.test_accuracy,
            "journal": modele.journal,
            "dossier_archive": modele.dossier_archive,
            "courbe_csv": modele.courbe_csv,
            "phase": modele.phase,
            "profil": modele.profil,
            "parametres_optimisation": {
                "graine": modele.profil.get("graine", 42),
                "fraction_train": modele.profil.get("fraction", 0.8),
                "threads": modele.profil.get("threads", 16),
                "cible": cible,
            },
        }
    FICHIER_REGISTRE.parent.mkdir(parents=True, exist_ok=True)
    FICHIER_REGISTRE.write_text(
        json.dumps(sorties, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return sorties


def charger_registre(*, reconstruire_si_absent: bool = True) -> dict[str, Any]:
    if not FICHIER_REGISTRE.is_file():
        if reconstruire_si_absent:
            return reconstruire_registre()
        return {"version": 1, "cibles": {"genre": {}, "mode": {}}}
    return json.loads(FICHIER_REGISTRE.read_text(encoding="utf-8"))


def lister_meilleurs(cible: Cible) -> list[dict[str, Any]]:
    reg = charger_registre()
    bloc = reg.get("cibles", {}).get(cible, {})
    lignes = [{"identifiant": identifiant, **info} for identifiant, info in bloc.items()]
    lignes.sort(key=lambda x: -float(x.get("test_accuracy") or 0))
    return lignes


def obtenir_meilleur(identifiant: str, cible: Cible) -> dict[str, Any] | None:
    reg = charger_registre()
    return reg.get("cibles", {}).get(cible, {}).get(identifiant)


def obtenir_meilleur_depuis_libelle(libelle: str, cible: Cible) -> dict[str, Any] | None:
    algo = depuis_libelle_client(libelle)
    mapping = {
        "classification_lineaire": "classification_lineaire",
        "msv": "msv",
        "rbf": "rbf",
        "pmc_tanh": "pmc_tanh",
        "algorithme_personnalise": "algorithme_personnalise",
    }
    cle = mapping.get(algo.identifiant)
    if not cle:
        return None
    info = obtenir_meilleur(cle, cible)
    if info is None:
        return None
    return {"identifiant": cle, **info}


def ecrire_tuning_hpp(profil: dict[str, Any]) -> Path:
    p = normaliser_profil(profil)
    contenu = f"""#pragma once
/// Généré par api/services/meilleurs_hyperparametres.py — cycle {p["cycle"]}
struct GameplayCycleTuning {{
    int cycle;
    double facteur_lambda_l2;
    double facteur_lambda_msv;
    double facteur_sigma_rbf;
    double facteur_k_rbf;
    bool rbf_normalisation_l2;
    bool linear_normalisation_l2;
    bool pmc_essais_binaires;
    int k_knn_force;
    bool desactiver_norm_knn;
    double facteur_lr_pmc;
    double facteur_neurones_pmc;
    double facteur_nb_essais_pmc;
    double facteur_kmax_pmc;
}};

inline GameplayCycleTuning tuning_gameplay_cycle()
{{
    return {{
        {int(p["cycle"])},
        {float(p["facteur_lambda_l2"])},
        {float(p["facteur_lambda_msv"])},
        {float(p["facteur_sigma_rbf"])},
        {float(p["facteur_k_rbf"])},
        {_bool_cpp(bool(p["rbf_normalisation_l2"]))},
        {_bool_cpp(bool(p["linear_normalisation_l2"]))},
        {_bool_cpp(bool(p["pmc_essais_binaires"]))},
        {int(p.get("k_knn_force", 0))},
        {_bool_cpp(bool(p.get("desactiver_norm_knn", False)))},
        {float(p["facteur_lr_pmc"])},
        {float(p["facteur_neurones_pmc"])},
        {float(p["facteur_nb_essais_pmc"])},
        {float(p["facteur_kmax_pmc"])},
    }};
}}
"""
    FICHIER_TUNING.write_text(contenu, encoding="utf-8")
    return FICHIER_TUNING


def compiler_binaire(nom_binaire: str) -> None:
    make = shutil.which("mingw32-make") or shutil.which("make")
    if not make:
        raise RuntimeError("mingw32-make / make introuvable — impossible de recompiler le tuning.")
    for obj in ("lancer_taches.o", f"{nom_binaire}.o"):
        chemin = DOSSIER_BUILD / obj
        if chemin.is_file():
            chemin.unlink()
    proc = subprocess.run(
        [make, "-C", str(DOSSIER_BUILD), nom_binaire],
        capture_output=True,
        text=True,
        env=environnement_sous_processus_cpp(),
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Échec compilation {nom_binaire}:\n{proc.stdout[-2000:]}\n{proc.stderr[-2000:]}"
        )


def appliquer_profil_et_compiler(algorithme: AlgorithmeMl, profil: dict[str, Any]) -> dict[str, Any]:
    profil_n = normaliser_profil(profil)
    ecrire_tuning_hpp(profil_n)
    compiler_binaire(algorithme.executable_cpp)
    return profil_n


def synchroniser_profil_apres_entrainement(
    algorithme: AlgorithmeMl,
    cible: Cible,
    profil: dict[str, Any],
) -> None:
    destination = dossier_resultats_pour_cible(cible)
    destination.mkdir(parents=True, exist_ok=True)
    synchroniser_profil_inference(destination, algorithme, normaliser_profil(profil))


def formater_profil_lisible(profil: dict[str, Any], identifiant: str) -> str:
    p = normaliser_profil(profil)
    if identifiant == "classification_lineaire":
        return f"λ_L2×{p['facteur_lambda_l2']}, norm_L2={p['linear_normalisation_l2']}"
    if identifiant == "msv":
        return f"λ_MSV×{p['facteur_lambda_msv']}, norm_L2={p['linear_normalisation_l2']}"
    if identifiant == "rbf":
        return f"σ×{p['facteur_sigma_rbf']}, K×{p['facteur_k_rbf']}, norm_L2={p['rbf_normalisation_l2']}"
    if identifiant == "pmc_tanh":
        return (
            f"lr×{p['facteur_lr_pmc']}, neur×{p['facteur_neurones_pmc']}, "
            f"essais×{p['facteur_nb_essais_pmc']}, kmax×{p['facteur_kmax_pmc']}"
        )
    if identifiant == "algorithme_personnalise":
        return f"k={p['k_knn_force'] or 'auto'}, désact_norm={p['desactiver_norm_knn']}"
    return str({k: p[k] for k in ("facteur_lr_pmc", "facteur_lambda_l2", "facteur_lambda_msv") if k in p})


def partition_depuis_libelle(libelle: str) -> PartitionClient:
    for cle, texte in LIBELLES_PARTITION.items():
        if texte == libelle:
            return cle
    bas = libelle.strip().lower()
    if "pilote" in bas or "essai" in bas or "10" in bas:
        return "pilote_10"
    if "cas" in bas or "cours" in bas:
        return "cas_de_tests"
    if "train" in bas or "entraînement" in bas or "entrainement" in bas or "80" in bas:
        return "train_80"
    return "test_20"


def resume_registre_texte(cible: Cible) -> str:
    lignes = [f"=== Meilleurs hyperparamètres — {cible} ==="]
    for info in lister_meilleurs(cible):
        lignes.append(
            f"- {info['libelle']}: test={100 * float(info['test_accuracy']):.1f}% "
            f"train={100 * float(info['train_accuracy']):.1f}% "
            f"(it. {info['iteration']}) | {formater_profil_lisible(info['profil'], info['identifiant'])}"
        )
    lignes.append(f"\nFichier : {FICHIER_REGISTRE}")
    return "\n".join(lignes)

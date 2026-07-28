"""Chargement de datasets (logique partagée client + API REST)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from api.donnees.chemins_jeux import assurer_chemins_cas_tests
from api.services.dataset import DatasetPrepare, est_dossier_cas_tests, jeu_brute_valide

CibleClassification = str


@dataclass
class ResultatChargement:
    ok: bool
    message: str
    dossier_jeu: Path | None = None
    dataset: DatasetPrepare | None = None
    cible: CibleClassification | None = None


def _cible_depuis_libelle(libelle: str) -> CibleClassification:
    if libelle.strip().lower().startswith("mode"):
        return "mode"
    return "genre"


def charger_dataset_depuis_chemin(
    chemin: Path,
    *,
    type_dataset: str,
    libelle_cible: str = "Genre de jeu",
    preparer_brut: Callable[..., DatasetPrepare],
    preparer_traite: Callable[..., DatasetPrepare],
    charger_npy: Callable[..., DatasetPrepare],
    pointer_dossier: Callable[[Path], Path],
) -> ResultatChargement:
    cible = _cible_depuis_libelle(libelle_cible)
    chemin = chemin.resolve()

    try:
        type_min = type_dataset.strip().lower()

        if chemin.is_file() and chemin.suffix.lower() == ".csv":
            dossier_jeu = chemin.parent
            assurer_chemins_cas_tests(dossier_jeu, chemin.name)
            pointer_dossier(dossier_jeu)
            return ResultatChargement(
                ok=True,
                message=f"CSV chargé : {chemin.name}",
                dossier_jeu=dossier_jeu.resolve(),
                cible=cible,
            )

        if not chemin.is_dir():
            return ResultatChargement(ok=False, message=f"Dossier introuvable : {chemin}")

        # Cas de tests : on pointe le dossier CSV sans vectorisation
        if "autre" in type_min or "cas" in type_min or est_dossier_cas_tests(chemin):
            assurer_chemins_cas_tests(chemin)
            dossier = pointer_dossier(chemin)
            return ResultatChargement(
                ok=True,
                message="Cas de tests chargé.",
                dossier_jeu=dossier.resolve(),
                cible=cible,
            )

        if "brut" in type_min:
            # Vecteurs déjà consolidés (X.npy / vecteurs/N) : synchroniser sans re-scanner les images.
            if jeu_brute_valide(chemin):
                dataset = charger_npy(chemin, cible=cible)
                return ResultatChargement(
                    ok=True,
                    message="Jeu brut synchronisé (vecteurs existants).",
                    dossier_jeu=dataset.dossier_jeu,
                    dataset=dataset,
                    cible=cible,
                )
            # Sinon : pipeline images → npy (dossier avec captures brutes).
            dataset = preparer_brut(chemin, cible=cible)
            return ResultatChargement(
                ok=True,
                message="Jeu brut vectorisé et synchronisé.",
                dossier_jeu=dataset.dossier_jeu,
                dataset=dataset,
                cible=cible,
            )

        if "trait" in type_min:
            dataset = preparer_traite(chemin, cible=cible)
            return ResultatChargement(
                ok=True,
                message="Images traitées et vectorisées.",
                dossier_jeu=dataset.dossier_jeu,
                dataset=dataset,
                cible=cible,
            )

        dossier = pointer_dossier(chemin)
        return ResultatChargement(
            ok=True,
            message=f"Dossier pointé : {dossier.name}",
            dossier_jeu=dossier.resolve(),
            cible=cible,
        )
    except Exception as erreur:
        return ResultatChargement(ok=False, message=str(erreur))

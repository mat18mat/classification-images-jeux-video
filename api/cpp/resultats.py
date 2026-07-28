"""Lecture des CSV produits par le C++ (`*_metrics.csv`, `*_poids.csv`)."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

from api.config import DOSSIER_RESULTATS
from api.registre_algorithmes import AlgorithmeMl, lister_algorithmes


@dataclass
class MetriquesModele:
    prefixe: str
    valeurs: dict[str, float] = field(default_factory=dict)
    chemin: Path | None = None

    def get(self, cle: str, defaut: float | None = None) -> float | None:
        return self.valeurs.get(cle, defaut)


def _fichier_metrics(prefixe: str, dossier: Path) -> Path:
    return dossier / f"{prefixe}_metrics.csv"


def lire_metrics_csv(chemin: Path) -> dict[str, float]:
    if not chemin.is_file():
        return {}
    valeurs: dict[str, float] = {}
    with chemin.open(newline="", encoding="utf-8") as fichier:
        for ligne in csv.DictReader(fichier):
            nom = ligne.get("nom")
            valeur = ligne.get("valeur")
            if nom and valeur is not None:
                try:
                    valeurs[nom] = float(valeur)
                except ValueError:
                    continue
    return valeurs


def lire_metriques(
    algorithme: AlgorithmeMl,
    dossier: Path | None = None,
) -> MetriquesModele:
    dossier_resultats = dossier or DOSSIER_RESULTATS
    chemin = _fichier_metrics(algorithme.prefixe_resultats, dossier_resultats)
    return MetriquesModele(
        prefixe=algorithme.prefixe_resultats,
        valeurs=lire_metrics_csv(chemin),
        chemin=chemin if chemin.is_file() else None,
    )


def lire_toutes_les_metriques(dossier: Path | None = None) -> list[MetriquesModele]:
    dossier_resultats = dossier or DOSSIER_RESULTATS
    return [lire_metriques(algo, dossier_resultats) for algo in lister_algorithmes()]


def maj_parametre_csv(chemin: Path, nom: str, valeur: float) -> None:
    """Ajoute ou met à jour une entrée dans un CSV parametres (nom,valeur)."""
    valeurs = lire_parametres_csv(chemin)
    valeurs[nom] = float(valeur)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", newline="", encoding="utf-8") as fichier:
        writer = csv.writer(fichier)
        writer.writerow(["nom", "valeur"])
        for cle in sorted(valeurs):
            writer.writerow([cle, valeurs[cle]])


def synchroniser_profil_inference(
    dossier: Path,
    algorithme: AlgorithmeMl,
    profil: dict,
) -> None:
    """Persiste le profil d'entraînement pour l'inférence Python (L2, etc.)."""
    import json

    sidecar = dossier / f"{algorithme.prefixe_resultats}_profil.json"
    sidecar.write_text(json.dumps(profil, indent=2, ensure_ascii=False), encoding="utf-8")
    chemin = dossier / f"{algorithme.prefixe_resultats}_parametres.csv"
    if algorithme.type_inférence in ("lineaire", "msv") and "linear_normalisation_l2" in profil:
        maj_parametre_csv(
            chemin,
            "normalisation_l2",
            1.0 if profil["linear_normalisation_l2"] else 0.0,
        )
    if algorithme.type_inférence == "rbf" and "rbf_normalisation_l2" in profil:
        maj_parametre_csv(
            chemin,
            "normalisation_l2",
            1.0 if profil["rbf_normalisation_l2"] else 0.0,
        )


def lire_parametres_csv(chemin: Path) -> dict[str, float]:
    if not chemin.is_file():
        return {}
    valeurs: dict[str, float] = {}
    with chemin.open(newline="", encoding="utf-8") as fichier:
        for ligne in csv.DictReader(fichier):
            nom = ligne.get("nom")
            valeur = ligne.get("valeur")
            if nom and valeur is not None:
                try:
                    valeurs[nom] = float(valeur)
                except ValueError:
                    continue
    return valeurs


def lire_poids_csv(chemin: Path) -> list[float]:
    if not chemin.is_file():
        return []
    poids: list[float] = []
    with chemin.open(newline="", encoding="utf-8") as fichier:
        lecteur = csv.DictReader(fichier)
        if lecteur.fieldnames and "valeur" in lecteur.fieldnames:
            for ligne in lecteur:
                poids.append(float(ligne["valeur"]))
        else:
            fichier.seek(0)
            for ligne in csv.reader(fichier):
                if ligne:
                    poids.append(float(ligne[0]))
    return poids


def chemin_poids(algorithme: AlgorithmeMl, dossier: Path) -> Path | None:
    if algorithme.fichier_modele_persistant:
        chemin = dossier / algorithme.fichier_modele_persistant
        if chemin.is_file():
            return chemin
    chemin = dossier / f"{algorithme.prefixe_resultats}_poids.csv"
    return chemin if chemin.is_file() else None


def chemin_modele_pmc_rbf(algorithme: AlgorithmeMl, dossier: Path) -> Path | None:
    if algorithme.fichier_modele_persistant:
        chemin = dossier / algorithme.fichier_modele_persistant
        return chemin if chemin.is_file() else None
    return None


def vider_dossier_resultats(dossier: Path | None = None) -> None:
    """Supprime les CSV/PNG globaux avant un nouvel entraînement (évite métriques pilote obsolètes)."""
    cible = dossier or DOSSIER_RESULTATS
    cible.mkdir(parents=True, exist_ok=True)
    for fichier in cible.iterdir():
        if fichier.is_file():
            fichier.unlink()

"""Formatage des résultats d'entraînement pour l'UI."""

from __future__ import annotations

from pathlib import Path

from api.registre_algorithmes import AlgorithmeMl
from api.services.rapport_entrainement import (
    RapportEntrainement,
    formater_meilleur_essai,
)
from api.services.rapport_entrainement import _tracer_convergence


def formater_resultats_entrainement(
    rapports: list[RapportEntrainement],
    *,
    dossier_jeu: Path | None = None,
    cible: str = "genre",
    algorithme: AlgorithmeMl | None = None,
) -> str:
    lignes: list[str] = []
    if dossier_jeu is not None:
        lignes.append(f"Jeu : {dossier_jeu}")
    lignes.append(f"Cible : {cible}")
    for rapport in rapports:
        if algorithme is not None and rapport.algorithme.prefixe_resultats != algorithme.prefixe_resultats:
            continue
        lignes.append(f"\n=== {rapport.algorithme.libelle_client} ===")
        if rapport.metriques:
            for cle, valeur in rapport.metriques.items():
                lignes.append(f"  {cle} : {valeur:.6g}")
        if rapport.meilleur_essai is not None:
            lignes.append(formater_meilleur_essai(rapport.meilleur_essai, rapport.algorithme.libelle_client))
    return "\n".join(lignes) if lignes else "Aucun rapport disponible."


def regenerer_png_convergence(
    dossier_rapport: Path,
    *,
    prefixe: str,
    libelle_algo: str,
    meilleur_essai=None,
) -> Path | None:
    courbe = dossier_rapport / "courbe.csv"
    if not courbe.is_file():
        courbe_alt = dossier_rapport.parent.parent / "resultats" / f"{prefixe}_courbe.csv"
        if courbe_alt.is_file():
            courbe = courbe_alt
        else:
            return None
    destination = dossier_rapport / "convergence.png"
    return _tracer_convergence(courbe, destination, libelle_algo)

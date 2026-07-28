"""
Inférence « un contre tous » pour la classification linéaire et le SVM.

Chaque classe possède un vecteur de poids ; on retient celle avec le meilleur score.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np


def predire_un_contre_tous(
    vecteur: np.ndarray,
    poids_par_classe: list[np.ndarray],
    noms_classes: list[str],
) -> tuple[int, str, dict[str, float]]:
    scores: dict[str, float] = {}
    meilleur_indice = 0
    meilleur_score = -np.inf

    for indice, poids in enumerate(poids_par_classe):
        score = float(np.dot(vecteur, poids))
        nom = noms_classes[indice] if indice < len(noms_classes) else str(indice)
        scores[nom] = score
        if score > meilleur_score:
            meilleur_score = score
            meilleur_indice = indice

    nom_classe = (
        noms_classes[meilleur_indice]
        if meilleur_indice < len(noms_classes)
        else str(meilleur_indice)
    )
    return meilleur_indice, nom_classe, scores


def charger_poids_multi_classes(
    chemin_csv: str | None,
    nombre_classes: int,
    dimension: int,
) -> list[np.ndarray]:
    from api.cpp.resultats import lire_poids_csv

    if chemin_csv is None:
        return []

    poids_plats = lire_poids_csv(Path(chemin_csv))
    if not poids_plats:
        return []

    par_classe: list[np.ndarray] = []
    taille_bloc = dimension + 1  # biais + poids
    for indice in range(nombre_classes):
        debut = indice * taille_bloc
        segment = poids_plats[debut : debut + taille_bloc]
        if len(segment) < taille_bloc:
            break
        par_classe.append(np.asarray(segment[1:], dtype=np.float64))
    return par_classe

"""Inférence k-NN depuis le CSV exporté par `demo_algorithme_personnalise`."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass
class ModeleKnn:
    k: int
    classification: bool
    nb_features: int
    nb_sorties: int
    features: np.ndarray
    cibles: np.ndarray
    normalisation_l2: bool = False


def _normaliser_l2(x: np.ndarray) -> np.ndarray:
    n = float(np.linalg.norm(x))
    if n < 1e-12:
        return x
    return x / n


def lire_modele_knn(chemin: Path) -> ModeleKnn | None:
    if not chemin.is_file():
        return None

    meta: dict[str, str] = {}
    points: list[list[float]] = []

    with chemin.open(newline="", encoding="utf-8") as fichier:
        for ligne in csv.DictReader(fichier):
            tag = ligne.get("cle", "")
            if tag in {"type", "k", "nb_features", "nb_sorties", "classification", "normalisation_l2"}:
                meta[tag] = ligne.get("valeur", "")
                continue
            if tag != "point":
                continue
            reste = ligne.get(None)
            if not reste:
                continue
            valeurs = [float(ligne["valeur"])] + [float(v) for v in reste]
            points.append(valeurs[1:])

    if not points or "k" not in meta:
        return None

    nb_features = int(meta.get("nb_features", 0))
    nb_sorties = int(meta.get("nb_sorties", 1))
    if nb_features <= 0:
        return None

    matrice = np.asarray(points, dtype=np.float64)
    features = matrice[:, :nb_features]
    cibles = matrice[:, nb_features:]
    norm_l2 = meta.get("normalisation_l2", "0") == "1" or nb_features >= 256
    if norm_l2:
        norms = np.linalg.norm(features, axis=1, keepdims=True)
        norms = np.maximum(norms, 1e-12)
        features = features / norms
    return ModeleKnn(
        k=int(meta["k"]),
        classification=meta.get("classification", "1") == "1",
        nb_features=nb_features,
        nb_sorties=nb_sorties,
        features=features,
        cibles=cibles,
        normalisation_l2=norm_l2,
    )


def predire_knn(vecteur: np.ndarray, modele: ModeleKnn) -> np.ndarray:
    """Retourne le vecteur de sortie (one-hot ou scalaire) comme le C++."""
    x = np.asarray(vecteur, dtype=np.float64).ravel()
    if x.size != modele.nb_features:
        raise ValueError(f"Dimension {x.size}, attendue {modele.nb_features}")

    if modele.normalisation_l2:
        x = _normaliser_l2(x)

    distances = np.sum((modele.features - x) ** 2, axis=1)
    k = min(modele.k, len(distances))
    voisins = np.argpartition(distances, k - 1)[:k]

    if modele.classification:
        if modele.nb_sorties <= 1:
            votes_pos = float(np.sum(modele.cibles[voisins, 0] >= 0.0))
            return np.array([1.0 if votes_pos >= k / 2.0 else -1.0], dtype=np.float64)

        votes = np.sum(modele.cibles[voisins] > 0.0, axis=0)
        gagnante = int(np.argmax(votes))
        one_hot = np.full(modele.nb_sorties, -1.0, dtype=np.float64)
        one_hot[gagnante] = 1.0
        return one_hot

    moyenne = float(np.mean(modele.cibles[voisins, 0]))
    return np.array([moyenne], dtype=np.float64)


def predire_knn_simple(
    vecteur: np.ndarray,
    chemin_modele: Path,
    noms_classes: list[str],
) -> tuple[int, str, dict[str, float]]:
    modele = lire_modele_knn(chemin_modele)
    if modele is None:
        raise FileNotFoundError(f"Modèle k-NN absent : {chemin_modele}")

    sortie = predire_knn(vecteur, modele)
    if modele.classification:
        if modele.nb_sorties <= 1:
            classe_id = 0 if sortie[0] >= 0.0 else 1
            nom = noms_classes[classe_id] if classe_id < len(noms_classes) else str(classe_id)
            score = float(np.sum(modele.cibles[:, 0] >= 0.0) / len(modele.cibles))
            return classe_id, nom, {nom: score}

        classe_id = int(np.argmax(sortie))
        nom = noms_classes[classe_id] if classe_id < len(noms_classes) else str(classe_id)
        scores = {
            noms_classes[i]: float(sortie[i])
            for i in range(min(len(noms_classes), len(sortie)))
        }
        return classe_id, nom, scores

    valeur = float(sortie[0])
    return 0, f"{valeur:.4g}", {"regression": valeur}


def grille_classes_knn(
    modele: ModeleKnn,
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    *,
    resolution: int = 140,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if modele.nb_features != 2:
        raise ValueError("grille_classes_knn : attendu 2 features")
    xmin, xmax = xlim
    ymin, ymax = ylim
    xx, yy = np.meshgrid(
        np.linspace(xmin, xmax, resolution),
        np.linspace(ymin, ymax, resolution),
    )
    zz = np.zeros_like(xx, dtype=int)
    for i in range(xx.shape[0]):
        for j in range(xx.shape[1]):
            vecteur = np.array([xx[i, j], yy[i, j]], dtype=np.float64)
            pred = predire_knn(vecteur, modele)
            if modele.nb_sorties <= 1:
                zz[i, j] = 0 if pred[0] >= 0.0 else 1
            else:
                zz[i, j] = int(np.argmax(pred))
    return xx, yy, zz

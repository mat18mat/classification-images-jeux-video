"""Archivage horodaté des entraînements gameplay (métriques, graphiques, captures)."""

from __future__ import annotations

import csv
import json
import shutil
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from api.config import (
    DOSSIER_RESULTATS,
    DOSSIER_RUNS_GAMEPLAY,
    FICHIER_HISTORIQUE_RUNS,
    FICHIER_INDEX_RUNS_GAMEPLAY,
    racine_projet,
)
from api.cpp.resultats import lire_metrics_csv
from api.images.vectorisation_sujet import ID_VERS_GENRE, ID_VERS_MODE
from api.registre_algorithmes import AlgorithmeMl, lister_algorithmes
from api.services.evaluation_jeu import (
    evaluer_avec_matrice_confusion,
    evaluer_modele_sur_test,
    evaluer_tous_les_modeles_entraines,
)
from api.services.modeles_cible import dossier_resultats_pour_cible
from api.services.partition_jeu import assurer_partition, resume_partition
from api.services.rapport_entrainement import (
    RapportEntrainement,
    _tracer_convergence,
    serialiser_rapport,
    tracer_courbe_perte_et_deplacement,
)
from api.services.partition_jeu import FRACTION_PILOT_DEFAUT, mode_pilot_actif
from api.services.resolution_gameplay import charger_matrices_resolution, lire_resolution_active

CibleClassification = str

_COLONNES_HISTORIQUE = (
    "run_id",
    "date_iso",
    "cible",
    "algorithmes",
    "resolution",
    "nb_train",
    "nb_test",
    "precision_train",
    "precision_test",
    "code_retour",
    "description",
    "dossier_run",
)


def _libelles_classe(cible: str) -> dict[int, str]:
    return ID_VERS_GENRE if cible == "genre" else ID_VERS_MODE


def nouveau_id_run(*, cible: str, suffixe: str = "") -> str:
    horodatage = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = f"{horodatage}_{cible}"
    return f"{base}_{suffixe}" if suffixe else base


def dossier_run(run_id: str) -> Path:
    return DOSSIER_RUNS_GAMEPLAY / run_id


def _relatif(chemin: Path | None) -> str | None:
    if chemin is None:
        return None
    try:
        return str(chemin.resolve().relative_to(racine_projet()))
    except ValueError:
        return str(chemin)


def _copier_resultats_cpp(
    destination: Path,
    cible: str,
    *,
    prefixes: list[str] | None = None,
) -> list[str]:
    """Copie les CSV C++ (dossier cible puis repli global), filtrés par préfixe algo."""
    destination.mkdir(parents=True, exist_ok=True)
    copies: list[str] = []
    sources = (dossier_resultats_pour_cible(cible), DOSSIER_RESULTATS)
    vus: set[str] = set()
    for source_dir in sources:
        if not source_dir.is_dir():
            continue
        for fichier in source_dir.iterdir():
            if not fichier.is_file():
                continue
            if prefixes and not any(fichier.name.startswith(f"{p}_") for p in prefixes):
                continue
            if fichier.name in vus:
                continue
            shutil.copy2(fichier, destination / fichier.name)
            vus.add(fichier.name)
            copies.append(fichier.name)
    return copies


def _archiver_rapports_algo(
    rapports: list[RapportEntrainement],
    dossier_run_local: Path,
) -> list[dict]:
    dossier_rapports = dossier_run_local / "rapports"
    serialises: list[dict] = []
    for rapport in rapports:
        dest = dossier_rapports / rapport.algorithme.prefixe_resultats
        if rapport.dossier_rapport.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
            for fichier in rapport.dossier_rapport.iterdir():
                if fichier.is_file():
                    shutil.copy2(fichier, dest / fichier.name)
        serialises.append(serialiser_rapport(rapport))
    return serialises


def _score_train(metriques: dict[str, float]) -> float | None:
    if "precision" in metriques:
        return float(metriques["precision"])
    if "taux_erreur" in metriques:
        return 1.0 - float(metriques["taux_erreur"])
    return None


def _tracer_distribution(
    etiquettes: np.ndarray,
    destination: Path,
    *,
    titre: str,
    libelles: dict[int, str],
) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    unique, counts = np.unique(etiquettes, return_counts=True)
    noms = [libelles.get(int(v), str(v)) for v in unique]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(noms, counts, color="steelblue")
    ax.set_title(titre)
    ax.set_ylabel("effectif")
    fig.tight_layout()
    fig.savefig(destination, dpi=110)
    plt.close(fig)
    return destination


def _tracer_comparaison(
    paires: list[tuple[str, float]],
    destination: Path,
    *,
    titre: str,
) -> Path | None:
    if not paires:
        return None
    destination.parent.mkdir(parents=True, exist_ok=True)
    noms = [nom for nom, _ in paires]
    scores = [score for _, score in paires]
    fig, ax = plt.subplots(figsize=(8, max(3, len(noms) * 0.45)))
    ax.barh(noms, scores, color="tab:green")
    ax.set_xlim(0, 1)
    ax.set_xlabel("précision")
    ax.set_title(titre)
    fig.tight_layout()
    fig.savefig(destination, dpi=110)
    plt.close(fig)
    return destination


def _tracer_confusion_etiquetee(
    attendus: list[int],
    predictions: list[int],
    destination: Path,
    *,
    titre: str,
    libelles: dict[int, str],
) -> Path:
    from sklearn.metrics import confusion_matrix

    destination.parent.mkdir(parents=True, exist_ok=True)
    labels = sorted(set(attendus) | set(predictions) - {-1})
    if not labels:
        labels = sorted(libelles.keys())
    matrice = confusion_matrix(attendus, predictions, labels=labels)
    noms = [libelles.get(v, str(v)) for v in labels]
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    im = ax.imshow(matrice, cmap="Blues")
    ax.set_xticks(range(len(labels)), noms, rotation=30, ha="right")
    ax.set_yticks(range(len(labels)), noms)
    ax.set_xlabel("prédit")
    ax.set_ylabel("réel")
    ax.set_title(titre)
    for i in range(matrice.shape[0]):
        for j in range(matrice.shape[1]):
            ax.text(j, i, str(matrice[i, j]), ha="center", va="center", color="black", fontsize=9)
    fig.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout()
    fig.savefig(destination, dpi=110)
    plt.close(fig)
    return destination


def _generer_captures_vecteurs(
    dossier_jeu: Path,
    dossier_captures: Path,
    *,
    resolution: int,
    cible: str,
) -> list[Path]:
    """Miniatures reconstruites depuis X.npy (équivalent visuel des captures)."""
    dossier_captures.mkdir(parents=True, exist_ok=True)
    x, y_genre, y_mode = charger_matrices_resolution(dossier_jeu, resolution)
    y = y_genre if cible == "genre" else y_mode
    libelles = _libelles_classe(cible)
    side = resolution
    produits: list[Path] = []

    fig, axes = plt.subplots(2, 3, figsize=(9, 6))
    axes_flat = axes.flatten()
    classes_vues: set[int] = set()
    for indice in range(len(y)):
        classe = int(y[indice])
        if classe in classes_vues or len(classes_vues) >= 6:
            continue
        classes_vues.add(classe)
        vecteur = np.asarray(x[indice], dtype=float).reshape(side, side, 3)
        vecteur = np.clip(vecteur, 0.0, 1.0)
        ax = axes_flat[len(classes_vues) - 1]
        ax.imshow(vecteur)
        ax.set_title(libelles.get(classe, str(classe)))
        ax.axis("off")
        chemin = dossier_captures / f"echantillon_{libelles.get(classe, classe)}.png"
        fig_ind = plt.figure(figsize=(2.5, 2.5))
        plt.imshow(vecteur)
        plt.axis("off")
        plt.title(libelles.get(classe, str(classe)), fontsize=9)
        fig_ind.tight_layout()
        fig_ind.savefig(chemin, dpi=100)
        plt.close(fig_ind)
        produits.append(chemin)

    for idx in range(len(classes_vues), len(axes_flat)):
        axes_flat[idx].axis("off")
    fig.suptitle(f"Échantillons dataset ({cible}, rés. {resolution})")
    fig.tight_layout()
    mosaique = dossier_captures / f"mosaique_echantillons_{cible}.png"
    fig.savefig(mosaique, dpi=110)
    plt.close(fig)
    produits.insert(0, mosaique)
    return produits


def _generer_captures_images_brutes(
    dossier_jeu: Path,
    dossier_captures: Path,
) -> list[Path]:
    """Copie une image par genre/mode si l'arborescence brute contient des fichiers."""
    from api.config import EXTENSIONS_IMAGE

    produits: list[Path] = []
    dossier_captures.mkdir(parents=True, exist_ok=True)
    for genre in ("FPS", "MOBA", "RTS"):
        for mode in ("Solo", "Multijoueur"):
            dossier = dossier_jeu / genre / mode
            if not dossier.is_dir():
                continue
            for fichier in sorted(dossier.iterdir()):
                if fichier.suffix.lower() not in EXTENSIONS_IMAGE:
                    continue
                dest = dossier_captures / f"{genre}_{mode}{fichier.suffix.lower()}"
                shutil.copy2(fichier, dest)
                produits.append(dest)
                break
    return produits


def generer_graphiques_run(
    dossier_run_local: Path,
    dossier_jeu: Path,
    *,
    cible: str,
    algorithmes: list[AlgorithmeMl] | None = None,
) -> list[Path]:
    """Graphiques de convergence, comparaison et matrices de confusion (jeu test 20 %)."""
    resolution = lire_resolution_active()
    x, y_genre, y_mode = charger_matrices_resolution(dossier_jeu, resolution)
    libelles = _libelles_classe(cible)
    dossier_graphiques = dossier_run_local / "graphiques"
    dossier_graphiques.mkdir(parents=True, exist_ok=True)
    produits: list[Path] = []

    _tracer_distribution(
        y_genre,
        dossier_graphiques / "distribution_genre.png",
        titre="Distribution classes (genre)",
        libelles=ID_VERS_GENRE,
    )
    _tracer_distribution(
        y_mode,
        dossier_graphiques / "distribution_mode.png",
        titre="Distribution classes (mode)",
        libelles=ID_VERS_MODE,
    )
    produits.extend(
        [
            dossier_graphiques / "distribution_genre.png",
            dossier_graphiques / "distribution_mode.png",
        ]
    )

    dossier_cpp = dossier_run_local / "resultats_cpp"
    liste = algorithmes or [
        a for a in lister_algorithmes() if a.type_inférence in ("lineaire", "msv", "pmc", "rbf")
    ]

    scores_train: list[tuple[str, float]] = []
    for algorithme in liste:
        prefixe = algorithme.prefixe_resultats
        courbe = dossier_cpp / f"{prefixe}_courbe.csv"
        if not courbe.is_file():
            courbe = DOSSIER_RESULTATS / f"{prefixe}_courbe.csv"
        destination = dossier_graphiques / f"convergence_{prefixe}.png"
        png = _tracer_convergence(courbe, destination, algorithme.libelle_client)
        if png is not None:
            produits.append(png)

        destination_dep = dossier_graphiques / f"convergence_perte_deplacement_{prefixe}.png"
        png_dep = tracer_courbe_perte_et_deplacement(courbe, destination_dep, algorithme.libelle_client)
        if png_dep is not None:
            produits.append(png_dep)

        metriques = lire_metrics_csv(dossier_cpp / f"{prefixe}_metrics.csv")
        score = _score_train(metriques)
        if score is not None:
            scores_train.append((algorithme.libelle_client, score))

    cmp_train = _tracer_comparaison(
        scores_train,
        dossier_graphiques / f"comparaison_train_{cible}.png",
        titre=f"Précision entraînement — {cible}"
        + (" (pilote)" if mode_pilot_actif() else " (80 %)"),
    )
    if cmp_train is not None:
        produits.append(cmp_train)

    if not mode_pilot_actif():
        dossier_test = dossier_graphiques / "evaluation_test"
        resultats_test, _, cmp_test, _ = evaluer_tous_les_modeles_entraines(
            dossier_jeu,
            cible=cible,
            dossier_graphiques=dossier_test,
        )
        if cmp_test is not None:
            produits.append(cmp_test)

        scores_test: list[tuple[str, float]] = []
        for algorithme in liste:
            try:
                evaluation, _ = evaluer_avec_matrice_confusion(
                    dossier_jeu,
                    algorithme,
                    cible=cible,
                )
            except (FileNotFoundError, ValueError):
                continue
            scores_test.append((algorithme.libelle_client, evaluation["precision_globale"]))
            chemin = dossier_test / f"confusion_{algorithme.prefixe_resultats}.png"
            _tracer_confusion_etiquetee(
                evaluation["attendus"],
                evaluation["predictions"],
                chemin,
                titre=f"{algorithme.libelle_client} — test 20 %",
                libelles=libelles,
            )
            produits.append(chemin)

        cmp_test2 = _tracer_comparaison(
            scores_test,
            dossier_graphiques / f"comparaison_test_{cible}.png",
            titre=f"Précision jeu de test — {cible} (20 %)",
        )
        if cmp_test2 is not None:
            produits.append(cmp_test2)

    return produits


def _ecrire_metriques_json(
    dossier_donnees: Path,
    *,
    metriques_train: dict[str, float],
    metriques_test: dict[str, dict],
    meilleurs_essais: dict[str, dict | None],
) -> None:
    dossier_donnees.mkdir(parents=True, exist_ok=True)
    (dossier_donnees / "metriques_train.json").write_text(
        json.dumps(metriques_train, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (dossier_donnees / "metriques_test.json").write_text(
        json.dumps(metriques_test, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (dossier_donnees / "meilleurs_essais.json").write_text(
        json.dumps(meilleurs_essais, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _ajouter_historique(ligne: dict[str, str | int | float | None]) -> None:
    FICHIER_HISTORIQUE_RUNS.parent.mkdir(parents=True, exist_ok=True)
    existe = FICHIER_HISTORIQUE_RUNS.is_file()
    with FICHIER_HISTORIQUE_RUNS.open("a", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=_COLONNES_HISTORIQUE)
        if not existe:
            ecrivain.writeheader()
        ecrivain.writerow({col: ligne.get(col, "") for col in _COLONNES_HISTORIQUE})


def _mettre_a_jour_index(entree: dict) -> None:
    FICHIER_INDEX_RUNS_GAMEPLAY.parent.mkdir(parents=True, exist_ok=True)
    if FICHIER_INDEX_RUNS_GAMEPLAY.is_file():
        index = json.loads(FICHIER_INDEX_RUNS_GAMEPLAY.read_text(encoding="utf-8"))
    else:
        index = {"runs": [], "nb_runs": 0}
    runs: list[dict] = index.get("runs", [])
    runs = [r for r in runs if r.get("run_id") != entree.get("run_id")]
    runs.insert(0, entree)
    index["runs"] = runs
    index["nb_runs"] = len(runs)
    index["derniere_mise_a_jour"] = datetime.now().isoformat(timespec="seconds")
    FICHIER_INDEX_RUNS_GAMEPLAY.write_text(
        json.dumps(index, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


@dataclass
class ArchiveRunGameplay:
    run_id: str
    dossier: Path
    config: dict
    graphiques: list[Path]
    captures: list[Path]


def archiver_run_gameplay(
    dossier_jeu: Path,
    *,
    cible: str,
    rapports: list[RapportEntrainement],
    algorithmes: list[AlgorithmeMl],
    code_retour: int = 0,
    description: str = "",
    run_id: str | None = None,
) -> ArchiveRunGameplay:
    """
    Archive complète d'un entraînement gameplay :
    CSV C++, rapports, graphiques, métriques test, captures, index JSON.
    """
    DOSSIER_RUNS_GAMEPLAY.mkdir(parents=True, exist_ok=True)
    resolution = lire_resolution_active()
    _, y_genre, y_mode = charger_matrices_resolution(dossier_jeu, resolution)
    y = y_genre if cible == "genre" else y_mode
    train, test = assurer_partition(dossier_jeu, y_genre)
    resume = resume_partition(dossier_jeu, nb_total=len(y))
    nb_train = resume.nb_train if resume else len(train)
    nb_test = resume.nb_test if resume else len(test)

    if run_id is None:
        algo_tag = algorithmes[0].prefixe_resultats if len(algorithmes) == 1 else "tous"
        run_id = nouveau_id_run(cible=cible, suffixe=algo_tag)

    dossier_local = dossier_run(run_id)
    dossier_local.mkdir(parents=True, exist_ok=True)

    fichiers_cpp = _copier_resultats_cpp(
        dossier_local / "resultats_cpp",
        cible,
        prefixes=[a.prefixe_resultats for a in algorithmes],
    )
    rapports_serialises = _archiver_rapports_algo(rapports, dossier_local)

    metriques_train: dict[str, float] = {}
    meilleurs_essais: dict[str, dict | None] = {}
    for rapport in rapports:
        prefixe = rapport.algorithme.prefixe_resultats
        for cle, valeur in rapport.metriques.items():
            metriques_train[f"{prefixe}.{cle}"] = valeur
        essai = rapport.meilleur_essai
        meilleurs_essais[prefixe] = asdict(essai) if essai else None

    metriques_test: dict[str, dict] = {}
    precisions_test: list[float] = []
    if not mode_pilot_actif():
        for algorithme in algorithmes:
            if algorithme.type_inférence not in ("lineaire", "msv", "pmc", "rbf", "knn"):
                continue
            try:
                evaluation = evaluer_modele_sur_test(dossier_jeu, algorithme, cible=cible)
            except (FileNotFoundError, ValueError):
                continue
            metriques_test[algorithme.prefixe_resultats] = {
                k: v for k, v in evaluation.items() if k not in ("predictions", "attendus")
            }
            precisions_test.append(evaluation["precision_globale"])

    _ecrire_metriques_json(
        dossier_local / "donnees",
        metriques_train=metriques_train,
        metriques_test=metriques_test,
        meilleurs_essais=meilleurs_essais,
    )

    graphiques = generer_graphiques_run(
        dossier_local,
        dossier_jeu,
        cible=cible,
        algorithmes=algorithmes,
    )

    captures = _generer_captures_images_brutes(dossier_jeu, dossier_local / "captures" / "brutes")
    captures.extend(
        _generer_captures_vecteurs(
            dossier_jeu,
            dossier_local / "captures" / "vecteurs",
            resolution=resolution,
            cible=cible,
        )
    )

    noms_algo = ", ".join(a.libelle_client for a in algorithmes)
    precision_train = None
    if len(rapports) == 1:
        precision_train = _score_train(rapports[0].metriques)
    elif metriques_train:
        scores = [
            v for k, v in metriques_train.items() if k.endswith(".precision") or k.endswith(".taux_erreur")
        ]
        if scores:
            precision_train = float(np.mean(scores))

    precision_test = float(np.mean(precisions_test)) if precisions_test else None

    config = {
        "run_id": run_id,
        "date_iso": datetime.now().isoformat(timespec="seconds"),
        "cible": cible,
        "dossier_jeu": str(dossier_jeu.resolve()),
        "resolution": resolution,
        "nb_echantillons": len(y),
        "nb_train": nb_train,
        "nb_test": nb_test,
        "mode_pilot": mode_pilot_actif(),
        "phase_entrainement": "pilote_baseline" if mode_pilot_actif() else "optimisation_80pct",
        "optimisation_hyperparametres": not mode_pilot_actif(),
        "fraction_pilot": FRACTION_PILOT_DEFAUT if mode_pilot_actif() else None,
        "algorithmes": [a.prefixe_resultats for a in algorithmes],
        "libelles_algorithmes": noms_algo,
        "code_retour_cpp": code_retour,
        "description": description,
        "fichiers_cpp": fichiers_cpp,
        "nb_graphiques": len(graphiques),
        "nb_captures": len(captures),
    }
    (dossier_local / "config.json").write_text(
        json.dumps(config, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    resume_run = {
        **config,
        "metriques_train": metriques_train,
        "metriques_test": metriques_test,
        "rapports": rapports_serialises,
        "graphiques": [_relatif(p) for p in graphiques],
        "captures": [_relatif(p) for p in captures],
    }
    (dossier_local / "donnees" / "resume_run.json").write_text(
        json.dumps(resume_run, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    entree_index = {
        "run_id": run_id,
        "date_iso": config["date_iso"],
        "cible": cible,
        "algorithmes": noms_algo,
        "resolution": resolution,
        "nb_train": nb_train,
        "nb_test": nb_test,
        "precision_train": precision_train,
        "precision_test": precision_test,
        "code_retour": code_retour,
        "description": description,
        "dossier_run": _relatif(dossier_local),
    }
    _mettre_a_jour_index(entree_index)
    _ajouter_historique(entree_index)

    return ArchiveRunGameplay(
        run_id=run_id,
        dossier=dossier_local,
        config=config,
        graphiques=graphiques,
        captures=captures,
    )


def lister_runs_gameplay(*, cible: str | None = None, limite: int = 50) -> list[dict]:
    if not FICHIER_INDEX_RUNS_GAMEPLAY.is_file():
        return []
    index = json.loads(FICHIER_INDEX_RUNS_GAMEPLAY.read_text(encoding="utf-8"))
    runs = index.get("runs", [])
    if cible is not None:
        runs = [r for r in runs if r.get("cible") == cible]
    return runs[:limite]

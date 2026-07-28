"""Archivage et analyse des courbes d'entraînement."""

from __future__ import annotations

import csv
import shutil
from dataclasses import asdict, dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from api.config import DOSSIER_GRAPHIQUES, DOSSIER_RESULTATS, DOSSIER_RAPPORTS, racine_projet
from api.cpp.resultats import lire_metrics_csv
from api.registre_algorithmes import AlgorithmeMl, lister_algorithmes
from api.services.modeles_cible import dossier_resultats_pour_cible


@dataclass
class MeilleurEssai:
    etape: int
    perte: float
    nb_etapes: int
    valeur_aux: float | None = None
    nom_aux: str | None = None


@dataclass
class RapportEntrainement:
    algorithme: AlgorithmeMl
    dossier_rapport: Path
    nom_test: str = "entrainement"
    meilleur_essai: MeilleurEssai | None = None
    graphique_convergence: Path | None = None
    graphique_modele: Path | None = None
    metriques: dict[str, float] = field(default_factory=dict)


def lire_courbe_csv(
    chemin: Path,
) -> tuple[list[int], list[float], list[float], str | None]:
    if not chemin.is_file():
        return [], [], [], None
    etapes: list[int] = []
    pertes: list[float] = []
    aux: list[float] = []
    nom_aux: str | None = None
    with chemin.open(newline="", encoding="utf-8") as fichier:
        lecteur = csv.DictReader(fichier)
        champs = lecteur.fieldnames or []
        for nom in champs:
            if nom not in ("etape", "perte"):
                nom_aux = nom
                break
        for ligne in lecteur:
            etapes.append(int(float(ligne["etape"])))
            pertes.append(float(ligne["perte"]))
            if nom_aux and ligne.get(nom_aux) is not None:
                aux.append(float(ligne[nom_aux]))
    return etapes, pertes, aux, nom_aux


def analyser_meilleur_essai(chemin: Path) -> MeilleurEssai | None:
    etapes, pertes, aux, nom_aux = lire_courbe_csv(chemin)
    if not pertes:
        return None
    indice = int(min(range(len(pertes)), key=lambda i: pertes[i]))
    return MeilleurEssai(
        etape=etapes[indice],
        perte=pertes[indice],
        nb_etapes=len(pertes),
        valeur_aux=aux[indice] if aux else None,
        nom_aux=nom_aux,
    )


def ecrire_meilleur_essai_csv(chemin: Path, essai: MeilleurEssai) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(["cle", "valeur"])
        ecrivain.writerow(["etape", essai.etape])
        ecrivain.writerow(["perte", essai.perte])
        ecrivain.writerow(["nb_etapes", essai.nb_etapes])


def formater_meilleur_essai(essai: MeilleurEssai, libelle_algo: str) -> str:
    lignes = [
        f"Meilleur essai — {libelle_algo}",
        f"  étape : {essai.etape} / {essai.nb_etapes}",
        f"  perte : {essai.perte:.6g}",
    ]
    if essai.nom_aux and essai.valeur_aux is not None:
        lignes.append(f"  {essai.nom_aux} : {essai.valeur_aux:.6g}")
    return "\n".join(lignes)


def _sanitiser_series(valeurs: list[float]) -> np.ndarray:
    arr = np.asarray(valeurs, dtype=float)
    arr[~np.isfinite(arr)] = np.nan
    return arr


def _moyenne_glissante(arr: np.ndarray, fenetre: int) -> np.ndarray:
    if arr.size == 0:
        return arr
    fenetre = max(1, min(fenetre, max(1, arr.size // 8)))
    noyau = np.ones(fenetre, dtype=float) / float(fenetre)
    lisse = np.convolve(np.nan_to_num(arr, nan=0.0), noyau, mode="same")
    return lisse


def _sous_echantillonner(
    etapes: list[int],
    series: list[np.ndarray],
    *,
    max_points: int = 800,
) -> tuple[np.ndarray, list[np.ndarray]]:
    n = len(etapes)
    if n <= max_points:
        return np.asarray(etapes, dtype=float), series
    indices = np.linspace(0, n - 1, max_points, dtype=int)
    xs = np.asarray([etapes[i] for i in indices], dtype=float)
    ys = [s[indices] for s in series]
    return xs, ys


def _detecter_fin_zone_affichable(
    pertes: np.ndarray,
    aux: np.ndarray | None,
    *,
    seuil_deplacement: float = 1e4,
) -> int:
    """Tronque l'affichage avant explosion numérique (PMC gameplay notamment)."""
    n = len(pertes)
    if n == 0:
        return 0
    if aux is not None and len(aux) == n:
        for indice, valeur in enumerate(aux):
            if not np.isfinite(valeur) or valeur > seuil_deplacement:
                return max(indice, 2)
    pertes_finies = pertes[np.isfinite(pertes)]
    if pertes_finies.size >= 10:
        debut = pertes_finies[:10]
        fin = pertes_finies[-10:]
        if float(np.nanstd(debut)) < 1e-4 and float(np.nanstd(fin)) < 1e-4:
            if float(np.nanmean(debut)) > 50.0:
                return min(25, n)
    return n


from api.services.graphiques_pilot import DPI_GRAPHIQUE, sauvegarder_figure


def _style_global() -> None:
    plt.rcParams.update(
        {
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.labelsize": 11,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "legend.fontsize": 10,
            "figure.dpi": DPI_GRAPHIQUE,
            "savefig.dpi": DPI_GRAPHIQUE,
        }
    )


def _series_affichage_courbe(
    etapes: list[int],
    pertes: list[float],
    aux: list[float] | None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray | None, int, int]:
    pertes_arr = _sanitiser_series(pertes)
    pertes_cum = np.minimum.accumulate(pertes_arr)
    aux_arr = _sanitiser_series(aux) if aux else None
    nb_total = len(etapes)
    fin = _detecter_fin_zone_affichable(pertes_cum, aux_arr)

    if fin <= 25:
        xs = np.asarray(etapes[:fin], dtype=float)
        y_cum = pertes_cum[:fin]
        y_brut = pertes_arr[:fin]
        y_aux = aux_arr[:fin] if aux_arr is not None else None
    else:
        xs, series = _sous_echantillonner(
            etapes[:fin],
            [pertes_cum[:fin], pertes_arr[:fin]]
            + ([aux_arr[:fin]] if aux_arr is not None else []),
        )
        y_cum, y_brut = series[0], series[1]
        y_aux = series[2] if len(series) > 2 else None
    return xs, y_cum, y_brut, y_aux, fin, nb_total


def _tracer_convergence(chemin_courbe: Path, destination: Path, libelle: str) -> Path | None:
    etapes, pertes, aux, _nom_aux = lire_courbe_csv(chemin_courbe)
    if not etapes:
        return None
    _style_global()
    destination.parent.mkdir(parents=True, exist_ok=True)

    xs, pertes_cum, pertes_brut, _, fin, nb_total = _series_affichage_courbe(etapes, pertes, aux)
    peu_de_points = len(xs) <= 25

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    if peu_de_points:
        ax.plot(xs, pertes_brut, "o--", color="#94a3b8", linewidth=1.8, markersize=7, label="perte brute")
        ax.plot(
            xs,
            pertes_cum,
            "o-",
            color="#2563eb",
            linewidth=2.6,
            markersize=8,
            label="perte (min. cumulée)",
        )
        for x, y in zip(xs, pertes_cum):
            ax.annotate(
                f"{y:.0f}",
                (x, y),
                textcoords="offset points",
                xytext=(0, 10),
                ha="center",
                fontsize=9,
                clip_on=False,
            )
    else:
        ax.plot(xs, pertes_cum, color="#2563eb", linewidth=2.2, label="perte (min. cumulée)")

    ax.set_xlabel("étape")
    ax.set_ylabel("perte")
    ax.set_title(f"Convergence — {libelle}", fontweight="bold", pad=10)
    ymax = float(np.nanpercentile(np.concatenate([pertes_cum, pertes_brut]), 99))
    if np.isfinite(ymax) and ymax > 0:
        ax.set_ylim(0.0, ymax * (1.32 if peu_de_points else 1.15))
    ax.grid(True, alpha=0.35, linewidth=0.8)
    ax.legend(loc="upper right")
    sauvegarder_figure(fig, destination)
    return destination


def tracer_courbe_perte_et_deplacement(
    chemin_courbe: Path,
    destination: Path,
    libelle: str,
) -> Path | None:
    """Courbe double : perte (haut) et déplacement des poids (bas)."""
    etapes, pertes, aux, nom_aux = lire_courbe_csv(chemin_courbe)
    if not etapes:
        return None
    _style_global()
    destination.parent.mkdir(parents=True, exist_ok=True)

    xs, pertes_cum, pertes_brut, aux_plot, fin, nb_total = _series_affichage_courbe(etapes, pertes, aux)
    peu_de_points = len(xs) <= 25

    if aux_plot is not None:
        fig, (ax_perte, ax_dep) = plt.subplots(2, 1, figsize=(8.5, 8.2), sharex=True)
        style_dep = "o-" if peu_de_points else "-"
        ax_dep.plot(
            xs,
            aux_plot,
            style_dep,
            color="#ea580c",
            linewidth=2.4,
            markersize=7,
            label=nom_aux or "déplacement des poids",
        )
        ax_dep.set_ylabel(nom_aux or "déplacement des poids")
        ax_dep.set_xlabel("étape")
        ax_dep.grid(True, alpha=0.35, linewidth=0.8)
        ax_dep.legend(loc="upper left")
        valeurs_pos = aux_plot[np.isfinite(aux_plot) & (aux_plot > 0)]
        if valeurs_pos.size and float(np.nanmax(valeurs_pos)) > 10.0:
            ax_dep.set_yscale("log")
        if peu_de_points:
            for x, y in zip(xs, aux_plot):
                if np.isfinite(y) and y > 0:
                    ax_dep.annotate(
                        f"{y:.2g}",
                        (x, y),
                        textcoords="offset points",
                        xytext=(0, 8),
                        ha="center",
                        fontsize=8,
                        clip_on=False,
                    )
    else:
        fig, ax_perte = plt.subplots(figsize=(8.5, 4.8))

    if peu_de_points:
        ax_perte.plot(xs, pertes_brut, "o--", color="#94a3b8", linewidth=1.8, markersize=7, label="perte brute")
        ax_perte.plot(
            xs,
            pertes_cum,
            "o-",
            color="#2563eb",
            linewidth=2.6,
            markersize=8,
            label="perte (min. cumulée)",
        )
    else:
        ax_perte.plot(xs, pertes_cum, color="#2563eb", linewidth=2.2, label="perte (min. cumulée)")

    ax_perte.set_ylabel("perte")
    ax_perte.set_title(f"Évolution entraînement — {libelle}", fontweight="bold", pad=10)
    ymax = float(np.nanpercentile(np.concatenate([pertes_cum, pertes_brut]), 99))
    if np.isfinite(ymax) and ymax > 0:
        ax_perte.set_ylim(0.0, ymax * (1.32 if peu_de_points else 1.15))
    ax_perte.grid(True, alpha=0.35, linewidth=0.8)
    ax_perte.legend(loc="upper right")
    if aux_plot is None:
        ax_perte.set_xlabel("étape")

    sauvegarder_figure(fig, destination, deux_panneaux=aux_plot is not None)
    return destination


def archiver_rapport_entrainement(
    algorithme: AlgorithmeMl,
    dossier_jeu: Path,
    *,
    cible: str = "genre",
    copier_graphique_modele: bool = True,
) -> RapportEntrainement:
    dossier_resultats = dossier_resultats_pour_cible(cible)
    prefixe = algorithme.prefixe_resultats
    nom_test = dossier_jeu.name
    dossier_rapport = DOSSIER_RAPPORTS / prefixe / f"{nom_test}_{cible}"
    dossier_rapport.mkdir(parents=True, exist_ok=True)

    for suffixe, nom_dest in (
        ("_courbe.csv", "courbe.csv"),
        ("_parametres.csv", "parametres.csv"),
        ("_metrics.csv", "metrics.csv"),
    ):
        nom_fichier = f"{prefixe}{suffixe}"
        source = dossier_resultats / nom_fichier
        if not source.is_file():
            source = DOSSIER_RESULTATS / nom_fichier
        if source.is_file():
            shutil.copy2(source, dossier_rapport / nom_dest)

    courbe = dossier_rapport / "courbe.csv"
    essai = analyser_meilleur_essai(courbe) if courbe.is_file() else None
    if essai is not None:
        ecrire_meilleur_essai_csv(dossier_rapport / "meilleur_essai.csv", essai)

    png_conv = dossier_rapport / "convergence.png"
    if courbe.is_file():
        _tracer_convergence(courbe, png_conv, algorithme.libelle_client)

    png_modele = None
    if copier_graphique_modele:
        source_png = DOSSIER_GRAPHIQUES / f"{prefixe}.png"
        if source_png.is_file():
            png_modele = dossier_rapport / "vue_modele.png"
            shutil.copy2(source_png, png_modele)

    metriques = lire_metrics_csv(dossier_rapport / "metrics.csv")
    return RapportEntrainement(
        algorithme=algorithme,
        dossier_rapport=dossier_rapport,
        nom_test=nom_test,
        meilleur_essai=essai,
        graphique_convergence=png_conv if png_conv.is_file() else None,
        graphique_modele=png_modele,
        metriques=metriques,
    )


def archiver_rapports_apres_entrainement(
    dossier_jeu: Path,
    *,
    cible: str = "genre",
    algorithmes: list[AlgorithmeMl] | None = None,
) -> list[RapportEntrainement]:
    liste = algorithmes or lister_algorithmes()
    return [archiver_rapport_entrainement(algo, dossier_jeu, cible=cible) for algo in liste]


def serialiser_rapport(rapport: RapportEntrainement) -> dict:
    racine = racine_projet()

    def relatif(chemin: Path | None) -> str | None:
        if chemin is None:
            return None
        try:
            return str(chemin.resolve().relative_to(racine))
        except ValueError:
            return str(chemin)

    return {
        "prefixe": rapport.algorithme.prefixe_resultats,
        "libelle_client": rapport.algorithme.libelle_client,
        "nom_test": rapport.nom_test,
        "graphique_convergence": relatif(rapport.graphique_convergence),
        "graphique_modele": relatif(rapport.graphique_modele),
        "dossier_rapport": relatif(rapport.dossier_rapport),
        "metriques": rapport.metriques,
        "meilleur_essai": asdict(rapport.meilleur_essai) if rapport.meilleur_essai else None,
    }


def deserialiser_rapport(donnees: dict) -> RapportEntrainement | None:
    prefixe = donnees.get("prefixe")
    if not prefixe:
        return None
    algorithme = next((a for a in lister_algorithmes() if a.prefixe_resultats == prefixe), None)
    if algorithme is None:
        return None
    racine = racine_projet()

    def absolu(relatif: str | None) -> Path | None:
        if not relatif:
            return None
        chemin = Path(relatif)
        if chemin.is_file():
            return chemin
        candidat = racine / relatif
        return candidat if candidat.exists() else None

    essai_data = donnees.get("meilleur_essai")
    essai = MeilleurEssai(**essai_data) if isinstance(essai_data, dict) else None
    dossier = absolu(donnees.get("dossier_rapport")) or DOSSIER_RAPPORTS / prefixe
    return RapportEntrainement(
        algorithme=algorithme,
        dossier_rapport=dossier,
        nom_test=str(donnees.get("nom_test", "entrainement")),
        meilleur_essai=essai,
        graphique_convergence=absolu(donnees.get("graphique_convergence")),
        graphique_modele=absolu(donnees.get("graphique_modele")),
        metriques=donnees.get("metriques", {}),
    )


def reconstruire_rapports_depuis_disque(
    dossier_jeu: Path,
    algorithme: AlgorithmeMl | None = None,
) -> list[RapportEntrainement]:
    algorithmes = [algorithme] if algorithme else lister_algorithmes()
    rapports: list[RapportEntrainement] = []
    for algo in algorithmes:
        for dossier in (DOSSIER_RAPPORTS / algo.prefixe_resultats).glob("*"):
            if dossier.is_dir():
                courbe = dossier / "courbe.csv"
                rapports.append(
                    RapportEntrainement(
                        algorithme=algo,
                        dossier_rapport=dossier,
                        nom_test=dossier.name,
                        meilleur_essai=analyser_meilleur_essai(courbe) if courbe.is_file() else None,
                        graphique_convergence=dossier / "convergence.png"
                        if (dossier / "convergence.png").is_file()
                        else None,
                        graphique_modele=dossier / "vue_modele.png"
                        if (dossier / "vue_modele.png").is_file()
                        else None,
                    )
                )
    return rapports


def generer_graphiques(dossier_resultats: Path | None = None) -> list[Path]:
    dossier = dossier_resultats or DOSSIER_RESULTATS
    DOSSIER_GRAPHIQUES.mkdir(parents=True, exist_ok=True)
    produits: list[Path] = []
    for algorithme in lister_algorithmes():
        prefixe = algorithme.prefixe_resultats
        courbe = dossier / f"{prefixe}_courbe.csv"
        if not courbe.is_file():
            courbe = DOSSIER_RESULTATS / f"{prefixe}_courbe.csv"
        destination = DOSSIER_GRAPHIQUES / f"{prefixe}.png"
        png = _tracer_convergence(courbe, destination, algorithme.libelle_client)
        if png is None:
            destination.parent.mkdir(parents=True, exist_ok=True)
            fig, ax = plt.subplots(figsize=(4, 3))
            ax.text(0.5, 0.5, f"{algorithme.libelle_client}\n(en attente d'entraînement C++)", ha="center", va="center")
            ax.axis("off")
            fig.savefig(destination, dpi=100)
            plt.close(fig)
            png = destination
        produits.append(png)
    return produits


def chemin_graphique_modele(algorithme: AlgorithmeMl) -> Path | None:
    chemin = DOSSIER_GRAPHIQUES / f"{algorithme.prefixe_resultats}.png"
    return chemin if chemin.is_file() else None

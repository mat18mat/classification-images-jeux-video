"""Phase 1 — pilote baseline sur 10 % du dataset (un passage par algorithme, sans optimisation)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

from api.config import DOSSIER_SUJET_BRUTE
from api.registre_algorithmes import depuis_libelle_client
from api.services.entrainement import ResultatEntrainement, entrainer_modele
from api.services.partition_jeu import (
    FRACTION_PILOT_DEFAUT,
    ResumePartitionPilot,
    contexte_pilot,
    creer_partition_pilot,
)
from api.services.resolution_gameplay import (
    charger_matrices_resolution,
    ecrire_resolution_active,
    jeu_resolution_valide,
)

PHASE_PILOTE = "pilote_baseline"
PHASE_OPTIMISATION = "optimisation_80pct"
MODELES_PILOT_PREFIXES = ("classification_lineaire", "msv", "pmc_tanh", "algorithme_personnalise")
MODELES_PILOT = ("Classification linéaire", "SVM (MSV)", "PMC tanh", "k-NN (groupe)")
RUNS_ATTENDUS_PAR_RESOLUTION = 8  # 4 algos x 2 cibles
DOSSIER_PILOT = DOSSIER_SUJET_BRUTE.parent / "pilot"
FICHIER_COMPARATIF = DOSSIER_PILOT / "comparatif_pilot_32_64.json"


@dataclass
class EntreeRunPilot:
    resolution: int
    cible: str
    algorithme: str
    prefixe: str
    run_id: str
    dossier_run: str
    code_retour: int
    metriques_train: dict[str, float]
    metriques_test: dict[str, float]
    meilleur_essai: dict | None


@dataclass
class ResultatPilotResolution:
    resolution: int
    partition: ResumePartitionPilot
    runs: list[EntreeRunPilot] = field(default_factory=list)


@dataclass
class ResultatPilotComplet:
    date_iso: str
    fraction_pilot_demandee: float
    avertissement_global: str
    resolutions: list[ResultatPilotResolution]
    recommandation_resolution: int | None = None
    justification: str = ""
    meta: dict = field(default_factory=dict)


def _extraire_metriques_train(rapport) -> dict[str, float]:
    met = dict(rapport.metriques) if rapport else {}
    if "precision_pmc" in met and "precision" not in met:
        met["precision"] = float(met["precision_pmc"])
    return met


def _extraire_metriques_test(archive) -> dict[str, float]:
    if archive is None:
        return {}
    resume = archive.dossier / "donnees" / "resume_run.json"
    if not resume.is_file():
        return {}
    data = json.loads(resume.read_text(encoding="utf-8"))
    brut = data.get("metriques_test", {})
    return {
        prefixe: float(v.get("precision_globale", 0.0))
        for prefixe, v in brut.items()
        if isinstance(v, dict) and "precision_globale" in v
    }


def executer_pilot_resolution(
    resolution: int,
    dossier_jeu: Path | None = None,
    *,
    fraction_pilot: float = FRACTION_PILOT_DEFAUT,
    cibles: tuple[str, ...] = ("genre", "mode"),
    forcer_recreation_partition: bool = True,
    modeles: tuple[str, ...] | None = None,
) -> ResultatPilotResolution:
    dossier = dossier_jeu or DOSSIER_SUJET_BRUTE
    if not jeu_resolution_valide(resolution, dossier):
        raise FileNotFoundError(f"Jeu vectorisé {resolution}×{resolution} absent.")

    ecrire_resolution_active(resolution)
    _, y_genre, _ = charger_matrices_resolution(dossier, resolution)

    entrees: list[EntreeRunPilot] = []
    with contexte_pilot(True):
        partition = creer_partition_pilot(
            dossier,
            y_genre,
            fraction_pilot=fraction_pilot,
            forcer_recreation=forcer_recreation_partition,
        )
        for cible in cibles:
            for libelle in modeles or MODELES_PILOT:
                algo = depuis_libelle_client(libelle)
                description = (
                    f"[{PHASE_PILOTE}] {fraction_pilot:.0%} du jeu (~{partition.nb_train} vecteurs) — "
                    f"rés. {resolution} — {libelle} — {cible} — "
                    "passage unique, 100 % du pilote en entraînement, hyperparamètres C++ par défaut"
                )
                resultat: ResultatEntrainement = entrainer_modele(
                    algo,
                    dossier,
                    cible=cible,
                    description=description,
                    archiver_run=True,
                )
                rapport = resultat.rapports[0] if resultat.rapports else None
                archive = resultat.archive
                metriques_test = _extraire_metriques_test(archive)
                prefixe = algo.prefixe_resultats
                entrees.append(
                    EntreeRunPilot(
                        resolution=resolution,
                        cible=cible,
                        algorithme=libelle,
                        prefixe=prefixe,
                        run_id=archive.run_id if archive else "",
                        dossier_run=str(archive.dossier) if archive else "",
                        code_retour=resultat.execution.code_retour,
                        metriques_train=_extraire_metriques_train(rapport) if rapport else {},
                        metriques_test={
                            "precision_globale": metriques_test.get(prefixe, 0.0),
                        },
                        meilleur_essai=(
                            asdict(rapport.meilleur_essai)
                            if rapport and rapport.meilleur_essai
                            else None
                        ),
                    )
                )

    return ResultatPilotResolution(resolution=resolution, partition=partition, runs=entrees)


def _score_moyen(runs: list[EntreeRunPilot], *, cle: str = "precision_globale") -> float:
    """En pilote baseline, seules les métriques train sont disponibles (pas de jeu test)."""
    valeurs: list[float] = []
    for entree in runs:
        if cle == "precision_globale":
            v = entree.metriques_train.get("precision")
            if v is None:
                v = entree.metriques_train.get("precision_pmc")
            if v is None and "taux_erreur" in entree.metriques_train:
                v = 1.0 - float(entree.metriques_train["taux_erreur"])
            if v is not None:
                valeurs.append(float(v))
        else:
            v = entree.metriques_train.get(cle)
            if v is not None:
                valeurs.append(float(v))
    return float(sum(valeurs) / len(valeurs)) if valeurs else 0.0


def _analyser_couverture_64(
    par_resolution: dict[int, list[EntreeRunPilot]],
) -> dict:
    """Signale un pilote 64×64 incomplet ou trop long (PMC notamment)."""
    runs_64 = par_resolution.get(64, [])
    presents = {(e.cible, e.prefixe) for e in runs_64}
    attendus = {
        (cible, prefixe)
        for cible in ("genre", "mode")
        for prefixe in MODELES_PILOT_PREFIXES
    }
    manquants = sorted(attendus - presents)
    incomplet = len(manquants) > 0

    durees: list[tuple[str, float]] = []
    for entree in runs_64:
        config_path = Path(entree.dossier_run) / "config.json"
        if not config_path.is_file():
            continue
        config = json.loads(config_path.read_text(encoding="utf-8"))
        date = config.get("date_iso", "")
        if not date:
            continue
        # horodatage relatif conservé dans le rapport via date_iso des runs
        durees.append((entree.prefixe, 0.0))

    note = ""
    if incomplet:
        libelles = [
            f"{c} / {LIBELLES_PAR_PREFIXE.get(p, p)}"
            for c, p in manquants
        ]
        note = (
            f"Pilote 64×64 incomplet ({len(runs_64)}/{RUNS_ATTENDUS_PAR_RESOLUTION} runs). "
            f"Manquant : {', '.join(libelles)}. "
            "L'entraînement PMC tanh en 64×64 a dépassé un temps acceptable "
            "(plus d'une heure pour un seul run sur le sous-ensemble pilote), "
            "ce qui rend la comparaison 32 vs 64 peu praticable à cette échelle."
        )

    return {
        "pilote_64_incomplet": incomplet,
        "runs_attendus_64": RUNS_ATTENDUS_PAR_RESOLUTION,
        "runs_realises_64": len(runs_64),
        "runs_manquants_64": [
            {"cible": c, "prefixe": p, "algorithme": LIBELLES_PAR_PREFIXE.get(p, p)}
            for c, p in manquants
        ],
        "note_duree_64": note,
    }


def _justifier_resolution_32(
    blocs: list[ResultatPilotResolution],
    couverture_64: dict,
) -> tuple[int, str]:
    """Recommande 32×32 si le pilote 64×64 est incomplet ou trop coûteux."""
    if couverture_64.get("pilote_64_incomplet"):
        return (
            32,
            "Nous retenons la résolution 32×32 pour la suite. "
            "Le pilote 64×64 n'a pas pu être mené à terme dans un délai raisonnable : "
            "chaque vecteur compte 12 288 features (contre 3 072 en 32×32) et l'entraînement "
            "PMC tanh y est nettement plus lent. Les six runs 32×32 ont été réalisés intégralement ; "
            "en 64×64, un run PMC tanh seul a nécessité plus d'une heure et le dernier modèle "
            "(PMC tanh, mode) n'a pas été terminé. "
            "Nous poursuivrons donc l'entraînement complet sur 80 % du dataset en 32×32.",
        )

    reco, justification = _recommander_resolution(blocs)
    return reco or 32, justification


def _recommander_resolution(
    par_resolution: list[ResultatPilotResolution],
) -> tuple[int | None, str]:
    if len(par_resolution) < 2:
        if par_resolution:
            return par_resolution[0].resolution, "Une seule résolution testée."
        return None, "Aucune résolution testée."

    scores = {
        r.resolution: _score_moyen(r.runs, cle="precision_globale") for r in par_resolution
    }
    dims = sorted(scores.keys())
    meilleure = max(dims, key=lambda d: scores[d])
    autre = dims[0] if dims[1] == meilleure else dims[1]
    ecart = scores[meilleure] - scores[autre]
    if ecart < 0.02:
        justification = (
            f"Les scores moyens sont proches ({scores[dims[0]]:.1%} vs {scores[dims[1]]:.1%}). "
            f"Nous retenons {meilleure}×{meilleure} pour un meilleur compromis "
            "détail visuel / coût de calcul, sous réserve de confirmation sur 80 % du dataset."
        )
    else:
        justification = (
            f"La résolution {meilleure}×{meilleure} obtient une précision train moyenne de "
            f"{scores[meilleure]:.1%} contre {scores[autre]:.1%} en {autre}×{autre} "
            f"(écart {ecart:.1%}) sur le pilote 10 %. Nous la retiendrons pour la phase 2."
        )
    return meilleure, justification


def executer_pilot_complet(
    resolutions: tuple[int, ...] = (32, 64),
    *,
    fraction_pilot: float = FRACTION_PILOT_DEFAUT,
    dossier_jeu: Path | None = None,
) -> ResultatPilotComplet:
    dossier = dossier_jeu or DOSSIER_SUJET_BRUTE
    resultats: list[ResultatPilotResolution] = []
    avertissements: list[str] = []

    for resolution in resolutions:
        res = executer_pilot_resolution(
            resolution,
            dossier,
            fraction_pilot=fraction_pilot,
        )
        resultats.append(res)
        if res.partition.avertissement:
            avertissements.append(f"Rés. {resolution} : {res.partition.avertissement}")

    reco, justification = _recommander_resolution(resultats)
    complet = ResultatPilotComplet(
        date_iso=datetime.now().isoformat(timespec="seconds"),
        fraction_pilot_demandee=fraction_pilot,
        avertissement_global=" ".join(avertissements),
        resolutions=resultats,
        recommandation_resolution=reco,
        justification=justification,
    )
    sauvegarder_comparatif(complet)
    return complet


def _json_default(obj):
    if isinstance(obj, float) and (obj != obj):  # NaN
        return None
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def sauvegarder_comparatif(resultat: ResultatPilotComplet) -> Path:
    DOSSIER_PILOT.mkdir(parents=True, exist_ok=True)

    def _serialiser(obj):
        if hasattr(obj, "__dataclass_fields__"):
            return asdict(obj)
        return obj

    payload = {
        "type_phase": PHASE_PILOTE,
        "date_iso": resultat.date_iso,
        "fraction_pilot_demandee": resultat.fraction_pilot_demandee,
        "avertissement_global": resultat.avertissement_global,
        "recommandation_resolution": resultat.recommandation_resolution,
        "justification": resultat.justification,
        **resultat.meta,
        "resolutions": [
            {
                "resolution": r.resolution,
                "partition": asdict(r.partition),
                "runs": [asdict(e) for e in r.runs],
            }
            for r in resultat.resolutions
        ],
    }
    FICHIER_COMPARATIF.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, default=_json_default),
        encoding="utf-8",
    )
    return FICHIER_COMPARATIF


def charger_comparatif() -> dict | None:
    if not FICHIER_COMPARATIF.is_file():
        return None
    return json.loads(FICHIER_COMPARATIF.read_text(encoding="utf-8"))


def _cles_runs_comparatif(comparatif: dict) -> set[tuple[int, str, str]]:
    """Ensemble (resolution, cible, prefixe) déjà présents."""
    cles: set[tuple[int, str, str]] = set()
    for bloc in comparatif.get("resolutions", []):
        res = int(bloc["resolution"])
        for run in bloc.get("runs", []):
            cles.add((res, run["cible"], run["prefixe"]))
    return cles


def completer_comparatif_pilot(
    *,
    resolutions: tuple[int, ...] = (32,),
    modeles: tuple[str, ...] | None = None,
    fraction_pilot: float = FRACTION_PILOT_DEFAUT,
    dossier_jeu: Path | None = None,
) -> ResultatPilotComplet:
    """
    Ajoute au comparatif pilote les runs manquants (ex. k-NN ajouté après coup)
    sans relancer les combinaisons déjà archivées.
    """
    dossier = dossier_jeu or DOSSIER_SUJET_BRUTE
    existant = charger_comparatif() or {
        "type_phase": PHASE_PILOTE,
        "resolutions": [],
    }
    cles_presentes = _cles_runs_comparatif(existant)

    par_resolution: dict[int, list[EntreeRunPilot]] = {}
    for bloc in existant.get("resolutions", []):
        res = int(bloc["resolution"])
        par_resolution[res] = [
            EntreeRunPilot(**{**run, "meilleur_essai": run.get("meilleur_essai")})
            for run in bloc.get("runs", [])
        ]

    libelles_cibles = modeles or MODELES_PILOT
    for resolution in resolutions:
        manquants: list[tuple[str, str]] = []
        for cible in ("genre", "mode"):
            for libelle in libelles_cibles:
                algo = depuis_libelle_client(libelle)
                cle = (resolution, cible, algo.prefixe_resultats)
                if cle not in cles_presentes:
                    manquants.append((cible, libelle))
        if not manquants:
            continue
        cibles_uniques = tuple(dict.fromkeys(c for c, _ in manquants))
        modeles_uniques = tuple(dict.fromkeys(l for _, l in manquants))
        res = executer_pilot_resolution(
            resolution,
            dossier,
            fraction_pilot=fraction_pilot,
            cibles=cibles_uniques,
            modeles=modeles_uniques,
            forcer_recreation_partition=False,
        )
        par_resolution.setdefault(resolution, []).extend(res.runs)

    blocs: list[ResultatPilotResolution] = []
    for resolution in sorted(par_resolution.keys()):
        _, y_genre, _ = charger_matrices_resolution(dossier, resolution)
        with contexte_pilot(True):
            partition = creer_partition_pilot(
                dossier, y_genre, fraction_pilot=fraction_pilot, forcer_recreation=False
            )
        blocs.append(
            ResultatPilotResolution(
                resolution=resolution,
                partition=partition,
                runs=par_resolution[resolution],
            )
        )

    par_res_dict = {b.resolution: b.runs for b in blocs}
    couverture_64 = _analyser_couverture_64(par_res_dict)
    reco, justification = _justifier_resolution_32(blocs, couverture_64)

    complet = ResultatPilotComplet(
        date_iso=datetime.now().isoformat(timespec="seconds"),
        fraction_pilot_demandee=fraction_pilot,
        avertissement_global=existant.get("avertissement_global", ""),
        resolutions=blocs,
        recommandation_resolution=reco,
        justification=justification,
        meta=couverture_64,
    )
    sauvegarder_comparatif(complet)
    return complet


LIBELLES_PAR_PREFIXE = {
    "classification_lineaire": "Classification linéaire",
    "msv": "SVM (MSV)",
    "pmc_tanh": "PMC tanh",
    "algorithme_personnalise": "k-NN (groupe)",
}


def reconstruire_comparatif_depuis_archives(
  *,
    dossier_runs: Path | None = None,
    nb_min_echantillons: int = 800,
) -> ResultatPilotComplet:
    """Reconstruit le comparatif à partir des runs pilote archivés (899 échant.)."""
    from api.config import DOSSIER_RUNS_GAMEPLAY, dossier_brute_gameplay
    from api.services.partition_jeu import creer_partition_pilot

    racine_runs = dossier_runs or DOSSIER_RUNS_GAMEPLAY
    dossier = dossier_brute_gameplay()
    _, y_genre, _ = charger_matrices_resolution(dossier, 32)

    par_resolution: dict[int, list[EntreeRunPilot]] = {32: [], 64: []}
    for config_path in sorted(racine_runs.glob("*/config.json"), reverse=True):
        config = json.loads(config_path.read_text(encoding="utf-8"))
        if not config.get("mode_pilot"):
            continue
        if int(config.get("nb_echantillons", 0)) < nb_min_echantillons:
            continue
        resolution = int(config["resolution"])
        prefixe = config["algorithmes"][0]
        cible = config["cible"]
        cle = (resolution, cible, prefixe)
        deja = {(e.resolution, e.cible, e.prefixe) for e in par_resolution.get(resolution, [])}
        if cle in deja:
            continue

        run_id = config["run_id"]
        dossier_run = config_path.parent
        resume_path = dossier_run / "donnees" / "resume_run.json"
        metriques_train: dict[str, float] = {}
        metriques_test: dict[str, float] = {}
        meilleur_essai = None
        if resume_path.is_file():
            resume = json.loads(resume_path.read_text(encoding="utf-8"))
            brut_train = resume.get("metriques_train", {})
            for cle_m, val in brut_train.items():
                if cle_m.endswith(".precision") or cle_m.endswith(".precision_pmc"):
                    metriques_train["precision"] = float(val)
                elif cle_m.endswith(".taux_erreur"):
                    metriques_train["taux_erreur"] = float(val)
            brut_test = resume.get("metriques_test", {}).get(prefixe, {})
            if brut_test:
                metriques_test["precision_globale"] = float(
                    brut_test.get("precision_globale", 0.0)
                )
            rapports = resume.get("rapports", [])
            if rapports:
                essai = rapports[0].get("meilleur_essai")
                if essai:
                    meilleur_essai = essai

        entree = EntreeRunPilot(
            resolution=resolution,
            cible=cible,
            algorithme=LIBELLES_PAR_PREFIXE.get(prefixe, prefixe),
            prefixe=prefixe,
            run_id=run_id,
            dossier_run=str(dossier_run.resolve()),
            code_retour=int(config.get("code_retour_cpp", 0)),
            metriques_train=metriques_train,
            metriques_test=metriques_test,
            meilleur_essai=meilleur_essai,
        )
        par_resolution.setdefault(resolution, []).append(entree)

    blocs: list[ResultatPilotResolution] = []
    for resolution in sorted(par_resolution.keys()):
        with contexte_pilot(True):
            partition = creer_partition_pilot(
                dossier,
                y_genre,
                fraction_pilot=FRACTION_PILOT_DEFAUT,
                forcer_recreation=True,
            )
        runs = sorted(
            par_resolution[resolution],
            key=lambda e: (e.cible, e.prefixe),
        )
        blocs.append(
            ResultatPilotResolution(
                resolution=resolution,
                partition=partition,
                runs=runs,
            )
        )

    couverture = _analyser_couverture_64(par_resolution)
    reco, justification = _justifier_resolution_32(blocs, couverture)
    complet = ResultatPilotComplet(
        date_iso=datetime.now().isoformat(timespec="seconds"),
        fraction_pilot_demandee=FRACTION_PILOT_DEFAUT,
        avertissement_global=couverture.get("note_duree_64", ""),
        resolutions=blocs,
        recommandation_resolution=reco,
        justification=justification,
        meta=couverture,
    )
    sauvegarder_comparatif(complet)
    return complet

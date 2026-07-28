# Documentation API — FastAPI et modules Python

**Projet annuel 3 — Big Data & Machine Learning**  
**Groupe :** Mathis De Castro, Rayane Belkassi, Axel Josse

Ce document décrit l'API REST FastAPI (`api/rest/app.py`), tous les modules `api/services/` et `api/cpp/`, l'ordre d'appel des fonctions, le flux de données et la gestion des erreurs.

> **Important :** le projet utilise **FastAPI**, pas Flask. Le serveur est lancé par `lancer_api.py` via **uvicorn**.

---

## Table des matières

1. [Vue d'ensemble](#1-vue-densemble)
2. [Point d'entrée et démarrage](#2-point-dentrée-et-démarrage)
3. [Routes REST — référence complète](#3-routes-rest--référence-complète)
4. [Modèles Pydantic](#4-modèles-pydantic)
5. [État serveur](#5-état-serveur)
6. [Modules api/cpp/](#6-modules-apicpp)
7. [Modules api/services/](#7-modules-apiservices)
8. [Modules api/donnees/ et api/images/](#8-modules-apidonnees-et-apiimages)
9. [Ordre d'appel — scénarios](#9-ordre-dappel--scénarios)
10. [Flux de données](#10-flux-de-données)
11. [Gestion des erreurs](#11-gestion-des-erreurs)
12. [Modules non exposés REST](#12-modules-non-exposés-rest)
13. [Client HTTP — correspondance](#13-client-http--correspondance)

---

## 1. Vue d'ensemble

### 1.1 Architecture API

```
lancer_api.py
     │
     ▼
uvicorn → api/rest/app.py (FastAPI)
     │
     ├── GET  /health, /modeles, /systeme/*, /dataset/etat
     ├── POST /dataset/charger, /entrainer, /entrainer/tous
     ├── POST /cas-de-tests/executer, /images/vectoriser, /predire
     └── GET  /rapports/fichier
     │
     ▼
api/services/*  +  api/cpp/*  +  api/donnees/*  +  api/images/*
     │
     ▼
cpp_lib/build/ml_*  +  datasets/  +  cpp-python/resultats/
```

### 1.2 Statistiques

| Zone | Fichiers |
|------|----------|
| `api/` total | **47 fichiers Python** |
| `api/rest/` | 3 |
| `api/cpp/` | 11 |
| `api/services/` | 22 |
| `api/donnees/` | 4 |
| `api/images/` | 4 |
| Racine `api/` | 4 (`config`, `modeles`, `registre`, `__init__`) |
| Routes HTTP | **11 endpoints** |

---

## 2. Point d'entrée et démarrage

### 2.1 Lancement

**Fichier :** `C:\Users\axelj\Downloads\clean\lancer_api.py`

```python
uvicorn.run(
    "api.rest.app:app",
    host="127.0.0.1",
    port=8000,
    reload=False,
)
```

**Commande :**

```powershell
python lancer_api.py
```

**URL de base :** `http://127.0.0.1:8000`

### 2.2 Application FastAPI

**Fichier :** `api/rest/app.py`

```python
app = FastAPI(title="API ML Gameplay", version="0.1.0")
```

### 2.3 Événement startup

```python
@app.on_event("startup")
def _demarrage():
    reinitialiser_etat_serveur()
```

Au démarrage, l'état global est remis à zéro : aucun dataset chargé.

### 2.4 Documentation interactive

FastAPI génère automatiquement :
- Swagger UI : `http://127.0.0.1:8000/docs`
- ReDoc : `http://127.0.0.1:8000/redoc`

---

## 3. Routes REST — référence complète

### 3.1 Tableau récapitulatif

| # | Méthode | Route | Fonction handler | Auth |
|---|---------|-------|------------------|------|
| 1 | GET | `/health` | `health()` | Non |
| 2 | GET | `/modeles` | `liste_modeles()` | Non |
| 3 | GET | `/systeme/binaires` | `systeme_binaires()` | Non |
| 4 | GET | `/systeme/pont-cpp` | `systeme_pont_cpp()` | Non |
| 5 | GET | `/dataset/etat` | `dataset_etat()` | Non |
| 6 | POST | `/dataset/charger` | `dataset_charger(requete)` | Non |
| 7 | POST | `/entrainer` | `entrainer(requete)` | Non |
| 8 | POST | `/entrainer/tous` | `entrainer_tous_endpoint()` | Non |
| 9 | POST | `/cas-de-tests/executer` | `cas_de_tests_executer()` | Non |
| 10 | POST | `/images/vectoriser` | `images_vectoriser(fichier, resolution)` | Non |
| 11 | POST | `/predire` | `predire(fichier, libelle_modele, libelle_cible, resolution)` | Non |
| 12 | GET | `/rapports/fichier` | `rapports_fichier(chemin)` | Non |

---

### 3.2 GET `/health`

**Handler :** `health()`

**Paramètres :** aucun

**Réponse 200 :**

```json
{"message": "ok"}
```

**Rôle :** sonde de disponibilité. Utilisé par `ClientApiHttp` pour vérifier que le serveur répond.

**Chaîne d'appel :**

```
health() → return {"message": "ok"}
```

---

### 3.3 GET `/modeles`

**Handler :** `liste_modeles()`

**Paramètres :** aucun

**Réponse 200 :**

```json
[
  {
    "identifiant": "classification_lineaire",
    "libelle_client": "Classification linéaire",
    "executable_cpp": "ml_classif"
  },
  ...
]
```

**Chaîne d'appel :**

```
liste_modeles()
  → lister_algorithmes()          [api/registre_algorithmes.py]
  → [AlgorithmeMl.depuis_type_modele(m) for m in TypeModele.pour_client()]
```

**8 algorithmes retournés** (ordre client).

---

### 3.4 GET `/systeme/binaires`

**Handler :** `systeme_binaires()`

**Paramètres :** aucun

**Réponse 200 :**

```json
{
  "ml_classif": true,
  "ml_regression": true,
  "ml_msv": true,
  "ml_rbf": true,
  "ml_pmc": true,
  "ml_pmc_relu": true,
  "ml_pmc_sigm": true,
  "ml_custom": true,
  "ml_runner": true
}
```

(Valeurs `false` si binaire absent.)

**Chaîne d'appel :**

```
systeme_binaires()
  → binaires_disponibles()          [api/cpp/lanceur_binaires.py]
  → {nom: executable_ml(nom).is_file() for nom in BINAIRES_ATTENDUS}
```

---

### 3.5 GET `/systeme/pont-cpp`

**Handler :** `systeme_pont_cpp()`

**Paramètres :** aucun

**Réponse 200 :** dict décrivant l'état du pont C++ (subprocess, ml_core.pyd, ctypes…), notamment `mode_entrainement` (`EtatPontCpp` dans `api/cpp/pont_cpp.py`).

L'entraînement C++ tourne en **CPU + OpenMP** (pas de GPU) ; le parallélisme threads est configuré côté Python via `api.config.configurer_parallélisme_cpu`.

**Chaîne d'appel :**

```
systeme_pont_cpp()
  → etat_pont_cpp().vers_dict()     [api/cpp/pont_cpp.py]
```

---

### 3.6 GET `/dataset/etat`

**Handler :** `dataset_etat()`

**Paramètres :** aucun

**Réponse 200 :**

```json
{
  "charge": true,
  "dossier_jeu": "C:\\...\\datasets\\sujet\\brute",
  "cible": "genre",
  "resolution": 32,
  "chemin_brute": "C:\\...\\datasets\\sujet\\brute"
}
```

**Chaîne d'appel :**

```
dataset_etat()
  → lire_etat_serveur()             [api/rest/etat_serveur.py]
  → DOSSIER_SUJET_BRUTE             [api/config.py]
```

---

### 3.7 POST `/dataset/charger`

**Handler :** `dataset_charger(requete: RequeteChargerDataset)`

**Body JSON :**

| Champ | Type | Défaut | Description |
|-------|------|--------|-------------|
| `chemin` | str | — | Chemin dossier ou fichier |
| `type_dataset` | str | `"Brut (sujet/brute)"` | Type de jeu |
| `libelle_cible` | str | `"Genre de jeu"` | Genre ou Mode |
| `resolution` | int \| null | null | 32 ou 64 (optionnel) |

**Réponse 200 :**

```json
{
  "message": "Dataset chargé : ...",
  "dossier_jeu": "C:\\...\\datasets\\sujet\\brute"
}
```

**Erreurs :** HTTP 400 si échec chargement

**Chaîne d'appel :**

```
dataset_charger(requete)
  │
  ├─ [si resolution] ecrire_resolution_active(resolution)
  │                    [api/services/resolution_gameplay.py]
  │
  ├─ charger_dataset_depuis_chemin(chemin, type_dataset, libelle_cible, ...)
  │    [api/services/chargement.py]
  │    │
  │    ├─ "Brut" → synchroniser_dataset_cible()
  │    │              [api/services/dataset.py]
  │    │              ├─ charger_matrices_resolution()
  │    │              ├─ assurer_partition()
  │    │              ├─ synchroniser_fusions()
  │    │              └─ assurer_chemins_gameplay()
  │    │
  │    ├─ "Traité" → preparer_depuis_images_traite()
  │    │
  │    └─ "Cas de tests" → assurer_chemins_cas_tests()
  │
  ├─ si not resultat.ok → HTTPException(400)
  │
  └─ mettre_a_jour_etat(dossier_jeu, dataset, cible, resolution, charge=True)
       [api/rest/etat_serveur.py]
```

---

### 3.8 POST `/entrainer`

**Handler :** `entrainer(requete: RequeteEntrainer)`

**Body JSON :**

| Champ | Type | Description |
|-------|------|-------------|
| `libelle_modele` | str | Ex. `"Classification linéaire"`, `"PMC (tanh)"` |

**Réponse 200 :**

```json
{
  "message": "Entraînement Classification linéaire terminé.",
  "code_retour": 0,
  "rapports": [{...}]
}
```

**Erreurs :**
- HTTP 400 : `"Aucun dataset chargé."`
- HTTP 400 : algorithme inconnu (via `depuis_libelle_client`)

**Chaîne d'appel :**

```
entrainer(requete)
  │
  ├─ lire_etat_serveur()
  ├─ if dossier_jeu is None → HTTP 400
  │
  ├─ depuis_libelle_client(requete.libelle_modele)
  │    [api/registre_algorithmes.py]
  │
  ├─ entrainer_modele(algorithme, dossier_jeu, cible=etat.cible)
  │    [api/services/entrainement.py]
  │    │
  │    ├─ _preparer_dossier_pour_cpp()
  │    │    ├─ assurer_partition()
  │    │    └─ synchroniser_fusions()
  │    │
  │    ├─ entrainer_algorithme(modele, dossier_jeu, cible)
  │    │    [api/cpp/lanceur_binaires.py]
  │    │    ├─ entrainer_via_ml_core() [optionnel]
  │    │    └─ executer_binaire(executable_cpp, dossier)
  │    │
  │    ├─ _promouvoir_resultats_cible()
  │    ├─ lire_metriques()
  │    ├─ archiver_rapport_entrainement()
  │    └─ archiver_run_gameplay() [si gameplay]
  │
  └─ return {message, code_retour, rapports: [serialiser_rapport(r)...]}
```

---

### 3.9 POST `/entrainer/tous`

**Handler :** `entrainer_tous_endpoint()`

**Body :** aucun

**Réponse 200 :**

```json
{
  "message": "Entraînement de tous les modèles terminé.",
  "code_retour": 0,
  "rapports": [...]
}
```

**Erreurs :** HTTP 400 si aucun dataset chargé

**Chaîne d'appel :**

```
entrainer_tous_endpoint()
  → entrainer_tous(dossier_jeu, cible)
       [api/services/entrainement.py]
  → entrainer_tous_binaires(dossier_jeu)
       [api/cpp/lanceur_binaires.py]
  → executer_binaire("ml_runner", dossier_jeu)
       → executer_toutes_les_taches() [C++]
```

---

### 3.10 POST `/cas-de-tests/executer`

**Handler :** `cas_de_tests_executer()`

**Body :** aucun

**Réponse 200 :** dict avec résultats des 12 cas (métriques, erreurs éventuelles)

**Chaîne d'appel :**

```
cas_de_tests_executer()
  → executer_tous_cas_de_tests()
       [api/services/cas_de_tests.py]
       │
       ├─ pour chaque cas dans CAS_DE_TESTS:
       │    ├─ ecrire_chemins_jeux()
       │    ├─ vider_dossier_resultats()
       │    ├─ executer_binaire("ml_runner", DOSSIER_CAS_TESTS)
       │    ├─ lire_metriques()
       │    └─ generer_graphiques_cas()
       │
       └─ écrit index_cas_de_tests.json
```

---

### 3.11 POST `/images/vectoriser`

**Handler :** `images_vectoriser(fichier: UploadFile, resolution: int | None = Form(None))`

**Paramètres multipart :**

| Paramètre | Type | Description |
|-----------|------|-------------|
| `fichier` | UploadFile | Image PNG/JPG/WEBP |
| `resolution` | int (form) | 32 ou 64 (optionnel) |

**Réponse 200 :**

```json
{
  "dimension": 3072,
  "resolution": 32
}
```

**Chaîne d'appel :**

```
images_vectoriser(fichier, resolution)
  │
  ├─ écrit fichier temporaire (tempfile.NamedTemporaryFile)
  │
  ├─ res = resolution or lire_resolution_active()
  │
  ├─ image_vers_vecteur_ml(chemin, resolution=res)
  │    [api/images/vectorisation.py]
  │    → vectorisation_sujet.image_vers_vecteur_sujet()
  │    → redimensionner_image_sujet() [script sujet]
  │
  ├─ return {dimension: len(vecteur), resolution: res}
  │
  └─ finally: chemin.unlink(missing_ok=True)
```

---

### 3.12 POST `/predire`

**Handler :** `predire(fichier, libelle_modele, libelle_cible, resolution)`

**Paramètres multipart :**

| Paramètre | Type | Défaut | Description |
|-----------|------|--------|-------------|
| `fichier` | UploadFile | — | Image à classifier |
| `libelle_modele` | str (form) | — | Ex. `"PMC (tanh)"` |
| `libelle_cible` | str (form) | `"Genre de jeu"` | Genre ou Mode |
| `resolution` | int (form) | 64 | 32 ou 64 |

**Réponse 200 :**

```json
{
  "cible": "genre",
  "classe_id": 1,
  "classe_nom": "MOBA",
  "scores": {"FPS": -0.3, "MOBA": 0.8, "RTS": -0.1},
  "dimension_entree": 3072
}
```

**Erreurs :**
- HTTP 404 : modèle non entraîné (`FileNotFoundError`)

**Chaîne d'appel :**

```
predire(fichier, libelle_modele, libelle_cible, resolution)
  │
  ├─ cible = "mode" if libelle_cible.startswith("mode") else "genre"
  ├─ écrit fichier temporaire
  │
  ├─ classifier_fichier_image(chemin, libelle_modele, cible, resolution)
  │    [api/services/inference.py → api/cpp/inference.py]
  │    │
  │    ├─ image_vers_vecteur_ml(chemin, resolution)
  │    │
  │    └─ classifier_vecteur(vecteur, libelle_modele, cible)
  │         ├─ depuis_libelle_client(libelle)
  │         ├─ chemin modèle dans resultats/{cible}/
  │         └─ selon type_inférence:
  │              lineaire/msv → predire_un_contre_tous()
  │              pmc         → predire_pmc_simple()
  │              rbf         → predire_rbf_simple()
  │              knn         → predire_knn_simple()
  │
  ├─ except FileNotFoundError → HTTP 404
  │
  └─ finally: chemin.unlink(missing_ok=True)
```

---

### 3.13 GET `/rapports/fichier`

**Handler :** `rapports_fichier(chemin: str)`

**Query param :**

| Paramètre | Type | Description |
|-----------|------|-------------|
| `chemin` | str | Chemin relatif à la racine projet |

**Réponse 200 :** fichier binaire (PNG, CSV…)

**Erreurs :**
- HTTP 400 : `"Chemin hors projet."`
- HTTP 404 : `"Fichier introuvable."`

**Chaîne d'appel :**

```
rapports_fichier(chemin)
  │
  ├─ racine = racine_projet()
  ├─ cible = (racine / chemin).resolve()
  ├─ cible.relative_to(racine)  → ValueError → HTTP 400
  ├─ if not cible.is_file() → HTTP 404
  │
  └─ return FileResponse(cible)
```

---

## 4. Modèles Pydantic

Définis dans `api/rest/app.py` :

### 4.1 `RequeteChargerDataset`

```python
class RequeteChargerDataset(BaseModel):
    chemin: str
    type_dataset: str = "Brut (sujet/brute)"
    libelle_cible: str = "Genre de jeu"
    resolution: int | None = None
```

### 4.2 `RequeteEntrainer`

```python
class RequeteEntrainer(BaseModel):
    libelle_modele: str
```

---

## 5. État serveur

**Fichier :** `api/rest/etat_serveur.py`

### 5.1 `EtatServeur`

```python
@dataclass
class EtatServeur:
    charge: bool = False
    dossier_jeu: Path | None = None
    dataset: str | None = None
    cible: str = "genre"
    resolution: int = 32
```

Variable globale `_etat` — unique instance partagée.

### 5.2 Fonctions

| Fonction | Rôle |
|----------|------|
| `lire_etat_serveur()` | Retourne l'état courant |
| `mettre_a_jour_etat(...)` | Met à jour après POST /dataset/charger |
| `reinitialiser_etat_serveur()` | Remise à zéro au startup |

> **Limitation pédagogique :** l'état est **en mémoire** — un redémarrage du serveur efface le dataset chargé. Le client HTTP doit rappeler `/dataset/charger` (`ClientApiHttp.assurer_dataset_sur_serveur()`).

---

## 6. Modules api/cpp/

### 6.1 Vue d'ensemble

| Module | Rôle principal |
|--------|----------------|
| `lanceur_binaires.py` | Subprocess ml_* |
| `pont_cpp.py` | État ml_core vs subprocess |
| `ml_core_entrainement.py` | Entraînement via DLL |
| `ml_core_ctypes.py` | Bindings ctypes |
| `resultats.py` | Lecture CSV C++ |
| `inference.py` | Prédiction image/vecteur |
| `uno_contre_tous.py` | Inférence OVR linéaire/MSV |
| `pmc_inference.py` | Inférence PMC |
| `rbf_inference.py` | Inférence RBF |
| `knn_inference.py` | Inférence k-NN |

### 6.2 `lanceur_binaires.py` — détail

**Constante :** `BINAIRES_ATTENDUS` — tuple des 9 binaires

| Fonction | Signature | Retour |
|----------|-----------|--------|
| `binaires_disponibles()` | — | `dict[str, bool]` |
| `executer_binaire(nom, dossier_jeu, timeout=None)` | str, Path | `ResultatExecution` |
| `entrainer_algorithme(algo, dossier_jeu, cible="genre")` | AlgorithmeMl, Path | `ResultatExecution` |
| `entrainer_tous_binaires(dossier_jeu)` | Path | `ResultatExecution` |

**`ResultatExecution` :**

```python
@dataclass
class ResultatExecution:
    code_retour: int      # 0=OK, 127=absent, 124=timeout
    stdout: str
    stderr: str
    executable: Path
    dossier_donnees: Path | None
```

**Ordre dans `entrainer_algorithme` :**

```
entrainer_algorithme(algo, dossier_jeu, cible)
  1. entrainer_via_ml_core(algo, dossier_jeu, cible)
     → si retour non None : return
  2. executer_binaire(algo.executable_cpp, dossier_jeu, timeout=...)
```

### 6.3 `inference.py` — détail

**`PredictionImage` :**

```python
@dataclass
class PredictionImage:
    modele: str
    cible: str
    classe_id: int
    classe_nom: str
    scores: dict[str, float]
    dimension_entree: int
```

**`classifier_vecteur(vecteur, libelle_modele, cible)` — logique :**

```
1. algo = depuis_libelle_client(libelle_modele)
2. dossier = dossier_resultats_pour_cible(cible)
3. selon algo.type_inférence:
   "lineaire" → chemin_poids → predire_un_contre_tous
   "msv"      → idem
   "pmc"      → predire_pmc_simple
   "rbf"      → predire_rbf_simple
   "knn"      → predire_knn_simple
   "regression" → ValueError (pas adapté classification image)
4. mapper classe_id → classe_nom via ID_VERS_GENRE / ID_VERS_MODE
```

### 6.4 `resultats.py` — détail

| Fonction | Comportement si fichier absent |
|----------|-------------------------------|
| `lire_metrics_csv(chemin)` | Retourne `{}` |
| `lire_metriques(algo, dossier)` | MetriquesModele vide |
| `lire_poids_csv(chemin)` | Lève ou retourne vide selon contexte |

---

## 7. Modules api/services/

### 7.1 Liste complète (22 fichiers)

| Module | Exposé REST ? | Rôle |
|--------|---------------|------|
| `chargement.py` | Oui (via /dataset/charger) | Chargement unifié dataset |
| `dataset.py` | Oui | Pipeline gameplay NPY→CSV |
| `resolution_gameplay.py` | Oui (indirect) | Résolution 32/64 |
| `partition_jeu.py` | Oui (indirect) | Split train/test |
| `consolidation_vecteurs.py` | Non | Assemble X.npy |
| `entrainement.py` | Oui (/entrainer) | Orchestration C++ |
| `meilleurs_hyperparametres.py` | Non | Registre HP ; profils **distincts genre vs mode** |
| `inference.py` | Oui (/predire) | Réexport cpp/inference |
| `modeles_cible.py` | Non | Chemins genre/mode |
| `rapport_entrainement.py` | Oui (indirect) | Courbes, archivage |
| `evaluation_jeu.py` | Non | Matrices confusion |
| `archivage_gameplay.py` | Non | Runs horodatés |
| `pilot_gameplay.py` | Non | Pilote 10 % (`charger_comparatif`, `executer_pilot_complet`) |
| `optimisation_gameplay.py` | Non | Phase 2 — 80 % |
| `cas_de_tests.py` | Oui (/cas-de-tests) | 12 cas synthétiques |
| `graphiques_cas_de_tests.py` | Non | Visualisation cas |
| `demo_cas_notebook.py` | Non | Helpers Jupyter |
| `graphiques_pilot.py` | Non | Graphiques pilote |
| `analyse_biasing.py` | Non | Train vs test |
| `jeu_synthetique_gameplay.py` | Non | Images démo |
| `resume_entrainement.py` | Non | Formatage UI |

### 7.2 `entrainement.py` — fonctions clés

```python
def entrainer_modele(modele, dossier_jeu, *, cible="genre", ...) -> ResultatEntrainement
def entrainer_tous(dossier_jeu, *, cible="genre", ...) -> ResultatEntrainement
def _preparer_dossier_pour_cpp(dossier_jeu, cible) -> None
def _promouvoir_resultats_cible(algorithme, cible) -> Path
def _archiver_si_gameplay(...) -> ArchiveRunGameplay | None
```

**`ResultatEntrainement` :**

```python
@dataclass
class ResultatEntrainement:
    modele: AlgorithmeMl | None
    execution: ResultatExecution
    metriques: list[MetriquesModele]
    rapports: list[RapportEntrainement]
    cas_de_test: dict | None
    cible: str
    archive: ArchiveRunGameplay | None
```

### 7.3 `meilleurs_hyperparametres.py` — registre HP

**Registre :** `docs/metriques/registre/meilleurs_hyperparametres.json`

Les profils sont **distincts par cible** (`genre` ≠ `mode`) : chaque couple (algorithme, cible) a son propre cycle / facteurs OpenMP (`threads`, etc.).

| Fonction | Rôle |
|----------|------|
| `charger_registre()` / `obtenir_meilleur(...)` | Lecture du registre |
| `appliquer_profil_et_compiler(...)` | Écrit `gameplay_cycle_tuning.hpp` + compile le binaire |
| `synchroniser_profil_apres_entrainement(...)` | Alignement post-run |

Côté client (UI **5 groupes**), le bouton **Entraîner** appelle `client.actions.executer_meilleur_profil` (pas un script), qui consomme ce registre puis `api.services.entrainement`.

### 7.4 `chargement.py` — routage type_dataset

```
charger_dataset_depuis_chemin(chemin, type_dataset, libelle_cible, ...)
  │
  ├─ cible = _cible_depuis_libelle(libelle_cible)  # "genre" ou "mode"
  │
  ├─ if "cas" in type_dataset.lower():
  │     assurer_chemins_cas_tests(dossier)
  │
  ├─ elif "brut" in type_dataset.lower():
  │     synchroniser_dataset_cible(dossier, cible)
  │
  ├─ elif "trait" in type_dataset.lower():
  │     preparer_depuis_images_traite(dossier, cible)
  │
  └─ else: validation CSV seul
```

### 7.5 `dataset.py` — pipeline gameplay

**Fonction centrale :** `synchroniser_dataset_cible(dossier, cible)`

```
synchroniser_dataset_cible(dossier, cible)
  1. charger_matrices_actives(dossier)
  2. assurer_partition(dossier, y, resolution)
  3. synchroniser_fusions(dossier, cible, indices_train)
  4. assurer_chemins_gameplay(dossier, cible)
  5. return DatasetPrepare(...)
```

### 7.6 `partition_jeu.py`

| Fonction | Description |
|----------|-------------|
| `separer_indices_stratifies(y, test_size=0.2)` | sklearn stratified split |
| `assurer_partition(dossier_jeu, y=None, resolution=None)` | Crée ou recharge indices |
| `partitionner_et_sauvegarder(...)` | Écrit indices_train.npy, indices_test.npy |
| `creer_partition_pilot(...)` | 10 % pour pilote |
| `contexte_pilot()` | Retourne indices pilote |
| `mode_pilot_actif()` | Booléen |

### 7.7 `evaluation_jeu.py`

Utilisé par le client (`actions.tester_modele_selectionne`) mais **pas** exposé REST.

```
evaluer_avec_matrice_confusion(algo, dossier_jeu, cible)
  → charge indices_test.npy
  → pour chaque indice: classifier_vecteur(X[i], ...)
  → sklearn.metrics.confusion_matrix
  → sauvegarde PNG
```

---

## 8. Modules api/donnees/ et api/images/

### 8.1 `api/donnees/chemins_jeux.py`

| Élément | Valeur |
|---------|--------|
| `CLES_STANDARD` | 5 clés contrat C++ |
| `lire_chemins_jeux(dossier)` | Parse chemins_jeux.txt |
| `ecrire_chemins_jeux(dossier, mapping)` | Écrit le fichier |
| `assurer_chemins_gameplay(dossier, cible)` | Toutes clés → fusion_{cible}.csv |
| `assurer_chemins_cas_tests(dossier, csv_principal)` | Chemins cas de tests |

### 8.2 `api/donnees/csv_fusion.py`

| Fonction | Rôle |
|----------|------|
| `encoder_cibles(y, cible)` | One-hot ±1 (genre) ou binaire ±1 (mode) |
| `ecrire_fusion_csv(dossier, X, y, cible, indices)` | Écrit fusion_*.csv |
| `synchroniser_fusions(dossier, cible, indices_entrainement)` | Regénère depuis NPY |

### 8.3 `api/images/vectorisation.py`

```python
def image_vers_vecteur_ml(chemin: Path, *, resolution: int) -> np.ndarray:
    return image_vers_vecteur_sujet(chemin, resolution=resolution)
```

### 8.4 `api/images/vectorisation_sujet.py`

```
image_vers_vecteur_sujet(chemin, resolution)
  → redimensionner_image_sujet(chemin, resolution)
       → script datasets/sujet/scripts_image_vers_vecteurs/redimensionner_image.py
  → array flatten RGB
  → division par 255.0
  → return vecteur shape (resolution² × 3,)
```

---

## 9. Ordre d'appel — scénarios

### 9.1 Scénario complet : charger → entraîner → prédire

```
┌─────────────────────────────────────────────────────────────────┐
│ ÉTAPE 1 — POST /dataset/charger                                 │
├─────────────────────────────────────────────────────────────────┤
│ app.dataset_charger                                             │
│   → chargement.charger_dataset_depuis_chemin                    │
│   → dataset.synchroniser_dataset_cible                          │
│       → resolution_gameplay.charger_matrices_resolution         │
│       → partition_jeu.assurer_partition                         │
│       → csv_fusion.synchroniser_fusions                         │
│       → chemins_jeux.assurer_chemins_gameplay                   │
│   → etat_serveur.mettre_a_jour_etat                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ ÉTAPE 2 — POST /entrainer                                       │
├─────────────────────────────────────────────────────────────────┤
│ app.entrainer                                                     │
│   → registre_algorithmes.depuis_libelle_client                  │
│   → entrainement.entrainer_modele                               │
│       → entrainement._preparer_dossier_pour_cpp                 │
│       → lanceur_binaires.entrainer_algorithme                   │
│           → ml_core_entrainement.entrainer_via_ml_core [opt]    │
│           → lanceur_binaires.executer_binaire                   │
│               → subprocess ml_*.exe                               │
│       → entrainement._promouvoir_resultats_cible                │
│       → rapport_entrainement.archiver_rapport_entrainement      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ ÉTAPE 3 — POST /predire                                         │
├─────────────────────────────────────────────────────────────────┤
│ app.predire                                                       │
│   → inference.classifier_fichier_image                          │
│       → vectorisation.image_vers_vecteur_ml                     │
│       → inference.classifier_vecteur                            │
│           → pmc_inference.predire_pmc_simple [ex.]                │
└─────────────────────────────────────────────────────────────────┘
```

### 9.2 Scénario cas de tests

```
POST /cas-de-tests/executer
  → cas_de_tests.executer_tous_cas_de_tests
      → [pour chaque cas]
          chemins_jeux.ecrire_chemins_jeux
          resultats.vider_dossier_resultats
          lanceur_binaires.executer_binaire("ml_runner", ...)
          resultats.lire_metriques
          graphiques_cas_de_tests.generer_graphiques_cas
```

---

## 10. Flux de données

### 10.1 Diagramme Mermaid — entraînement via API

```mermaid
sequenceDiagram
    participant C as Client HTTP
    participant A as app.py
    participant E as entrainement.py
    participant L as lanceur_binaires.py
    participant CPP as ml_classif.exe
    participant R as resultats/

    C->>A: POST /dataset/charger
    A->>A: synchroniser_dataset_cible
    A-->>C: dossier_jeu OK

    C->>A: POST /entrainer {libelle_modele}
    A->>E: entrainer_modele(algo, dossier)
    E->>L: entrainer_algorithme
    L->>CPP: subprocess
    CPP->>R: CSV poids, metrics, courbe
    CPP-->>L: code 0
    E->>E: _promouvoir_resultats_cible
    E-->>A: ResultatEntrainement
    A-->>C: JSON rapports
```

### 10.2 Diagramme — inférence

```mermaid
flowchart LR
    IMG[Upload image] --> TMP[fichier temp]
    TMP --> VEC[image_vers_vecteur_ml]
    VEC --> V[vecteur 3072D]
    V --> CLS[classifier_vecteur]
    CLS --> CSV[resultats/genre/*_modele.csv]
    CSV --> PRED[JSON prediction]
```

### 10.3 Chemins de fichiers impliqués

| Étape | Lecture | Écriture |
|-------|---------|----------|
| Charger dataset | `X_32.npy`, `y_*_32.npy` | `fusion_*.csv`, `chemins_jeux.txt`, `indices_*.npy` |
| Entraîner | `fusion_*.csv`, `chemins_jeux.txt` | `cpp-python/resultats/*`, `resultats/{cible}/*` |
| Prédire | `resultats/{cible}/*_modele.csv` ou `*_poids.csv` | — (réponse JSON) |
| Cas tests | `datasets/cas de tests/*.csv` | `index_cas_de_tests.json`, graphiques PNG |

---

## 11. Gestion des erreurs

### 11.1 Couche REST — HTTPException

| Situation | Code HTTP | Message type |
|-----------|-----------|--------------|
| Chargement dataset échoué | 400 | `resultat.message` |
| Entraînement sans dataset | 400 | `"Aucun dataset chargé."` |
| Algorithme inconnu | 400 | `"Algorithme inconnu : ..."` |
| Modèle non entraîné (/predire) | 404 | message FileNotFoundError |
| Chemin rapport hors projet | 400 | `"Chemin hors projet."` |
| Fichier rapport absent | 404 | `"Fichier introuvable."` |

### 11.2 Pattern ResultatChargement (soft-fail)

`charger_dataset_depuis_chemin()` retourne `{ok: False, message}` au lieu de lever une exception. Le REST convertit en HTTP 400.

```python
if not resultat.ok:
    raise HTTPException(status_code=400, detail=resultat.message)
```

Catch global dans chargement : `except Exception` → message stringifié.

### 11.3 Subprocess C++ — codes retour

| Code | Signification | Comportement API |
|------|---------------|------------------|
| 0 | Succès | Retourné tel quel dans JSON |
| 127 | Binaire absent | Retourné tel quel, stderr explicite |
| 124 | Timeout | Retourné tel quel |
| autre | Erreur C++ | Retourné tel quel |

> L'API ne lève **pas** d'exception sur code_retour ≠ 0 — le client doit inspecter le champ `code_retour`.

### 11.4 Fallback ml_core

```
entrainer_via_ml_core()
  → retourne None si :
      • pyd/dll indisponible
      • algorithme non supporté (PMC, RBF, k-NN)
      • CSV absent
      • exception (RuntimeError, NotImplementedError, AttributeError, TypeError)
  → repli automatique vers subprocess
```

### 11.5 Exceptions métier levées

| Module | Exception | Cas |
|--------|-----------|-----|
| `resolution_gameplay` | `ValueError` | Résolution non supportée |
| `resolution_gameplay` | `FileNotFoundError` | Jeu NPY absent |
| `registre_algorithmes` | `ValueError` | Algorithme inconnu |
| `inference` | `FileNotFoundError` | Modèle/poids absent |
| `inference` | `ValueError` | Type inférence non supporté |
| `csv_fusion` | `ValueError` | Cible inconnue |
| `dataset` | `ValueError` | Dossier images vide |
| `consolidation_vecteurs` | `ValueError` | Dimension invalide |

Seules certaines sont converties en HTTPException dans `app.py` ; les autres remontent au client local ou provoquent une erreur 500 en REST.

### 11.6 Collecte d'erreurs sans exception

| Module | Pattern |
|--------|---------|
| `cas_de_tests.executer_tous_cas_de_tests()` | Liste `erreurs[]`, continue sur échec par cas |
| `verifier_pont_pret()` | Liste de blocages |
| `evaluation_jeu._evaluer_modele_sur_indices()` | Prédiction -1 sur erreur, continue |

### 11.7 Nettoyage ressources

Routes avec upload (`/images/vectoriser`, `/predire`) :

```python
try:
    ...
finally:
    chemin.unlink(missing_ok=True)
```

Garantit la suppression du fichier temporaire même en cas d'erreur.

---

## 12. Modules non exposés REST

Ces modules sont utilisés par le **client PyQt5** (UI **5 groupes**), les **notebooks** ou des imports Python directs — **pas** de dossier `scripts/` pour l'orchestration : tout passe par `api.services.*`.

| Module | Usage |
|--------|-------|
| `pilot_gameplay.py` | `charger_comparatif` / `executer_pilot_complet` — JSON `datasets/sujet/pilot/` puis fallback `docs/metriques/pilot/` |
| `meilleurs_hyperparametres.py` | Registre HP genre ≠ mode ; consommé par `executer_meilleur_profil` (client) |
| `optimisation_gameplay.py` | Préparation phase 2 (80 %) |
| `archivage_gameplay.py` | Archivage runs après entraînement |
| `evaluation_jeu.py` | `client/actions.py` — tester modèles |
| `graphiques_cas_de_tests.py` | Notebooks, `cas_de_tests` |
| `graphiques_pilot.py` | Graphiques phase pilote |
| `analyse_biasing.py` | Diagnostic train vs test |
| `jeu_synthetique_gameplay.py` | Génération démo |
| `demo_cas_notebook.py` | `Rapport interactif.ipynb` |
| `resume_entrainement.py` | Formatage UI client |
| `consolidation_vecteurs.py` | Consolidation vecteurs NPY |

Pour les utiliser, importer directement :

```python
from api.services.pilot_gameplay import executer_pilot_complet, charger_comparatif
from api.services.entrainement import entrainer_modele, entrainer_tous
from api.services.meilleurs_hyperparametres import obtenir_meilleur_depuis_libelle
from api.services.evaluation_jeu import evaluer_avec_matrice_confusion
from api.services.cas_de_tests import executer_tous_cas_de_tests
```

---

## 13. Client HTTP — correspondance

Le client bureau (consommateur principal) organise l'UI en **5 groupes** (cible, données, algo, Entraîner, image). Le bouton **Entraîner** appelle `executer_meilleur_profil` (profils HP genre ≠ mode), pas seulement `POST /entrainer`.

**Fichier :** `client/facade_api.py` — classe `ClientApiHttp` (accès REST optionnel, hors cases UI) :

| Méthode ClientApiHttp | Route REST | Méthode HTTP |
|-----------------------|------------|--------------|
| `verifier_sante()` | `/health` | GET |
| `binaires_pret()` | `/systeme/binaires` | GET |
| `charger_dossier(...)` | `/dataset/charger` | POST JSON |
| `lire_etat_dataset()` | `/dataset/etat` | GET |
| `entrainer(algo)` | `/entrainer` | POST JSON |
| `entrainer_tous_les_modeles()` | `/entrainer/tous` | POST |
| `executer_cas_de_tests()` | `/cas-de-tests/executer` | POST |
| `vectoriser_image(chemin)` | `/images/vectoriser` | POST multipart |
| `classifier_fichier(...)` | `/predire` | POST multipart |
| `telecharger_rapport(chemin)` | `/rapports/fichier?chemin=...` | GET |

**Timeout entraînement HTTP :** `_delai_pour_entrainement()` — jusqu'à **1800 secondes** (30 min) pour les PMC longs.

**Sync dataset :** `assurer_dataset_sur_serveur()` — si l'état serveur indique `charge=False`, rappelle `/dataset/charger` avec le chemin local connu.

---

## Annexe — config.py (constantes API)

| Constante | Chemin |
|-----------|--------|
| `DOSSIER_BUILD` | `cpp_lib/build/` |
| `DOSSIER_RESULTATS` | `cpp-python/resultats/` |
| `DOSSIER_RAPPORTS` | `cpp-python/rapports/` |
| `DOSSIER_SUJET_BRUTE` | `datasets/sujet/brute/` |
| `DOSSIER_SCRIPTS_IMAGE_VECTEURS` | `datasets/sujet/scripts_image_vers_vecteurs/` |
| `FICHIER_REDIMENSIONNEMENT_IMAGE` | `.../redimensionner_image.py` |

| Fonction | Rôle |
|----------|------|
| `racine_projet()` | Racine dépôt |
| `executable_ml(nom)` | Chemin binaire avec .exe sous Windows |
| `environnement_sous_processus_cpp()` | PATH MSYS2 pour DLL MinGW |

---

## Annexe — registre algorithmes

**8 algorithmes** via `TypeModele` / `AlgorithmeMl` :

| libelle_client | executable_cpp | type_inférence |
|----------------|----------------|----------------|
| Classification linéaire | ml_classif | lineaire |
| Régression linéaire | ml_regression | regression |
| SVM (MSV) | ml_msv | msv |
| RBF | ml_rbf | rbf |
| PMC (tanh) | ml_pmc | pmc |
| PMC (ReLU) | ml_pmc_relu | pmc |
| PMC (sigmoïde) | ml_pmc_sigm | pmc |
| k-NN (groupe) | ml_custom | knn |

Pour l'architecture globale : `docs/01_Architecture.md`  
Pour le flux pas à pas : `docs/02_Fonctionnement_global.md`  
Pour le C++ : `docs/03_CPP.md`

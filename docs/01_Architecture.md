# Architecture du projet — Classification de captures de gameplay

**Projet annuel 3 — Big Data & Machine Learning**  
**Groupe :** Mathis De Castro, Rayane Belkassi, Axel Josse

Ce document décrit l'architecture complète du dépôt. Il s'adresse à un étudiant de 3ᵉ année qui découvre le projet : l'objectif n'est pas de « vendre » une solution, mais d'expliquer **pourquoi** chaque dossier existe, **qui** l'utilise et **comment** les données circulent.

**Points d'alignement code actuel :** pas de dossier `scripts/` (tout passe par `api.services.*`) ; client UI en **5 groupes** ; hyperparamètres **distincts genre ≠ mode** (`docs/metriques/registre/meilleurs_hyperparametres.json`) ; C++ en **CPU + OpenMP** (pas de GPU).

---

## Table des matières

1. [Problème et objectif](#1-problème-et-objectif)
2. [Vue d'ensemble](#2-vue-densemble)
3. [Dossiers de premier niveau](#3-dossiers-de-premier-niveau)
4. [Détail du dossier `api/`](#4-détail-du-dossier-api)
5. [Détail du dossier `client/`](#5-détail-du-dossier-client)
6. [Détail du dossier `cpp_lib/`](#6-détail-du-dossier-cpp_lib)
7. [Autres dossiers importants](#7-autres-dossiers-importants)
8. [Dépendances entre composants](#8-dépendances-entre-composants)
9. [Formats de données](#9-formats-de-données)
10. [Points d'entrée du projet](#10-points-dentrée-du-projet)

---

## 1. Problème et objectif

### 1.1 Contexte pédagogique

Le cours de machine learning demande d'implémenter des algorithmes **en C++** (pas seulement en Python avec scikit-learn). Notre sujet consiste à classifier des **captures d'écran de jeux vidéo** :

- **Genre** : FPS, MOBA ou RTS (3 classes)
- **Mode** : solo ou multijoueur (2 classes)

Une image brute (par exemple 1920×1080 pixels) est trop volumineuse pour être envoyée directement aux algorithmes du cours. On la transforme d'abord en **vecteur numérique** : pixels redimensionnés en 32×32 ou 64×64, aplatis en un vecteur de 3 072 ou 12 288 dimensions.

### 1.2 Contraintes de conception

| Contrainte | Conséquence architecturale |
|------------|---------------------------|
| Algorithmes en C++ | Dossier `cpp_lib/` avec binaires `ml_*` |
| Interface utilisateur | Client PyQt5 dans `client/` |
| Rendu client/serveur (syllabus) | API REST FastAPI dans `api/rest/` |
| Échange C++ ↔ Python | Fichiers CSV dans `cpp-python/resultats/` |
| Validation avant dataset réel | 12 cas de tests synthétiques dans `datasets/cas de tests/` |
| Dataset gameplay (~899 échantillons) | `datasets/sujet/brute/vecteurs/32/X_32.npy` |

### 1.3 Deux phases de travail

```
Phase A — Validation C++          Phase B — Dataset réel
─────────────────────────          ────────────────────────
datasets/cas de tests/      →      datasets/sujet/brute/
12 jeux synthétiques               ~899 captures vectorisées
(XOR, croix, régression…)          (X_32.npy, y_genre_32.npy…)
```

---

## 2. Vue d'ensemble

### 2.1 Schéma global (ASCII)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         UTILISATEUR / DÉVELOPPEUR                           │
└───────────────┬──────────────────────────────┬──────────────────────────────┘
                │                              │
                ▼                              ▼
    ┌───────────────────────┐      ┌───────────────────────┐
    │   client/main.py      │      │   lancer_api.py       │
    │   (PyQt5 — local)     │      │   (FastAPI — HTTP)    │
    └───────────┬───────────┘      └───────────┬───────────┘
                │                              │
                └──────────────┬───────────────┘
                               ▼
                ┌──────────────────────────────┐
                │         api/ (47 fichiers)    │
                │  services/  cpp/  images/     │
                │  donnees/   rest/             │
                └──────────────┬───────────────┘
                               │
           ┌───────────────────┼───────────────────┐
           ▼                   ▼                   ▼
┌──────────────────┐  ┌─────────────────┐  ┌──────────────────┐
│ datasets/        │  │ cpp_lib/build/  │  │ cpp-python/      │
│ .npy, CSV,       │  │ ml_classif      │  │ resultats/*.csv  │
│ chemins_jeux.txt │  │ ml_runner…      │  │ rapports/, graph │
└──────────────────┘  └─────────────────┘  └──────────────────┘
```

### 2.2 Flux de données simplifié

```
Image PNG/JPG  ──►  api/images/vectorisation.py  ──►  vecteur [3072]
                                                          │
Dataset NPY    ──►  api/services/dataset.py      ──►  fusion_genre.csv
                                                          │
                                                          ▼
                                              chemins_jeux.txt (contrat)
                                                          │
                                                          ▼
                                              cpp_lib/build/ml_classif.exe
                                                          │
                                                          ▼
                                              cpp-python/resultats/*.csv
                                                          │
                                                          ▼
                                              api/cpp/inference.py  ──►  prédiction
```

### 2.3 Technologies par couche

| Couche | Langage | Bibliothèques principales |
|--------|---------|---------------------------|
| Algorithmes ML | C++17 | STL + **OpenMP** (CPU multi-cœurs, pas de GPU) |
| Cœur métier | Python 3 | numpy, scikit-learn, Pillow |
| API REST | Python 3 | **FastAPI**, uvicorn, pydantic |
| Client graphique | Python 3 | **PyQt5** (UI 5 groupes) ; httpx disponible hors UI |
| Notebooks | Python 3 | Jupyter, matplotlib |
| Pont optionnel | Cython | ml_core.pyd (ctypes) |

> **Note importante :** l'API utilise **FastAPI**, pas Flask. Le point d'entrée est `lancer_api.py` qui lance uvicorn sur `api.rest.app:app`.

---

## 3. Dossiers de premier niveau

Le dépôt contient les dossiers principaux ci-dessous plus des fichiers racine (`README.md`, `lancer_api.py`, `requirements*.txt`). **Pas de dossier `scripts/`** : l'automatisation CLI / pipeline passe par `api.services.*` et les notebooks.

### 3.1 `algorithmes/`

| Attribut | Valeur |
|----------|--------|
| **Langage** | JSON |
| **Fichiers** | 1 (`algorithme.json`) |
| **Rôle** | Métadonnées de l'algorithme personnalisé k-NN |
| **Qui l'utilise** | Documentation ; le registre réel est dans `api/modeles.py` |
| **Entrées** | — |
| **Sorties** | — |

**Pourquoi ce dossier existe :** le syllabus demande un algorithme « maison » en plus de ceux du cours. Le k-NN est implémenté en C++ (`cpp_lib/src/algorithme_personnalise.cpp`) et décrit dans `algorithmes/algorithme.json` :

```json
{
  "identifiant": "algorithme_personnalise",
  "libelle_client": "k-NN (groupe)",
  "executable_cpp": "ml_custom",
  "cle_chemins_jeux": "algorithme_personnalise",
  "prefixe_resultats": "algorithme_personnalise",
  "type_inference": "knn",
  "fichier_modele_persistant": "algorithme_personnalise_modele.csv"
}
```

Le registre Python (`api/registre_algorithmes.py`) duplique ces informations via l'enum `TypeModele.ALGORITHME_PERSONNALISE`.

---

### 3.2 `api/`

| Attribut | Valeur |
|----------|--------|
| **Langage** | Python |
| **Fichiers** | **47 fichiers `.py`** |
| **Sous-dossiers** | `cpp/`, `donnees/`, `images/`, `rest/`, `services/` |
| **Rôle** | Cœur métier : chargement dataset, entraînement, inférence, graphiques |
| **Qui l'utilise** | `client/`, `lancer_api.py`, `notebooks/` |
| **Ce qu'il utilise** | `cpp_lib/build/ml_*`, `datasets/`, `cpp-python/resultats/` |
| **Entrées** | Images, chemins dossiers, fichiers NPY/CSV |
| **Sorties** | Prédictions, rapports JSON, graphiques PNG, CSV fusion |

**Pourquoi ce dossier existe :** centraliser toute la logique Python pour éviter de la dupliquer entre le client PyQt5, l'API REST et les notebooks Jupyter.

```
api/
├── config.py                 # Chemins projet (DOSSIER_BUILD, DOSSIER_RESULTATS…)
├── modeles.py                # Enum TypeModele (8 algorithmes)
├── registre_algorithmes.py   # Dataclass AlgorithmeMl
├── cpp/          (11 fichiers)  # Pont vers C++
├── donnees/      (4 fichiers)   # chemins_jeux.txt, CSV fusion
├── images/       (4 fichiers)   # Image → vecteur
├── rest/         (3 fichiers)   # FastAPI
└── services/     (21 fichiers)  # Logique métier
```

*(Voir section 4 pour le détail fichier par fichier.)*

---

### 3.3 `client/`

| Attribut | Valeur |
|----------|--------|
| **Langage** | Python |
| **Fichiers** | 7 |
| **Sous-dossiers** | `interface/` |
| **Rôle** | Application graphique PyQt5 pour charger, entraîner, inférer |
| **Qui l'utilise** | L'utilisateur final (étudiant, correcteur) |
| **Ce qu'il utilise** | `api/*` via `ClientMl` (UI 5 groupes) ; `ClientApiHttp` disponible hors UI |
| **Entrées** | Clics utilisateur, fichiers image, sélection modèle |
| **Sorties** | Affichage métriques, graphiques, journal, CSV export |

**Pourquoi ce dossier existe :** fournir une interface visuelle sans écrire de code Python. La fenêtre (`fenetre_principale.py`) est organisée en **5 groupes** :

1. **Que classer ?** — genre (FPS/MOBA/RTS) ou mode (solo/multi)
2. **Données** — jeu du projet / importer un dossier / cas de tests + partition **10 % / 80 % / 20 %**
3. **Algorithme** — choix du modèle
4. **Entraîner** — appelle `api.services.meilleurs_hyperparametres.executer_meilleur_profil` (profils **HP distincts genre ≠ mode**)
5. **Tester une image** — image au hasard / téléverser / Prédire

Plus de boutons ou combos : Brut/Traité, résolution 32/64, Entraîner tous, Comparer, case « Mode API REST ».

Le client fonctionne en **mode local** (`ClientMl` → `api.services.*`). `ClientApiHttp` et FastAPI restent disponibles techniquement (`lancer_api.py`), mais **il n'y a plus de case** dans la fenêtre pour basculer.

---

### 3.4 `cpp_lib/`

| Attribut | Valeur |
|----------|--------|
| **Langage** | C++17 |
| **Fichiers** | ~38 (headers, sources, tools, Makefile) |
| **Sous-dossiers** | `include/`, `src/`, `tools/`, `build/` |
| **Rôle** | Implémentation des 8 algorithmes ML + orchestration (**CPU + OpenMP**, pas de GPU) |
| **Qui l'utilise** | `api/cpp/lanceur_binaires.py` (subprocess) |
| **Ce qu'il utilise** | `chemins_jeux.txt` + CSV du dossier jeu |
| **Entrées** | Dossier contenant `chemins_jeux.txt` et CSV de features |
| **Sorties** | CSV dans `cpp-python/resultats/` (poids, métriques, courbes) |

**Pourquoi ce dossier existe :** respecter l'exigence du cours d'implémenter les algorithmes en C++. Python ne fait que **lancer** les binaires et **lire** les résultats CSV. Compilation hors notebooks : `cpp_lib/compiler_cpp.ps1`.

**Binaires produits** (dans `cpp_lib/build/`) :

| Binaire | Algorithme |
|---------|------------|
| `ml_classif` | Classification linéaire (perceptron) |
| `ml_regression` | Régression linéaire |
| `ml_msv` | SVM linéaire (MSV) |
| `ml_rbf` | Réseau RBF |
| `ml_pmc` | PMC tanh |
| `ml_pmc_relu` | PMC ReLU |
| `ml_pmc_sigm` | PMC sigmoïde |
| `ml_custom` | k-NN personnalisé |
| `ml_runner` | Tous les algorithmes d'un coup |

*(Voir section 6 et `docs/03_CPP.md` pour le détail C++.)*

---

### 3.5 `cpp-python/`

| Attribut | Valeur |
|----------|--------|
| **Langage** | Python, Cython |
| **Sous-dossiers** | `graphiques/`, `outils/`, `resultats/`, `rapports/` |
| **Rôle** | Passerelle CSV, extension Cython optionnelle, scripts utilitaires |
| **Qui l'utilise** | `api/`, notebooks |
| **Ce qu'il utilise** | Sorties C++, datasets |
| **Entrées** | CSV produits par C++ |
| **Sorties** | Graphiques PNG, rapports archivés |

**Pourquoi ce dossier existe :** séparer les **artefacts générés** (résultats, rapports) du code source, et héberger le pont Cython (`ml_core.pyx`) qui expose `ml_core_bridge.hpp` à Python.

| Chemin | Rôle |
|--------|------|
| `cpp-python/resultats/` | CSV écrits par le C++ (`*_metrics.csv`, `*_courbe.csv`…) |
| `cpp-python/rapports/` | Archives PNG/CSV post-entraînement (gitignoré) |
| `cpp-python/graphiques/tracer_resultats.py` | Courbes cas de tests |
| `cpp-python/graphiques/tracer_gameplay.py` | Graphiques dataset réel |
| `cpp-python/outils/lancer_cas_de_tests.py` | Définition des 12 cas synthétiques |
| `cpp-python/outils/consolider_vecteurs_gameplay.py` | Assemble `X_32.npy` depuis vecteurs individuels |
| `cpp-python/outils/generer_donnees_syllabus.py` | Régénère les CSV cas de tests |
| `cpp-python/ml_core.pyx` + `setup.py` | Extension Cython (optionnelle) |

---

### 3.6 `datasets/`

| Attribut | Valeur |
|----------|--------|
| **Langage** | — (données) |
| **Sous-dossiers** | `cas de tests/`, `sujet/` |
| **Rôle** | Stocker jeux synthétiques et dataset gameplay |
| **Qui l'utilise** | C++ (via CSV), Python (via NPY et services) |
| **Entrées** | Images gameplay, exports externes |
| **Sorties** | NPY, CSV fusion, indices train/test |

**Pourquoi ce dossier existe :** isoler les **données** du **code**. Deux jeux de données distincts coexistent.

#### 3.6.1 `datasets/cas de tests/`

12 jeux synthétiques pour valider chaque algorithme avant le dataset réel :

| Fichier CSV | Type de problème |
|-------------|------------------|
| `cl_synth_simple_cpp.csv` | Classification binaire simple |
| `cl_synth_multi_cpp.csv` | Multi-classes |
| `cl_synth_xor_cpp.csv` | XOR (non linéairement séparable) |
| `cl_synth_cross_cpp.csv` | Frontière en croix |
| `pmc_xor_cpp.csv` | XOR pour PMC |
| `mc_lineaire_cpp.csv` | Multi-classes linéaire |
| `mc_cross_cpp.csv` | Multi-classes croix |
| `reg_synth_lin1d_cpp.csv` | Régression 1D linéaire |
| `reg_synth_nonlin2d_cpp.csv` | Régression 2D non linéaire |
| `reg_synth_3dlin_cpp.csv` | Régression 3D linéaire |
| `reg_synth_3dnonlin_cpp.csv` | Régression 3D non linéaire |
| `reg_synth_3dtricky_cpp.csv` | Régression 3D difficile |

Fichiers annexes :
- `chemins_jeux.txt` — contrat de mapping clé → CSV
- `index_cas_de_tests.json`, `validation_cas_de_tests.json`
- Sous-dossiers `1/` à `12/` avec `donnees/metriques.json`

#### 3.6.2 `datasets/sujet/`

Dataset gameplay réel :

| Chemin | Contenu |
|--------|---------|
| `sujet/brute/vecteurs/32/X_32.npy` | Matrice features (~899 × 3072) |
| `sujet/brute/vecteurs/32/y_genre_32.npy` | Labels genre |
| `sujet/brute/vecteurs/32/y_mode_32.npy` | Labels mode |
| `sujet/brute/vecteurs/64/` | Même structure en 64×64 (12288 dim) |
| `sujet/brute/fusion_genre.csv` | CSV pour le C++ (train) |
| `sujet/brute/fusion_mode.csv` | CSV mode |
| `sujet/brute/chemins_jeux.txt` | Contrat C++ |
| `sujet/brute/.resolution_active` | Résolution courante (32 ou 64) |
| `sujet/brute/indices_train.npy`, `indices_test.npy` | Partition 80/20 |
| `sujet/scripts_image_vers_vecteurs/` | Scripts sujet (redimensionnement) |
| `sujet/pilot/` | Résultats pilote 10 % |
| `sujet/runs/` | Archives horodatées (gitignoré) |

> **Note :** les fichiers `.npy` ne sont pas toujours versionnés dans git (trop volumineux). Le pipeline est prêt ; il faut les placer sous `datasets/sujet/brute/vecteurs/32/` (ou importer un dossier via le client, groupe **Données**). Il n'existe plus de script `scripts/importer_vecteurs_brute.py`.

#### 3.6.3 Contrat `chemins_jeux.txt`

Fichier texte lu par le C++ (`utilitaires_csv.cpp`) et Python (`api/donnees/chemins_jeux.py`). Format :

```
classification_binaire=fusion_genre.csv
regression_diabetes=fusion_genre.csv
rbf_regression=fusion_genre.csv
pmc_tanh_iris_2d=fusion_genre.csv
algorithme_personnalise=fusion_genre.csv
```

Chaque **clé** correspond à un algorithme ; la **valeur** est le CSV relatif dans le dossier jeu. Python régénère ce fichier via `assurer_chemins_gameplay()`.

---

### 3.7 `docs/`

| Attribut | Valeur |
|----------|--------|
| **Langage** | Markdown |
| **Rôle** | Documentation technique et journaux d'évolution |
| **Qui l'utilise** | Équipe, correcteurs, futurs étudiants |

Fichiers de cette série et annexes utiles :
- `01_Architecture.md` … `12_CHOIX_ARCHITECTURE.md` — documentation technique numérotée
- `docs/metriques/registre/meilleurs_hyperparametres.json` — registre HP (**profils distincts genre vs mode**)
- Journaux d'optimisation `OPTIMISATION_*.md` et métriques sous `docs/metriques/`

> Anciens noms parfois cités ailleurs (`GUIDE_COMPLET_PROJET.md`, `EVOLUTIONS_PILOT_GAMEPLAY.md`, `ATTRIBUTION.md`) **ne font pas partie du livrable actuel** — se référer à la série `01_`…`12_` et au `README.md`.

**Pourquoi ce dossier existe :** documenter les choix de conception pour le rendu et la reprise du projet l'année suivante.

---

### 3.8 `notebooks/`

| Attribut | Valeur |
|----------|--------|
| **Langage** | Jupyter (Python) |
| **Fichiers** | 2 |
| **Rôle** | Démonstration interactive et livrable syllabus |
| **Qui l'utilise** | Correcteur, démonstration orale |
| **Ce qu'il utilise** | Même API que le client (`api.services.*`) |

| Notebook | Contenu |
|----------|---------|
| `Rapport interactif.ipynb` | Livrable complet : cas de tests + dataset réel 32×32 (~899 ex.) + entraînement gameplay + pilote |
| `Démonstration.ipynb` | Validation / démo des 12 cas de tests C++ |

**Flags** (cellule config du rapport, `False` = cache / lecture ; `True` = recalcul) :
- `LANCER_CAS_TESTS`
- `LANCER_ENTRAINEMENT_GAMEPLAY`
- `LANCER_PILOTE`

Les notebooks appellent les mêmes services que le client (`api.services.*`). La compilation C++ se fait **hors notebooks** via `cpp_lib/compiler_cpp.ps1`.

### 3.9 `rapports/`

| Attribut | Valeur |
|----------|--------|
| **Langage** | — (livrables) |
| **Rôle** | Zone pour documents Word, slides |
| **Contenu typique** | `Rapport dataset reel.docx` |

Les rapports **techniques** d'entraînement (PNG, CSV) vont dans `cpp-python/rapports/` via `api/services/rapport_entrainement.py`.

---

### 3.10 Services `api.services.*` (orchestration — remplace l'ancien `scripts/`)

Il n'y a **pas de dossier `scripts/`**. Les opérations autrefois documentées comme scripts CLI passent par les modules sous `api/services/` :

| Module / fonction | Rôle |
|-------------------|------|
| `entrainement.entrainer_modele` / `entrainer_tous` | Entraînement d'un algo ou via `ml_runner` |
| `meilleurs_hyperparametres.executer_meilleur_profil` | Entraînement UI : charge le registre `docs/metriques/registre/meilleurs_hyperparametres.json` — **profils DISTINCTS genre vs mode** |
| `pilot_gameplay.charger_comparatif` / `executer_pilot_complet` | Phase pilote 10 % ; JSON `datasets/sujet/pilot/comparatif_pilot_32_64.json` puis repli `docs/metriques/pilot/` |
| `cas_de_tests` / `demo_cas_notebook` | Batterie des 12 cas synthétiques (client + notebooks) |

Compilation C++ (hors notebooks) : `cpp_lib/compiler_cpp.ps1`.

---

### 3.11 Notebooks (démonstration et rapport)

Voir aussi §3.8. Les notebooks ne remplacent pas une suite pytest livrable : la validation pédagogique passe par les **cas de tests C++**, le client et le rapport interactif. Un éventuel `requirements-dev.txt` (ruff, etc.) reste optionnel pour le développement, **sans dossier `tests/` comme livrable**.

---

## 4. Détail du dossier `api/`

L'API Python compte **47 fichiers** répartis en 7 zones.

### 4.1 Fichiers racine `api/`

#### `api/__init__.py`
Marqueur de package Python. Permet `import api.services...`.

#### `api/config.py`
**Rôle :** chemins et constantes partagés par tout le projet.

| Fonction / constante | Description |
|---------------------|-------------|
| `racine_projet()` | Retourne le dossier contenant `api/`, `cpp_lib/`, `client/` |
| `DOSSIER_BUILD` | `cpp_lib/build/` — binaires `ml_*` |
| `DOSSIER_RESULTATS` | `cpp-python/resultats/` |
| `DOSSIER_RAPPORTS` | `cpp-python/rapports/` |
| `DOSSIER_SUJET_BRUTE` | `datasets/sujet/brute/` |
| `DOSSIER_CAS_TESTS` | implicite via `DOSSIER_DATASETS / "cas de tests"` |
| `executable_ml(nom)` | Chemin vers `ml_classif.exe` etc. |
| `dossier_brute_gameplay()` | Choisit `datasets/brute/` ou `sujet/brute/` |
| `environnement_sous_processus_cpp()` | Ajoute MSYS2/MinGW au PATH (Windows) |

#### `api/modeles.py`
**Rôle :** enum `TypeModele` — un membre par algorithme C++.

Propriétés importantes de chaque membre :
- `libelle_client` — texte affiché dans le combo PyQt5
- `executable_cpp` — nom du binaire (`ml_classif`, `ml_pmc`…)
- `cle_chemins_jeux` — clé dans `chemins_jeux.txt`
- `prefixe_resultats` — préfixe des CSV (`classification_lineaire`, `pmc_tanh`…)
- `fichier_modele_persistant` — nom du fichier modèle pour l'inférence
- `adapté_inférence_image` — utilisable sur une capture isolée

Méthodes :
- `TypeModele.pour_client()` — ordre d'affichage
- `TypeModele.depuis_libelle_client(libelle)` — résolution depuis l'UI

#### `api/registre_algorithmes.py`
**Rôle :** couche au-dessus de `TypeModele` pour le client et l'API.

| Élément | Description |
|---------|-------------|
| `AlgorithmeMl` | Dataclass : identifiant, libelle_client, executable_cpp, type_inférence… |
| `lister_algorithmes()` | Liste les 8 algorithmes |
| `depuis_libelle_client(libelle)` | Retourne un `AlgorithmeMl` |
| `depuis_identifiant(identifiant)` | Recherche par identifiant technique |
| `TypeInference` | Literal : `"lineaire"`, `"msv"`, `"pmc"`, `"rbf"`, `"knn"`, `"regression"` |

---

### 4.2 Dossier `api/cpp/` (11 fichiers)

Pont entre Python et C++.

#### `api/cpp/lanceur_binaires.py`
**Rôle :** lancer les binaires `cpp_lib/build/ml_*` en subprocess.

| Fonction | Description |
|----------|-------------|
| `ResultatExecution` | Dataclass : code_retour, stdout, stderr, executable, dossier_donnees |
| `binaires_disponibles()` | Vérifie quels `ml_*` existent sur disque |
| `executer_binaire(nom, dossier_jeu)` | Lance un binaire avec le dossier jeu en argument |
| `entrainer_algorithme(algo, dossier_jeu)` | Tente ml_core puis subprocess |
| `entrainer_tous_binaires(dossier_jeu)` | Lance `ml_runner` |

Codes spéciaux : `127` (binaire absent), `124` (timeout).

#### `api/cpp/pont_cpp.py`
**Rôle :** état du pont C++ ↔ Python (subprocess vs ml_core.pyd).

| Fonction | Description |
|----------|-------------|
| `EtatPontCpp` | Dataclass décrivant le mode actif |
| `etat_pont_cpp()` | Inspecte ml_core.pyd et binaires |
| `verifier_pont_pret()` | Liste des blocages |
| `charger_ml_core()` | Charge l'extension Cython ou ctypes |
| `ml_core_disponible()` | Booléen |
| `symboles_ml_core_exposes()` | Liste des fonctions C exportées |

#### `api/cpp/ml_core_entrainement.py`
**Rôle :** entraînement via bibliothèque dynamique (fallback subprocess).

| Fonction | Description |
|----------|-------------|
| `entrainer_via_ml_core(algo, dossier_jeu, cible)` | Linéaire et MSV uniquement |
| `_lire_fusion_csv()` | Lit le CSV fusion |
| `_entrainer_classif_ovr()` | One-vs-rest multi-classes |
| `_ecrire_poids()`, `_ecrire_metrics()` | Écrit les CSV résultats |

#### `api/cpp/ml_core_ctypes.py`
**Rôle :** bindings ctypes vers `ml_core.dll` / `libml_core.so`.

| Fonction | Description |
|----------|-------------|
| `_charger_dll()` | Charge la DLL |
| `ml_core_dll_disponible()` | Vérifie présence |
| Expose | `py_entrainer_classification_lineaire`, `py_entrainer_msv_sgd`… |

#### `api/cpp/resultats.py`
**Rôle :** lire les CSV produits par le C++.

| Fonction | Description |
|----------|-------------|
| `MetriquesModele` | Dataclass métriques |
| `lire_metriques(prefixe, cible)` | Lit `*_metrics.csv` |
| `lire_metrics_csv(chemin)` | Parse un CSV clé/valeur |
| `lire_poids_csv(chemin)` | Lit les poids linéaires |
| `chemin_poids(algo, cible)` | Chemin canonique |
| `chemin_modele_pmc_rbf(algo, cible)` | Chemin modèle PMC/RBF/k-NN |
| `vider_dossier_resultats()` | Nettoie avant cas de tests |

#### `api/cpp/inference.py`
**Rôle :** prédiction sur vecteur ou image.

| Fonction | Description |
|----------|-------------|
| `PredictionImage` | Dataclass : modele, cible, classe_id, classe_nom, scores |
| `classifier_vecteur(vecteur, libelle_modele, cible)` | Inférence principale |
| `classifier_fichier_image(chemin, libelle_modele, cible, resolution)` | Image → vecteur → prédiction |

#### `api/cpp/uno_contre_tous.py`
**Rôle :** inférence OVR pour linéaire et MSV.

| Fonction | Description |
|----------|-------------|
| `predire_un_contre_tous(vecteur, poids, classes)` | Vote OVR |
| `charger_poids_multi_classes(chemin)` | Charge `_poids.csv` ou `_ovr_poids.csv` |

#### `api/cpp/pmc_inference.py`
**Rôle :** inférence PMC (NaiveMLP).

| Fonction | Description |
|----------|-------------|
| `ModelePmc` | Structure du modèle sérialisé |
| `lire_modele_pmc(chemin)` | Parse `*_modele.csv` |
| `predire_pmc(vecteur, modele)` | Forward pass Python |
| `predire_pmc_simple(vecteur, chemin_modele)` | Wrapper |
| `grille_classes_pmc()` | Labels genre/mode |

#### `api/cpp/rbf_inference.py`
**Rôle :** inférence RBF.

| Fonction | Description |
|----------|-------------|
| `ModeleRbf`, `lire_modele_rbf()`, `predire_rbf()`, `predire_rbf_simple()` | |
| `grille_classes_rbf()`, `grille_regression_rbf_1d/2d()` | Visualisation |

#### `api/cpp/knn_inference.py`
**Rôle :** inférence k-NN personnalisé.

| Fonction | Description |
|----------|-------------|
| `ModeleKnn`, `lire_modele_knn()`, `predire_knn()`, `predire_knn_simple()` | |
| `grille_classes_knn()` | Labels |

---

### 4.3 Dossier `api/donnees/` (4 fichiers)

#### `api/donnees/chemins_jeux.py`
**Rôle :** gestion du contrat `chemins_jeux.txt`.

| Constante / fonction | Description |
|---------------------|-------------|
| `CLES_STANDARD` | Tuple des 5 clés C++ |
| `NOM_FICHIER` | `"chemins_jeux.txt"` |
| `lire_chemins_jeux(dossier)` | Parse le fichier |
| `ecrire_chemins_jeux(dossier, mapping)` | Écrit le fichier |
| `assurer_chemins_gameplay(dossier, cible)` | Pointe tout vers `fusion_{cible}.csv` |
| `assurer_chemins_cas_tests(dossier, csv_principal)` | Chemins cas de tests |

#### `api/donnees/csv_fusion.py`
**Rôle :** conversion NPY → CSV fusion pour le C++.

| Fonction | Description |
|----------|-------------|
| `encoder_cibles(y, cible)` | One-hot ±1 (genre) ou binaire ±1 (mode) |
| `ecrire_fusion_csv(dossier, X, y, cible, indices)` | Écrit `fusion_genre.csv` |
| `synchroniser_fusions(dossier, cible, indices_train)` | Regénère depuis NPY |

#### `api/donnees/cas_tests_reference.py`
**Rôle :** métadonnées de référence pour les graphiques des 12 cas.

---

### 4.4 Dossier `api/images/` (4 fichiers)

#### `api/images/vectorisation.py`
**Rôle :** point d'entrée image → vecteur ML.

| Fonction | Description |
|----------|-------------|
| `image_vers_vecteur_ml(chemin, resolution)` | Délègue à vectorisation_sujet |

#### `api/images/vectorisation_sujet.py`
**Rôle :** vectorisation conforme au script sujet.

| Fonction | Description |
|----------|-------------|
| `image_vers_vecteur_sujet(chemin, resolution)` | Redimensionne + flatten RGB /255 |
| `redimensionner_image_sujet(chemin, resolution)` | Appelle le script sujet |

#### `api/images/chargement_script_sujet.py`
**Rôle :** import dynamique de `datasets/sujet/scripts_image_vers_vecteurs/redimensionner_image.py`.

| Fonction | Description |
|----------|-------------|
| `charger_fonction_redimensionner()` | Import du script sujet |
| `redimensionner_via_script_sujet()` | Exécute le redimensionnement |

---

### 4.5 Dossier `api/rest/` (3 fichiers)

#### `api/rest/app.py`
**Rôle :** application FastAPI — 11 routes HTTP. Voir `docs/04_API.md`.

#### `api/rest/etat_serveur.py`
**Rôle :** état global du serveur REST (dataset chargé, cible, résolution).

| Fonction | Description |
|----------|-------------|
| `EtatServeur` | Dataclass : charge, dossier_jeu, dataset, cible, resolution |
| `lire_etat_serveur()` | Lit l'état global |
| `mettre_a_jour_etat(...)` | Met à jour après chargement |
| `reinitialiser_etat_serveur()` | Au startup FastAPI |

---

### 4.6 Dossier `api/services/` (21 fichiers)

#### `api/services/chargement.py`
Point d'entrée unifié pour charger un dataset (client + REST).

| Fonction | Description |
|----------|-------------|
| `ResultatChargement` | Dataclass : ok, message, dossier_jeu, dataset, cible |
| `charger_dataset_depuis_chemin()` | Route selon type_dataset (Brut, Traité, Cas tests, NPY) |

#### `api/services/dataset.py`
Pipeline gameplay : brut → NPY → CSV fusion.

| Fonction | Description |
|----------|-------------|
| `DatasetPrepare`, `JeuVectorise` | Dataclasses |
| `jeu_brute_valide()`, `jeu_brute_pret()` | Validations |
| `compter_echantillons()` | Compte les exemples |
| `preparer_jeu_gameplay()`, `pipeline_brut_vers_jeu_ml()` | Préparation complète |
| `synchroniser_dataset_cible()` | Orchestration principale |
| `charger_jeu_brute_par_defaut()` | Jeu par défaut |
| `est_dossier_cas_tests()` | Détection cas de tests |

#### `api/services/resolution_gameplay.py`
Gestion résolution 32/64.

| Fonction | Description |
|----------|-------------|
| `InfosResolution` | Métadonnées résolution |
| `lire_resolution_active()`, `ecrire_resolution_active()` | Fichier `.resolution_active` |
| `dimension_vecteur(32)` → 3072, `dimension_vecteur(64)` → 12288 | |
| `publier_fichiers_canoniques()` | Copie `X_32.npy` → `X.npy` |
| `charger_matrices_resolution()`, `charger_matrices_actives()` | Charge NPY |
| `normaliser_descripteurs()` | Pixels 0–255 → [0, 1] |

#### `api/services/partition_jeu.py`
Partition stratifiée train/test.

| Fonction | Description |
|----------|-------------|
| `separer_indices_stratifies()` | Split 80/20 |
| `assurer_partition()` | Crée ou recharge indices |
| `partitionner_et_sauvegarder()` | Écrit `.npy` |
| `creer_partition_pilot()` | Split 10 % pilote |
| `contexte_pilot()`, `mode_pilot_actif()` | Mode pilote |
| `libelle_jeu_test()` | Libellé pour logs |

#### `api/services/consolidation_vecteurs.py`
Assemble vecteurs individuels en matrices.

| Fonction | Description |
|----------|-------------|
| `ResumeConsolidation` | Résumé de l'opération |
| `consolider_resolution()`, `consolider_toutes_resolutions()` | |
| `assurer_jeu_consolide()` | Point d'entrée |
| `lister_vecteurs_individuels()`, `compter_vecteurs_individuels()` | |

#### `api/services/meilleurs_hyperparametres.py`
Registre et application des meilleurs hyperparamètres (**genre ≠ mode**).

| Fonction | Description |
|----------|-------------|
| `executer_meilleur_profil(...)` | Point d'entrée UI « Entraîner » : applique le profil du registre puis entraîne |
| Registre | `docs/metriques/registre/meilleurs_hyperparametres.json` |

#### `api/services/entrainement.py`
Orchestration entraînement C++.

| Fonction | Description |
|----------|-------------|
| `ResultatEntrainement` | Dataclass résultat |
| `entrainer_modele(algo, dossier_jeu, cible)` | Entraîne un algorithme |
| `entrainer_tous(dossier_jeu, cible)` | Lance `ml_runner` |
| `_preparer_dossier_pour_cpp()` | Partition + fusion train only |
| `_promouvoir_resultats_cible()` | Copie vers `resultats/{genre\|mode}/` |
| `_archiver_si_gameplay()` | Archive le run |

#### `api/services/inference.py`
Réexport vers `api.cpp.inference`.

#### `api/services/modeles_cible.py`
Chemins résultats par cible.

| Fonction | Description |
|----------|-------------|
| `dossier_resultats_pour_cible(cible)` | `cpp-python/resultats/genre/` ou `mode/` |
| `ID_VERS_GENRE`, `ID_VERS_MODE` | Mapping id → libellé |

#### `api/services/rapport_entrainement.py`
Courbes et archivage rapports.

| Fonction | Description |
|----------|-------------|
| `MeilleurEssai`, `RapportEntrainement` | Dataclasses |
| `lire_courbe_csv()`, `analyser_meilleur_essai()` | Analyse |
| `archiver_rapport_entrainement()` | Archive PNG/CSV |
| `serialiser_rapport()`, `deserialiser_rapport()` | JSON pour API |
| `generer_graphiques()`, `tracer_courbe_perte_et_deplacement()` | Visualisation |

#### `api/services/evaluation_jeu.py`
Évaluation train/test.

| Fonction | Description |
|----------|-------------|
| `modele_entraine(algo, cible)` | Vérifie CSV présents |
| `evaluer_modele_sur_test()`, `evaluer_modele_sur_train()` | Scores |
| `evaluer_avec_matrice_confusion()` | Matrice + PNG |
| `evaluer_tous_les_modeles_entraines()` | Comparatif |
| `formater_rapport_evaluation()`, `formater_rapport_comparatif()` | Texte UI |

#### `api/services/archivage_gameplay.py`
Archivage horodaté des runs.

| Fonction | Description |
|----------|-------------|
| `ArchiveRunGameplay`, `archiver_run_gameplay()` | |
| `generer_graphiques_run()`, `lister_runs_gameplay()` | |
| `nouveau_id_run()` | Identifiant unique |

#### `api/services/pilot_gameplay.py`
Phase pilote 10 % (32 vs 64).

| Fonction | Description |
|----------|-------------|
| `executer_pilot_resolution()`, `executer_pilot_complet()` | |
| `sauvegarder_comparatif()`, `charger_comparatif()` | JSON : `datasets/sujet/pilot/comparatif_pilot_32_64.json` puis repli `docs/metriques/pilot/` |
| `completer_comparatif_pilot()` | Complète k-NN |

#### `api/services/optimisation_gameplay.py`
Phase 2 — entraînement 80 %.

| Fonction | Description |
|----------|-------------|
| `rapport_pilote_existe()` | Prérequis phase 2 |
| `preparer_partition_optimisation_80pct()` | |
| `verifier_preconditions_optimisation()` | Liste blocages |

#### `api/services/cas_de_tests.py`
Orchestration 12 cas synthétiques.

| Fonction | Description |
|----------|-------------|
| `CasActif`, `executer_tous_cas_de_tests()` | |
| `dossier_est_cas_de_tests()`, `cas_actif_depuis_dossier()` | |

#### `api/services/graphiques_cas_de_tests.py`
Visualisation frontières de décision (~40 fonctions internes).

| Fonction | Description |
|----------|-------------|
| `generer_graphiques_cas()`, `generer_tous_graphiques_cas()` | |
| `afficher_graphiques_cas()`, `dossier_graphiques_cas()` | |

#### Autres services

| Fichier | Rôle |
|---------|------|
| `demo_cas_notebook.py` | Helpers Jupyter : `lancer_ml_runner()`, `afficher_tous_les_cas()` |
| `graphiques_pilot.py` | `tracer_comparaison_pilote()`, `generer_synthese_pilot()` |
| `analyse_biasing.py` | Diagnostic biais/variance train vs test |
| `jeu_synthetique_gameplay.py` | Génère 12 images démo synthétiques |
| `resume_entrainement.py` | `formater_resultats_entrainement()` pour l'UI |

---

## 5. Détail du dossier `client/`

### 5.1 Structure

```
client/
├── main.py                          # Point d'entrée PyQt5
├── facade_api.py                    # ClientMl + ClientApiHttp
├── actions.py                       # Actions UI métier
└── interface/
    ├── fenetre_principale.py        # QMainWindow
    ├── ui_helpers.py                # Thread worker + textes aide
    ├── style_fenetre_principale.py  # STYLESHEET dark theme
    └── __init__.py
```

### 5.2 `client/main.py`

Point d'entrée minimal :

1. Ajoute `RACINE_PROJET` et `DOSSIER_CLIENT` à `sys.path`
2. Crée `QApplication`
3. Instancie `FenetrePrincipale()` et affiche la fenêtre
4. `app.exec_()` — boucle événementielle Qt

Lancement : `python client/main.py`

### 5.3 `client/facade_api.py`

Deux classes client partageant la même interface.

#### `EtatClientMl` (dataclass)
État local : `dossier_jeu`, `dataset`, `derniere_image`, `dernier_vecteur`, `cible`, `resolution`.

#### `ClientMl` — mode local

| Méthode | Appel sous-jacent |
|---------|-------------------|
| `definir_cible(cible)` | Met à jour état + `_recharger_dataset_cible()` |
| `definir_resolution(resolution)` | Idem |
| `binaires_pret()` | `binaires_disponibles()` |
| `preparer_depuis_brut(dossier)` | `api.services.dataset.*` |
| `entrainer(algo)` | `entrainer_modele()` |
| `entrainer_tous_les_modeles()` | `entrainer_tous()` |
| `executer_cas_de_tests()` | `executer_tous_cas_de_tests()` |
| `vectoriser_image(chemin)` | `image_vers_vecteur_ml()` |
| `classifier(vecteur, libelle)` | `classifier_vecteur()` |
| `classifier_fichier(chemin, libelle)` | `classifier_fichier_image()` |
| `_vecteur_pour_inference()` | Valide dimension vecteur |

#### `ClientApiHttp` — mode REST

Mêmes méthodes via `httpx` :
- `GET /health`, `/systeme/binaires`, `/dataset/etat`
- `POST /dataset/charger`, `/entrainer`, `/entrainer/tous`
- `POST /cas-de-tests/executer`, `/images/vectoriser`, `/predire`
- `GET /rapports/fichier`

Méthodes spécifiques :
- `assurer_dataset_sur_serveur()` — sync avant entraînement HTTP
- `_delai_pour_entrainement()` — timeout jusqu'à 1800 s pour PMC

### 5.4 `client/actions.py`

Couche entre l'UI et la facade. Dataclasses et fonctions exportées.

#### Dataclasses

| Classe | Champs principaux |
|--------|-------------------|
| `ResultatInference` | classe_id, classe_nom, scores |
| `LigneComparaison` | modele, prediction, scores |
| `ResultatComparaison` | lignes[], image |
| `ResultatExport` | chemin_csv |
| `ResultatActionEntrainement` | message, rapports, graphiques |

#### Fonctions publiques (`__all__`)

| Fonction | Rôle |
|----------|------|
| `charger_dataset(client, chemin, type_dataset, libelle_cible)` | Charge un jeu |
| `tirer_image_aleatoire(client)` | Image aléatoire du dataset |
| `ouvrir_et_vectoriser(client, chemin)` | Vectorise une image |
| `inferer_sur_image(client, libelle_modele, chemin)` | Prédiction |
| `comparer_modeles_sur_image(client, chemin)` | Infère tous les modèles |
| `exporter_comparaison_csv(resultat, chemin)` | Export CSV `;` |
| `entrainer_modele_selectionne(client, libelle)` | Entraîne 1 algo |
| `entrainer_tous_les_modeles(client)` | Entraîne via `ml_runner` |
| `tester_modele_selectionne(client, libelle)` | Matrice confusion test |
| `tester_tous_les_modeles(client)` | Comparatif multi-modèles |
| `lancer_tous_cas_de_tests(client)` | 12 cas synthétiques |
| `racine_rapports_entrainement()` | Chemin rapports |

#### Helpers privés

- `_formater_prediction()` — texte affichable
- `_modeles_pour_image()` — filtre modèles adaptés inférence image
- `_verifier_binaire_pour_modele()` — vérifie binaire C++ présent
- `_rafraichir_graphiques_rapports()` — recharge PNG dans l'UI
- `_graphique_cas_de_test()` — affiche graphique cas de tests

### 5.5 `client/interface/fenetre_principale.py`

Classe `FenetrePrincipale(QMainWindow)` — fenêtre principale.

#### Construction

| Méthode | Rôle |
|---------|------|
| `__init__()` | Crée `ClientMl()`, construit UI, connecte signaux |
| `_construire_ui()` | **5 groupes** (Que classer, Données, Algorithme, Entraîner, Tester une image) + onglets |
| `_connecter_signaux()` | Branche boutons/combos |

#### Handlers principaux

| Handler | Action déclenchée |
|---------|-------------------|
| `_changer_cible()` | Genre ↔ Mode |
| `_changer_source_donnees()` / `_recharger_donnees()` | Jeu projet / importer / cas de tests |
| `_action_entrainer()` | Thread → `executer_meilleur_profil` (ou cas de tests si source = cas) |
| `_action_hasard()` | Image aléatoire dataset |
| `_action_televerser()` | Ouvre fichier image |
| `_action_predire()` | Prédiction |
| `_apres_entrainement()` | Callback succès thread |
| `_erreur()` | Callback erreur thread |

#### Widgets clés (5 groupes)

1. `combo_cible` — Type de jeu / Mode de jeu
2. `combo_donnees` + `combo_partition` — source + partition 10 % / 80 % / 20 %
3. `combo_modele` — Liste des algorithmes
4. `btn_entrainer` — `executer_meilleur_profil` (HP genre ≠ mode)
5. `btn_hasard` / `btn_televerser` / `btn_predire` — image et prédiction

Onglets droite : Résultats, Métriques, Journal (`zone_log`, `zone_metriques`, `label_apercu`).

**Retiré de l'UI :** Brut/Traité, combo résolution, Entraîner tous, Comparer, case Mode API REST.
### 5.6 `client/interface/ui_helpers.py`

| Élément | Rôle |
|---------|------|
| `Travailleur(QObject)` | Exécute fonction en thread, émet `termine` / `erreur` |
| `lancer_dans_thread(...)` | Lance QThread avec callback |
| `TEXTE_AIDE_DATASET` | Texte d'aide chargement |
| `TEXTE_AIDE_ENTRAINEMENT` | Texte d'aide entraînement |
| `TEXTE_AIDE_INFERENCE` | Texte d'aide inférence |

### 5.7 `client/interface/style_fenetre_principale.py`

Constante `STYLESHEET` — thème sombre pour PyQt5.

---

## 6. Détail du dossier `cpp_lib/`

### 6.1 Structure

```
cpp_lib/
├── compiler_cpp.ps1       # Script compilation Windows (OpenMP, hors notebooks)
├── build/
│   └── Makefile           # Build GNU make
├── include/               # 12 headers .hpp
├── src/                   # 14 fichiers .cpp
└── tools/                 # 10 points d'entrée ml_*
```

> Les binaires tournent en **CPU + OpenMP** (pas de GPU).
### 6.2 Headers `include/`

| Fichier | Contenu |
|---------|---------|
| `pmc.hpp` | Classe `NaiveMLP` |
| `classification_lineaire.hpp` | `entrainer_classification_lineaire`, `prediction_classification_lineaire` |
| `regression_lineaire.hpp` | `entrainer_regression_lineaire`, `prediction_regression_lineaire` |
| `msv.hpp` | `entrainer_msv_sgd`, `prediction_msv` |
| `rbf.hpp` | `entrainer_rbf`, `prediction_rbf`, struct `EntrainementRBF` |
| `algorithme_personnalise.hpp` | struct `ModeleKnn`, `predire_knn`, `choisir_k_optimal` |
| `utilitaires_csv.hpp` | struct `JeuCsv`, I/O CSV, `lire_chemins_jeux` |
| `lancer_taches.hpp` | `executer_toutes_les_taches`, `demo_*` |
| `lancer_pmc.hpp` | `demo_pmc_tanh`, `demo_pmc_relu`, `demo_pmc_sigm` |
| `lancer_pmc_commun.hpp` | Implémentation inline des démos PMC |
| `gameplay_cycle_tuning.hpp` | struct `GameplayCycleTuning`, `tuning_gameplay_cycle()` |
| `ml_core_bridge.hpp` | API C exportée pour Python |

### 6.3 Sources `src/`

| Fichier | Algorithme |
|---------|------------|
| `classification_lineaire.cpp` | Perceptron linéaire SGD, labels ±1 |
| `regression_lineaire.cpp` | Régression MSE par descente de gradient |
| `msv.cpp` | SVM hinge + SGD primal |
| `rbf.cpp` | k-means centres + régression sur features RBF |
| `pmc_tanh.cpp` | NaiveMLP avec tanh |
| `pmc_relu.cpp` | NaiveMLP avec ReLU |
| `pmc_sigm.cpp` | NaiveMLP avec sigmoïde |
| `algorithme_personnalise.cpp` | k-NN, sélection k par LOO |
| `utilitaires_csv.cpp` | Lecture/écriture CSV, parsing chemins_jeux |
| `lancer_taches.cpp` | Orchestrateur (~970 lignes) |
| `ml_core_bridge.cpp` | Pont C pour ctypes/Cython |
| `lancer_pmc_*.cpp` | Stubs (non compilés) |

### 6.4 Outils `tools/`

| Fichier | Binaire | Fonction appelée |
|---------|---------|------------------|
| `ml_classif.cpp` | `ml_classif` | `demo_classification_lineaire` |
| `ml_regression.cpp` | `ml_regression` | `demo_regression_lineaire` |
| `ml_msv.cpp` | `ml_msv` | `demo_msv` |
| `ml_rbf.cpp` | `ml_rbf` | `demo_rbf` |
| `ml_pmc.cpp` | `ml_pmc` | `demo_pmc_tanh` |
| `ml_pmc_relu.cpp` | `ml_pmc_relu` | `demo_pmc_relu` |
| `ml_pmc_sigm.cpp` | `ml_pmc_sigm` | `demo_pmc_sigm` |
| `ml_custom.cpp` | `ml_custom` | `demo_algorithme_personnalise` |
| `ml_runner.cpp` | `ml_runner` | `executer_toutes_les_taches` |
| `outil_main.hpp` | — | `code_depuis_args`, `dossier_jeu_depuis_args` |

### 6.5 Classe `NaiveMLP` (PMC)

Déclarée dans `cpp_lib/include/pmc.hpp` :

| Méthode | Rôle |
|---------|------|
| `NaiveMLP(npl, graine_init=42)` | Construit le réseau |
| `propager(entree, classification)` | Forward pass |
| `predire(entree, classification)` | Forward + extraction sortie |
| `entrainer(entrees, sorties, pas, lr, classification)` | SGD stochastique |
| `poids()` | Accès aux poids W_ |

Trois implémentations d'activation (une par binaire) : tanh, ReLU, sigmoïde.

---

## 7. Autres dossiers importants

### 7.1 Fichiers racine

| Fichier | Rôle |
|---------|------|
| `README.md` | Vue d'ensemble, installation |
| `lancer_api.py` | Démarre uvicorn sur port 8000 |
| `requirements.txt` | numpy, matplotlib, scikit-learn, Pillow, cython |
| `requirements-api.txt` | fastapi, uvicorn, python-multipart |
| `requirements-client.txt` | PyQt5, httpx |
| `requirements-dev.txt` | Outils dev optionnels (lint) — pas de suite pytest livrable |
| `.gitignore` | Exclut resultats/, rapports/, .npy volumineux |

---

## 8. Dépendances entre composants

### 8.1 Matrice qui-utilise-quoi

```
┌─────────────┬──────────────────────────────────────────────────────────┐
│ Composant   │ Dépend de                                                │
├─────────────┼──────────────────────────────────────────────────────────┤
│ client/     │ api/* (ClientMl local ; ClientApiHttp hors UI principale)│
│ api/rest/   │ api/services/*, api/cpp/*                                │
│ api/services│ api/cpp/*, api/donnees/*, api/images/*, datasets/        │
│ api/cpp/    │ cpp_lib/build/ml_* (OpenMP), cpp-python/resultats/       │
│ cpp_lib/    │ chemins_jeux.txt + CSV (datasets/)                       │
│ notebooks/  │ api/services/*, api/cpp/*                                │
└─────────────┴──────────────────────────────────────────────────────────┘
```

### 8.2 Schéma entraînement (ASCII)

```
Client UI (5 groupes)         API Python                         C++
─────────                     ──────────                         ───
[Entraîner]  ──►  executer_meilleur_profil()  ──►  registre HP genre≠mode
                      │
                      ▼
               entrainer_modele()  ──►  assurer_partition()
                      │                  synchroniser_fusions()
                      │                  assurer_chemins_gameplay()
                      ▼
               entrainer_algorithme()
                      │
                      ├──► entrainer_via_ml_core() [optionnel]
                      │
                      └──► subprocess ml_classif.exe dossier_jeu  (CPU + OpenMP)
                                    │
                                    ▼
                            lit chemins_jeux.txt
                            lit fusion_genre.csv
                            entraîne, écrit CSV
                                    │
                                    ▼
               _promouvoir_resultats_cible()  ◄── cpp-python/resultats/
               archiver_rapport_entrainement()
```
### 8.3 Schéma inférence (ASCII)

```
Image PNG  ──►  image_vers_vecteur_ml()  ──►  vecteur [3072]
                                                    │
                                                    ▼
                                         classifier_vecteur()
                                                    │
                    ┌───────────────────────────────┼───────────────────────┐
                    ▼                               ▼                       ▼
           predire_un_contre_tous()        predire_pmc_simple()    predire_knn_simple()
           (linéaire, MSV)                  (PMC)                   (k-NN)
                    │                               │                       │
                    └───────────────────────────────┴───────────────────────┘
                                                    │
                                                    ▼
                                         PredictionImage
                                         (classe_id, classe_nom, scores)
```

---

## 9. Formats de données

### 9.1 Fichiers NPY

| Fichier | Shape typique | Description |
|---------|---------------|-------------|
| `X_32.npy` | (899, 3072) | Features normalisées 32×32×3 |
| `X_64.npy` | (899, 12288) | Features 64×64×3 |
| `y_genre_32.npy` | (899,) | Labels 0, 1, 2 (FPS, MOBA, RTS) |
| `y_mode_32.npy` | (899,) | Labels 0, 1 (solo, multijoueur) |
| `indices_train.npy` | (~719,) | Indices entraînement 80 % |
| `indices_test.npy` | (~180,) | Indices test 20 % |

### 9.2 CSV fusion (pour C++)

`fusion_genre.csv` : colonnes features + colonnes cibles encodées ±1 (one-hot).

Généré par `api/donnees/csv_fusion.py` → `ecrire_fusion_csv()`.

### 9.3 CSV résultats C++ (préfixes)

| Préfixe | Fichiers |
|---------|----------|
| `classification_lineaire` | `_poids.csv`, `_ovr_poids.csv`, `_courbe.csv`, `_metrics.csv`, `_parametres.csv` |
| `msv` | `_poids.csv`, `_courbe.csv`, `_metrics.csv`, `_parametres.csv` |
| `pmc_tanh` / `pmc_relu` / `pmc_sigm` | `_modele.csv`, `_points.csv`, `_courbe.csv`, `_metrics.csv`, `_parametres.csv` |
| `rbf` | `_modele.csv`, `_courbe.csv`, `_points.csv`, `_metrics.csv`, `_parametres.csv` |
| `algorithme_personnalise` | `_modele.csv`, `_points.csv`, `_courbe.csv`, `_metrics.csv`, `_parametres.csv` |

---

## 10. Points d'entrée du projet

| Commande / module | Effet |
|-------------------|-------|
| `python client/main.py` | Lance le client PyQt5 (UI **5 groupes**) |
| `python lancer_api.py` | Lance FastAPI sur http://127.0.0.1:8000 (hors case UI) |
| `.\cpp_lib\compiler_cpp.ps1` | Compile les binaires C++ (CPU + OpenMP) |
| `cpp_lib\build\ml_runner.exe "datasets\cas de tests"` | Exécute tous les algos sur cas de tests |
| `api.services.entrainement.entrainer_modele` / `entrainer_tous` | Entraînement gameplay |
| `api.services.meilleurs_hyperparametres.executer_meilleur_profil` | Entraînement UI (HP **genre ≠ mode**) |
| `api.services.pilot_gameplay.charger_comparatif` / `executer_pilot_complet` | Pilote 10 % |
| `api.services.cas_de_tests` / `demo_cas_notebook` | 12 cas synthétiques |
| `notebooks/Rapport interactif.ipynb` | Rapport (flags `LANCER_*`) |
| `notebooks/Démonstration.ipynb` | Démonstration cas de tests |

---

## Annexe — Checklist pour un nouvel arrivant

1. Cloner le dépôt et créer un venv Python
2. `pip install -r requirements.txt -r requirements-api.txt -r requirements-client.txt`
3. Compiler le C++ : `.\cpp_lib\compiler_cpp.ps1`
4. Vérifier les binaires : `cpp_lib\build\ml_runner.exe`
5. Lancer les cas de tests depuis le client (groupe Données → Cas de tests) ou les notebooks
6. Placer `X_32.npy` sous `datasets/sujet/brute/vecteurs/32/` si absent
7. Charger le dataset gameplay (groupe Données) et entraîner via `executer_meilleur_profil` (HP genre ≠ mode)
8. Tester l'inférence sur une capture (groupe 5)

Pour le détail du fonctionnement pas à pas, voir `docs/02_Fonctionnement_global.md`.  
Pour le C++ en profondeur, voir `docs/03_CPP.md`.  
Pour l'API REST, voir `docs/04_API.md`.

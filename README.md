# Projet Annuel 3 — Big Data & Machine Learning

**Groupe :** Mathis De Castro, Rayane Belkassi, Axel Josse

Application de **classification de captures d'écran de jeux vidéo** : reconnaître le **genre** (FPS, MOBA, RTS) et le **mode** (solo ou multijoueur). Les algorithmes du cours sont implémentés en **C++ (CPU + OpenMP)**, orchestrés par une couche **Python** (`api.services.*`), exposés via une **API REST FastAPI** et utilisables depuis un **client PyQt5**.

Ce README est la **porte d'entrée** du dépôt. La documentation complète pour la soutenance se trouve dans `docs/` (voir [Guide de lecture](#guide-de-lecture)).

---

## Objectif du projet

### Problème traité

On reçoit une capture d'écran prise pendant une partie. On veut répondre automatiquement à deux questions :

1. **Quel type de jeu ?** FPS, MOBA ou RTS (classification à 3 classes).
2. **Solo ou multijoueur ?** (classification binaire).

Une image brute (1920×1080) est trop lourde pour les algorithmes du cours. On la transforme d'abord en **vecteur numérique** : pixels redimensionnés en **32×32** (3 072 valeurs) ou **64×64** (12 288 valeurs), puis on entraîne plusieurs modèles sur ce vecteur.

### Contraintes pédagogiques (syllabus)

| Exigence | Réponse dans le projet |
|----------|------------------------|
| Algorithmes en C++ | `cpp_lib/` — binaires `ml_classif`, `ml_msv`, `ml_pmc`, etc. (CPU + OpenMP) |
| Validation avant dataset réel | 12 **cas de tests** synthétiques (`datasets/cas de tests/`) |
| Dataset gameplay | ~899 exemples vectorisés (`datasets/sujet/brute/vecteurs/32/X_32.npy`) |
| Interface utilisateur | Client PyQt5 — **5 groupes** (`client/interface/fenetre_principale.py`) |
| Architecture client/serveur | API FastAPI (`api/rest/app.py`, `lancer_api.py`) |
| Algorithme de groupe | k-NN maison (`cpp_lib/src/algorithme_personnalise.cpp`) |

### Deux cibles indépendantes

- **Genre** : modèles dans `cpp-python/resultats/genre/`
- **Mode** : modèles dans `cpp-python/resultats/mode/`

Chaque algorithme est entraîné **deux fois** (une fois par cible). Les **meilleurs hyperparamètres sont distincts** genre vs mode (`docs/metriques/registre/meilleurs_hyperparametres.json`).

---

## Architecture globale

Le projet est organisé en **couches** qui communiquent par fichiers et appels Python :

```text
┌──────────────────────────────────────────────────────────────────────────┐
│                         UTILISATEUR / JURY                               │
└─────────────────────────────┬────────────────────────────────────────────┘
                              │
          ┌───────────────────┴───────────────────┐
          ▼                                       ▼
┌─────────────────────┐                 ┌─────────────────────┐
│  client/main.py     │                 │  lancer_api.py      │
│  (PyQt5 — bureau)   │                 │  (FastAPI — HTTP)   │
└──────────┬──────────┘                 └──────────┬──────────┘
           │                                       │
           └───────────────────┬───────────────────┘
                               ▼
                ┌──────────────────────────────┐
                │         api/                 │
                │  services/  cpp/  images/    │
                │  donnees/   rest/            │
                └──────────────┬───────────────┘
                               │
         ┌─────────────────────┼─────────────────────┐
         ▼                     ▼                     ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────┐
│ datasets/       │  │ cpp_lib/build/  │  │ cpp-python/         │
│ .npy, CSV,      │  │ ml_classif      │  │ resultats/*.csv     │
│ chemins_jeux.txt│  │ ml_runner…      │  │ graphiques/, outils/│
└─────────────────┘  └─────────────────┘  └─────────────────────┘
```

### Principe clé : le contrat CSV

Le C++ et Python ne partagent **pas** la mémoire directement (sauf extension Cython optionnelle). L'échange se fait par :

1. **`chemins_jeux.txt`** — fichier texte `cle=fichier.csv` lu par le C++ pour savoir quels CSV charger.
2. **CSV de sortie** — métriques, poids, modèles écrits dans `cpp-python/resultats/`.
3. **Inférence Python** — relit les CSV de poids et calcule la prédiction sans relancer le C++.

Ce choix est volontaire : simple à déboguer, compatible avec le syllabus, et suffisant pour ~900 exemples.

**Orchestration :** pas de dossier `scripts/`. Tout passe par `api.services.*` (entraînement, pilote, cas de tests, meilleurs HP) et les notebooks.

---

## Client UI — 5 groupes

Fenêtre `client/interface/fenetre_principale.py` :

1. **Que classer ?** — genre (FPS/MOBA/RTS) ou mode (solo/multi)
2. **Données** — jeu du projet / importer un dossier / cas de tests + partition **10 % / 80 % / 20 %**
3. **Algorithme** — choix du modèle
4. **Entraîner** — appelle `api.services.meilleurs_hyperparametres.executer_meilleur_profil` (profils **distincts** genre vs mode)
5. **Tester une image** — image au hasard / téléverser / Prédire

Plus de : Brut/Traité, combo résolution, Entraîner tous, Comparer, case « Mode API REST » dans la fenêtre.

---

## Schéma complet du flux de prédiction

```text
  [Utilisateur ouvre une image PNG/JPG]
              │
              ▼
  client/actions.py  →  ouvrir_et_vectoriser()
              │
              ▼
  api/images/vectorisation.py  →  image_vers_vecteur_ml()
              │                    (Pillow : resize 32×32, flatten → 3072 floats)
              ▼
  client/actions.py  →  inferer_sur_image()
              │
              ▼
  api/services/inference.py  →  classifier_vecteur()
              │
              ▼
  api/cpp/inference.py (+ pmc_inference, rbf_inference, knn_inference)
              │                    (lit les CSV de poids dans resultats/genre/)
              ▼
  Prédiction : "FPS" (ou MOBA, RTS) + score de confiance
              │
              ▼
  Affichage dans le journal PyQt5 (client/interface/fenetre_principale.py)
```

L'API REST (`python lancer_api.py`) expose les mêmes opérations HTTP (`POST /predire`, etc.) pour une démo client/serveur **hors** case UI dédiée.

---

## Schéma complet du flux d'entraînement

```text
  [Utilisateur clique « Entraîner »]
              │
              ▼
  fenetre_principale  →  executer_meilleur_profil()
              │
              ▼
  api/services/meilleurs_hyperparametres.py
              │  (registre docs/metriques/registre/meilleurs_hyperparametres.json)
              ▼
  api/services/entrainement.py  →  entrainer_modele()
              │
              ├── synchroniser_dataset_cible()  (NPY → CSV fusion)
              ├── ecrire chemins_jeux.txt
              └── api/cpp/lanceur_binaires.py  →  subprocess ml_pmc.exe …
              │
              ▼
  cpp_lib/tools/ml_pmc.cpp  →  lancer_taches.cpp  (CPU + OpenMP)
              │
              ▼
  cpp-python/resultats/*.csv  (métriques + modèle)
```

---

## Technologies utilisées

| Couche | Technologie | Rôle |
|--------|-------------|------|
| Calcul ML | **C++17 + OpenMP** | Entraînement CPU (g++, Makefile) — pas de GPU |
| Orchestration | **Python 3** | `api.services.*`, pont C++, inférence, notebooks |
| Interface | **PyQt5** | Client bureau (5 groupes) |
| API | **FastAPI + uvicorn** | Routes REST (`lancer_api.py`) |
| Données | **NumPy**, CSV | Vecteurs `.npy`, échange C++ |
| Images | **Pillow** | Redimensionnement, vectorisation |
| Évaluation | **scikit-learn** | Partition 80/20, matrices de confusion |
| Graphiques | **matplotlib** | Courbes de convergence, rapports |
| Optionnel | **Cython** | Pont in-process (`cpp-python/ml_core.pyx`) |

Liste exhaustive des dépendances : [`docs/08_LIBRAIRIES.md`](docs/08_LIBRAIRIES.md).

---

## Organisation du dépôt

| Dossier | Langage | Rôle principal |
|---------|---------|----------------|
| [`algorithmes/`](algorithmes/) | JSON | Config du k-NN personnalisé |
| [`api/`](api/) | Python | Cœur métier : `services/*`, pont C++, REST |
| [`client/`](client/) | Python + PyQt5 | Interface graphique (5 groupes) |
| [`cpp_lib/`](cpp_lib/) | C++ | Algorithmes ML compilés en binaires `ml_*` (OpenMP) |
| [`cpp-python/`](cpp-python/) | Python/Cython | Zone CSV, graphiques, outils cas de tests |
| [`datasets/`](datasets/) | NPY, CSV, PNG | Cas de tests + dataset gameplay |
| [`docs/`](docs/) | Markdown | **Documentation soutenance (01–12)** + métriques |
| [`notebooks/`](notebooks/) | Jupyter | Rapport interactif + démonstration |
| [`rapports/`](rapports/) | — | Livrables finaux (Word, slides) |

Fichiers racine importants :

| Fichier | Rôle |
|---------|------|
| `lancer_api.py` | Démarre FastAPI sur `http://127.0.0.1:8000` |
| `requirements*.txt` | Dépendances Python (commun, API, client, dev) |
| `SyllabusDuProjet.pdf` | Cahier des charges officiel |
| `cpp_lib/compiler_cpp.ps1` | Compilation Windows des binaires (hors notebooks) |

---

## Résumé du fonctionnement

### Phase A — Valider le C++ (cas de tests)

Avant de toucher aux vraies images, on vérifie que chaque algorithme fonctionne sur **12 jeux synthétiques** (XOR, croix, régression 1D/3D…). Via `api.services.cas_de_tests` / `demo_cas_notebook`, ou le binaire `ml_runner.exe` sur `datasets/cas de tests/`.

**Pourquoi ?** Si le C++ échoue sur XOR, inutile d'entraîner sur 899 screenshots.

### Phase B — Dataset gameplay

Les captures sont vectorisées en `.npy`, fusionnées en CSV (`fusion_genre.csv`, `fusion_mode.csv`), partitionnées 80/20. L'entraînement C++ lit ces CSV via `chemins_jeux.txt`.

### Phase C — Utilisation

- **Client** : `python client/main.py` — UI en 5 groupes, entraînement via `executer_meilleur_profil`.
- **API** : `python lancer_api.py` — architecture client/serveur (HTTP).
- **Notebooks** : flags `LANCER_CAS_TESTS`, `LANCER_ENTRAINEMENT_GAMEPLAY`, `LANCER_PILOTE` (`False` = cache ; `True` = recalcul).
- **Inférence** : image au hasard ou téléversée → vectorisation → prédiction.

### Algorithmes implémentés (8)

| Modèle | Binaire C++ | Inférence Python |
|--------|-------------|------------------|
| Classification linéaire | `ml_classif` | `api/cpp/inference.py` |
| Régression linéaire | `ml_regression` | (cas de tests uniquement) |
| MSV (SVM) | `ml_msv` | `api/cpp/inference.py` |
| PMC tanh | `ml_pmc` | `api/cpp/pmc_inference.py` |
| PMC ReLU | `ml_pmc_relu` | `api/cpp/pmc_inference.py` |
| PMC sigmoïde | `ml_pmc_sigm` | `api/cpp/pmc_inference.py` |
| RBF | `ml_rbf` | `api/cpp/rbf_inference.py` |
| k-NN (groupe) | `ml_custom` | `api/cpp/knn_inference.py` |
| Tous d'un coup | `ml_runner` | via `entrainement.py` |

Détail de chaque algorithme : [`docs/07_ALGORITHMES.md`](docs/07_ALGORITHMES.md).

---

## Guide de lecture

La documentation soutenance est découpée en **12 fichiers** (`docs/01` … `docs/12`). Ordre recommandé :

### 1. Commencer ici

| Fichier | Contenu |
|---------|---------|
| **README.md** (ce fichier) | Vue d'ensemble, installation, index |
| [`docs/02_Fonctionnement_global.md`](docs/02_Fonctionnement_global.md) | Du lancement à la prédiction, étape par étape |
| [`docs/12_CHOIX_ARCHITECTURE.md`](docs/12_CHOIX_ARCHITECTURE.md) | Pourquoi C++, Python, FastAPI, CSV, OpenMP, etc. |

### 2. Comprendre l'architecture

| Fichier | Contenu |
|---------|---------|
| [`docs/01_Architecture.md`](docs/01_Architecture.md) | Chaque dossier, chaque fichier important, schémas ASCII |
| [`docs/11_PARCOURS_COMPLETS.md`](docs/11_PARCOURS_COMPLETS.md) | Traces complètes avec chemins réels |

### 3. Approfondir par couche

| Fichier | Contenu |
|---------|---------|
| [`docs/03_CPP.md`](docs/03_CPP.md) | Bibliothèque C++ : classes, binaires, OpenMP |
| [`docs/04_API.md`](docs/04_API.md) | Routes FastAPI, services (`api.services.*`) |
| [`docs/05_CLIENT.md`](docs/05_CLIENT.md) | PyQt5, UI 5 groupes, `executer_meilleur_profil` |
| [`docs/06_DATASETS.md`](docs/06_DATASETS.md) | Structure des données, vectorisation, partition |

### 4. Algorithmes et dépendances

| Fichier | Contenu |
|---------|---------|
| [`docs/07_ALGORITHMES.md`](docs/07_ALGORITHMES.md) | Les 8 modèles + HP genre ≠ mode |
| [`docs/08_LIBRAIRIES.md`](docs/08_LIBRAIRIES.md) | Toutes les bibliothèques et leurs usages |

### 5. Faire évoluer le projet et préparer l'oral

| Fichier | Contenu |
|---------|---------|
| [`docs/09_EVOLUTIONS.md`](docs/09_EVOLUTIONS.md) | Comment ajouter/modifier un algorithme, une route API |
| [`docs/10_FAQ.md`](docs/10_FAQ.md) | Questions/réponses pour la soutenance |

### Notebooks livrables

| Fichier | Contenu |
|---------|---------|
| [`notebooks/Rapport interactif.ipynb`](notebooks/Rapport%20interactif.ipynb) | Rapport interactif syllabus (flags `LANCER_*`) |
| [`notebooks/Démonstration.ipynb`](notebooks/D%C3%A9monstration.ipynb) | Démo cas de tests (cache par défaut) |

---

## Installation et lancement

```powershell
# 1. Environnement virtuel
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-api.txt      # si API REST
pip install -r requirements-client.txt   # si client PyQt5

# 2. Compilation C++ (obligatoire avant entraînement ; hors notebooks)
.\cpp_lib\compiler_cpp.ps1

# 3. Client graphique
python client/main.py

# 4. API REST (optionnel — démo client/serveur)
python lancer_api.py

# 5. Cas de tests (12 jeux synthétiques) — ou via le client / notebooks
#    api.services.cas_de_tests / demo_cas_notebook
```

---

## Points d'entrée du projet

| Commande / module | Action |
|-------------------|--------|
| `python client/main.py` | Interface graphique (5 groupes) |
| `python lancer_api.py` | Serveur FastAPI port 8000 |
| `api.services.entrainement.entrainer_modele` / `entrainer_tous` | Entraînement gameplay |
| `api.services.meilleurs_hyperparametres.executer_meilleur_profil` | Entraînement UI (HP genre ≠ mode) |
| `api.services.pilot_gameplay.charger_comparatif` / `executer_pilot_complet` | Pilote 10 % (JSON dual-path) |
| `api.services.cas_de_tests` / `demo_cas_notebook` | 12 cas synthétiques |
| `notebooks/Rapport interactif.ipynb` | Rapport interactif |
| `notebooks/Démonstration.ipynb` | Démonstration cas de tests |

---

## Pour la soutenance

1. Lire [`docs/02_Fonctionnement_global.md`](docs/02_Fonctionnement_global.md) pour le fil conducteur.
2. Parcourir [`docs/10_FAQ.md`](docs/10_FAQ.md).
3. Savoir tracer une prédiction : [`docs/11_PARCOURS_COMPLETS.md`](docs/11_PARCOURS_COMPLETS.md).
4. Savoir ajouter un algorithme : [`docs/09_EVOLUTIONS.md`](docs/09_EVOLUTIONS.md).
5. Justifier les choix : [`docs/12_CHOIX_ARCHITECTURE.md`](docs/12_CHOIX_ARCHITECTURE.md).

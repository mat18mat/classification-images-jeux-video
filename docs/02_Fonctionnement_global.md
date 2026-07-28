# Fonctionnement global — Du lancement à la prédiction

**Projet annuel 3 — Big Data & Machine Learning**  
**Groupe :** Mathis De Castro, Rayane Belkassi, Axel Josse

Ce document explique **pas à pas** ce qui se passe dans le projet, depuis le lancement de l'application jusqu'à l'obtention d'une prédiction sur une capture d'écran. Deux flux principaux sont décrits : **l'entraînement** et **l'inférence**.

**Alignement code actuel :** UI client en **5 groupes** ; bouton Entraîner → `executer_meilleur_profil` (HP **genre ≠ mode**) ; pas de dossier `scripts/` ; C++ **CPU + OpenMP** ; notebooks avec flags `LANCER_CAS_TESTS`, `LANCER_ENTRAINEMENT_GAMEPLAY`, `LANCER_PILOTE`. L'API REST existe via `lancer_api.py`, **sans case** dans la fenêtre.

---

## Table des matières

1. [Vue d'ensemble des flux](#1-vue-densemble-des-flux)
2. [Initialisation au démarrage](#2-initialisation-au-démarrage)
3. [Chargement du dataset](#3-chargement-du-dataset)
4. [Préparation des données pour le C++](#4-préparation-des-données-pour-le-c)
5. [Flux d'entraînement](#5-flux-dentraînement)
6. [Flux d'inférence](#6-flux-dinférence)
7. [Flux des cas de tests](#7-flux-des-cas-de-tests)
8. [Mode client local vs API REST](#8-mode-client-local-vs-api-rest)
9. [Chronologie complète (exemple concret)](#9-chronologie-complète-exemple-concret)

---

## 1. Vue d'ensemble des flux

### 1.1 Les trois grandes opérations

```
┌─────────────────────────────────────────────────────────────────┐
│                    OPÉRATIONS UTILISATEUR                       │
├─────────────────┬─────────────────────┬─────────────────────────┤
│   CHARGER       │    ENTRAÎNER        │    INFÉRER              │
│   dataset       │    modèles C++      │    sur une image        │
└────────┬────────┴──────────┬──────────┴──────────┬──────────────┘
         │                   │                     │
         ▼                   ▼                     ▼
   api/services/       api/services/         api/cpp/
   dataset.py          entrainement.py       inference.py
         │                   │                     │
         ▼                   ▼                     ▼
   NPY + CSV fusion    cpp_lib/build/ml_*    Lecture CSV modèle
```

### 1.2 Diagramme Mermaid — architecture runtime

```mermaid
flowchart TB
    subgraph demarrage [Démarrage]
        A[python client/main.py] --> B[QApplication]
        B --> C[FenetrePrincipale]
        C --> D[ClientMl resolution=32]
    end

    subgraph chargement [Chargement dataset]
        E[Bouton Charger] --> F[charger_dataset_depuis_chemin]
        F --> G{sujet/brute?}
        G -->|oui| H[synchroniser_dataset_cible]
        H --> I[assurer_partition 80/20]
        I --> J[synchroniser_fusions]
        J --> K[assurer_chemins_gameplay]
    end

    subgraph entrainement [Entraînement]
        L[Bouton Entraîner] --> M[executer_meilleur_profil]
        M --> M2[entrainer_modele]
        M2 --> N[_preparer_dossier_pour_cpp]
        N --> O[entrainer_algorithme]
        O --> P{ml_core dispo?}
        P -->|linéaire/MSV| Q[entrainer_via_ml_core]
        P -->|non| R[subprocess ml_classif.exe OpenMP]
        R --> S[CSV dans resultats/]
        S --> T[archiver_rapport_entrainement]
    end

    subgraph inference [Inférence]
        U[Ouvrir image] --> V[image_vers_vecteur_ml]
        V --> W[classifier_vecteur]
        W --> X{Type modèle}
        X -->|lineaire| Y[predire_un_contre_tous]
        X -->|pmc| Z[predire_pmc_simple]
        X -->|knn| AA[predire_knn_simple]
        Y --> AB[PredictionImage]
        Z --> AB
        AA --> AB
    end

    demarrage --> chargement
    chargement --> entrainement
    entrainement --> inference
```

---

## 2. Initialisation au démarrage

### 2.1 Client PyQt5

**Commande :** `python client/main.py`

**Étapes internes :**

```
Étape 1 — sys.path
──────────────────
client/main.py ajoute à sys.path :
  • RACINE_PROJET (dossier contenant api/, client/, cpp_lib/)
  • DOSSIER_CLIENT

Étape 2 — QApplication
──────────────────────
Création de l'application Qt (gestionnaire d'événements GUI).

Étape 3 — FenetrePrincipale.__init__()
──────────────────────────────────────
  • Instancie ClientMl()
  • Construit l'interface (_construire_ui) — **5 groupes** :
      1. Que classer ? (genre / mode)
      2. Données (jeu projet / importer / cas de tests + partition 10%/80%/20%)
      3. Algorithme
      4. Entraîner → executer_meilleur_profil (HP genre ≠ mode)
      5. Tester une image (hasard / téléverser / Prédire)
  • Connecte les signaux (_connecter_signaux)
  • Remplit combo_modele avec libelles_pour_client()
  • Charge par défaut le jeu du projet (silencieux)

Étape 4 — Affichage
───────────────────
fenetre.show() → boucle événementielle app.exec_()
```

**ASCII — état initial du client :**

```
┌─────────────────────────────────────────────┐
│  Client ML — Gameplay                  [_][□][X]│
├─────────────────────────────────────────────┤
│  1. Que classer ?                           │
│     [Type de jeu (FPS/MOBA/RTS) ▼]          │
│  2. Données                                 │
│     [Jeu du projet ▼]  partition [20 % ▼]   │
│  3. Algorithme                              │
│     [Classification linéaire ▼]             │
│  4. Entraîner  [Entraîner]                  │
│  5. Tester une image                        │
│     [Hasard] [Téléverser] [Prédire]         │
├─────────────────────────────────────────────┤
│  Onglets : Résultats | Métriques | Journal  │
└─────────────────────────────────────────────┘

État ClientMl :
  dossier_jeu = datasets/sujet/brute (si chargement auto OK)
  cible = "genre"
  (pas de case Mode API REST, pas de combo résolution)
```
### 2.2 API REST FastAPI

**Commande :** `python lancer_api.py`

**Étapes internes :**

```
Étape 1 — sys.path
──────────────────
lancer_api.py ajoute la racine projet à sys.path.

Étape 2 — uvicorn
─────────────────
uvicorn.run("api.rest.app:app", host="127.0.0.1", port=8000)

Étape 3 — Startup event
───────────────────────
@app.on_event("startup") → _demarrage()
  → reinitialiser_etat_serveur()
  → EtatServeur : charge=False, dossier_jeu=None

Étape 4 — Serveur prêt
──────────────────────
GET http://127.0.0.1:8000/health → {"message": "ok"}
```

### 2.3 Prérequis C++ (avant toute utilisation)

Les binaires doivent exister dans `cpp_lib/build/` :

```powershell
.\cpp_lib\compiler_cpp.ps1
# Compilation CPU + OpenMP — hors notebooks
```

Vérification :

```powershell
.\cpp_lib\build\ml_runner.exe
# ou depuis Python :
# binaires_disponibles() → liste des ml_* présents
```

**ASCII — prérequis système :**

```
Prérequis
├── Python 3.x + venv
│   ├── requirements.txt (numpy, sklearn, matplotlib…)
│   ├── requirements-api.txt (fastapi, uvicorn)
│   └── requirements-client.txt (PyQt5, httpx)
├── Compilateur C++ (g++ via MSYS2 sur Windows) + OpenMP
│   └── cpp_lib/build/ml_*.exe (9 binaires) — pas de GPU
└── Données (optionnel au démarrage)
    ├── datasets/cas de tests/ (12 CSV — toujours présents)
    └── datasets/sujet/brute/vecteurs/32/X_32.npy (~899 ex.)
```

**Notebooks :** `Rapport interactif.ipynb` et `Démonstration.ipynb` — flags `LANCER_CAS_TESTS`, `LANCER_ENTRAINEMENT_GAMEPLAY`, `LANCER_PILOTE` (`False` = cache ; `True` = recalcul).
---

## 3. Chargement du dataset

### 3.1 Déclenchement

Dans le client (groupe **2. Données**), l'utilisateur choisit la source :

- **Jeu du projet** → `datasets/sujet/brute/`
- **Importer un dossier…** → dialogue de sélection
- **Cas de tests du cours** → `datasets/cas de tests/`

```
FenetrePrincipale._appliquer_source_projet() / _recharger_donnees()
  → actions.charger_dataset(client, chemin, …)
  → api.services.chargement.charger_dataset_depuis_chemin()
```

La partition **10 % / 80 % / 20 %** est choisie dans le même groupe (`combo_partition`) et utilisée à l'entraînement.

### 3.2 Routage selon la source

```
charger_dataset_depuis_chemin(chemin, …)
         │
         ├── Cas de tests ──► assurer_chemins_cas_tests()
         │                    dossier = datasets/cas de tests/
         │
         ├── Jeu projet / dossier importé ──► synchroniser_dataset_cible()
         │                                     (pipeline gameplay : NPY sous datasets/…)
         │
         └── (chemins datasets/sujet/brute/vecteurs/… — plus de scripts/importer_*.py)
```
### 3.3 Pipeline gameplay (cas le plus fréquent)

**Fonction centrale :** `api/services/dataset.py` → `synchroniser_dataset_cible(dossier, cible="genre")`

```
Étape 1 — Validation
────────────────────
jeu_brute_valide(dossier) ?
  → vérifie présence de vecteurs/ ou fusion_*.csv

Étape 2 — Résolution
────────────────────
lire_resolution_active() → 32 ou 64
charger_matrices_resolution(dossier, resolution)
  → charge X_32.npy (899, 3072), y_genre_32.npy, y_mode_32.npy
  → normalise pixels : valeur / 255.0 → [0, 1]
publier_fichiers_canoniques()
  → copie X_32.npy → X.npy (compatibilité pipeline)

Étape 3 — Partition train/test
──────────────────────────────
assurer_partition(dossier, y, resolution)
  → séparation stratifiée 80/20
  → écrit indices_train.npy (~719 indices)
  → écrit indices_test.npy (~180 indices)

Étape 4 — CSV fusion pour C++
─────────────────────────────
synchroniser_fusions(dossier, cible, indices_train)
  → encoder_cibles(y, cible)
     • genre : one-hot ±1 sur 3 classes (FPS, MOBA, RTS)
     • mode  : binaire ±1 (solo, multijoueur)
  → ecrire_fusion_csv() → fusion_genre.csv ou fusion_mode.csv
  → SEULS les indices train sont inclus (pas de fuite test→train)

Étape 5 — Contrat chemins_jeux.txt
──────────────────────────────────
assurer_chemins_gameplay(dossier, cible)
  → écrit chemins_jeux.txt :
     classification_binaire=fusion_genre.csv
     regression_diabetes=fusion_genre.csv
     rbf_regression=fusion_genre.csv
     pmc_tanh_iris_2d=fusion_genre.csv
     algorithme_personnalise=fusion_genre.csv

Étape 6 — Mise à jour état client
─────────────────────────────────
client.etat.dossier_jeu = dossier
client.etat.dataset = "Brut (sujet/brute)"
client.etat.cible = "genre"
→ Journal UI : "Dataset chargé : 899 échantillons, partition 80/20."
```

### 3.4 Diagramme Mermaid — chargement

```mermaid
sequenceDiagram
    participant UI as FenetrePrincipale
    participant ACT as actions.charger_dataset
    participant CHG as chargement.py
    participant DS as dataset.py
    participant RES as resolution_gameplay.py
    participant PART as partition_jeu.py
    participant CSV as csv_fusion.py
    participant CJ as chemins_jeux.py

    UI->>ACT: _charger(chemin)
    ACT->>CHG: charger_dataset_depuis_chemin()
    CHG->>DS: synchroniser_dataset_cible()
    DS->>RES: charger_matrices_resolution()
    RES-->>DS: X, y_genre, y_mode
    DS->>PART: assurer_partition()
    PART-->>DS: indices_train, indices_test
    DS->>CSV: synchroniser_fusions()
    CSV-->>DS: fusion_genre.csv
    DS->>CJ: assurer_chemins_gameplay()
    CJ-->>DS: chemins_jeux.txt
    DS-->>CHG: ResultatChargement(ok=True)
    CHG-->>ACT: dossier_jeu, cible
    ACT-->>UI: message succès
```

---

## 4. Préparation des données pour le C++

Avant chaque entraînement, le dossier jeu doit contenir exactement ce que le C++ attend.

### 4.1 Contrat fichiers

```
datasets/sujet/brute/
├── chemins_jeux.txt          ← lu par utilitaires_csv.cpp
├── fusion_genre.csv          ← features + labels encodés ±1
├── fusion_mode.csv           ← idem pour mode
├── X.npy                     ← copie canonique de X_32.npy
├── indices_train.npy         ← indices utilisés pour fusion CSV
└── .resolution_active        ← "32" ou "64"
```

### 4.2 Format CSV fusion

Exemple simplifié pour le genre (3 classes, encodage ±1) :

```
f0,f1,f2,...,f3071,y_fps,y_moba,y_rts
0.12,0.45,...,0.03, 1,-1,-1
0.88,0.02,...,0.91,-1, 1,-1
...
```

- Colonnes `f0` à `f3071` : features du vecteur 32×32×3
- Colonnes `y_*` : encodage one-hot ±1 (une classe à +1, les autres à -1)

### 4.3 Fonction `_preparer_dossier_pour_cpp`

Appelée par `entrainer_modele()` avant le subprocess :

```python
# api/services/entrainement.py (logique)
def _preparer_dossier_pour_cpp(dossier_jeu, cible):
    assurer_partition(dossier_jeu, ...)      # recharge indices si besoin
    synchroniser_fusions(dossier_jeu, cible) # regénère fusion CSV (train only)
    assurer_chemins_gameplay(dossier_jeu, cible)  # met à jour chemins_jeux.txt
```

---

## 5. Flux d'entraînement

### 5.1 Entraînement via le meilleur profil (UI)

**Déclenchement :** bouton **« Entraîner »** (groupe 4) avec un modèle sélectionné et une partition (groupe 2).

```
Thread UI (Travailleur)
  → actions.executer_meilleur_profil(client, libelle_modele, partition, cible=…)
  → api.services.meilleurs_hyperparametres.executer_meilleur_profil(...)
       • lit docs/metriques/registre/meilleurs_hyperparametres.json
       • profils DISTINCTS pour genre vs mode (HP genre ≠ mode)
  → api/services/entrainement.entrainer_modele(algo, dossier_jeu, cible)
```

> Il n'y a **plus** de boutons « Entraîner tous » ni « Comparer » dans la fenêtre. `entrainer_tous` reste disponible comme service (`api.services.entrainement`), hors UI principale.

**Séquence détaillée :**
```
┌──────────────────────────────────────────────────────────────────┐
│ 1. VÉRIFICATIONS                                                 │
│    • dossier_jeu non None                                        │
│    • binaire ml_* existe (binaires_disponibles)                  │
├──────────────────────────────────────────────────────────────────┤
│ 2. PRÉPARATION (_preparer_dossier_pour_cpp)                       │
│    • assurer_partition()                                         │
│    • synchroniser_fusions(cible, indices_train)                  │
│    • assurer_chemins_gameplay(cible)                             │
├──────────────────────────────────────────────────────────────────┤
│ 3. LANCEMENT C++ (entrainer_algorithme)                          │
│    │                                                             │
│    ├─► Tentative ml_core (optionnel)                             │
│    │   entrainer_via_ml_core() — linéaire et MSV uniquement      │
│    │   Si échec ou indisponible → subprocess                     │
│    │                                                             │
│    └─► subprocess                                                │
│        executer_binaire("ml_classif", dossier_jeu)               │
│        → cpp_lib/build/ml_classif.exe datasets/sujet/brute       │
├──────────────────────────────────────────────────────────────────┤
│ 4. EXÉCUTION C++ (ml_classif.cpp)                                │
│    • resoudre_chemin_csv(dossier, "classification_binaire")      │
│      → lit chemins_jeux.txt → fusion_genre.csv                     │
│    • lit CSV, entraîne perceptron linéaire SGD                   │
│    • écrit dans cpp-python/resultats/ :                          │
│      - classification_lineaire_poids.csv                         │
│      - classification_lineaire_courbe.csv                          │
│      - classification_lineaire_metrics.csv                         │
│      - classification_lineaire_parametres.csv                      │
├──────────────────────────────────────────────────────────────────┤
│ 5. POST-TRAITEMENT PYTHON                                        │
│    • _promouvoir_resultats_cible()                               │
│      → copie vers cpp-python/resultats/genre/                    │
│    • archiver_rapport_entrainement()                             │
│      → PNG courbe dans cpp-python/rapports/                      │
│    • archiver_run_gameplay() [si gameplay]                       │
│      → datasets/sujet/runs/<id>/                                 │
├──────────────────────────────────────────────────────────────────┤
│ 6. RETOUR UI                                                     │
│    • ResultatEntrainement(message, rapports, execution)          │
│    • _rafraichir_graphiques_rapports()                           │
│    • Affichage métriques dans zone_metriques                     │
└──────────────────────────────────────────────────────────────────┘
```

### 5.2 Entraînement de tous les modèles (service, hors UI)

Disponible via `api.services.entrainement.entrainer_tous` (et éventuellement REST `POST /entrainer/tous`), **pas** via un bouton client.

```
entrainer_tous(dossier_jeu, cible)
  → entrainer_tous_binaires(dossier_jeu)
  → executer_binaire("ml_runner", dossier_jeu)
```

**Dans le C++ (`lancer_taches.cpp` → `executer_toutes_les_taches`) :**
```
executer_toutes_les_taches(dossier_jeu)
  │
  ├── demo_classification_lineaire()  → classification_lineaire_*.csv
  ├── demo_msv()                      → msv_*.csv
  ├── demo_regression_lineaire()      → regression_lineaire_*.csv
  ├── demo_rbf()                      → rbf_*.csv
  ├── demo_algorithme_personnalise()  → algorithme_personnalise_*.csv
  ├── executer_binaire_local("ml_pmc")      → pmc_tanh_*.csv
  ├── executer_binaire_local("ml_pmc_relu") → pmc_relu_*.csv
  └── executer_binaire_local("ml_pmc_sigm") → pmc_sigm_*.csv
```

> **Note pédagogique :** les PMC sont relancés en sous-processus car chaque variante d'activation (tanh, ReLU, sigmoïde) est compilée dans un binaire séparé.

### 5.3 Diagramme Mermaid — entraînement

```mermaid
sequenceDiagram
    participant UI as Client PyQt5
    participant ENT as entrainement.py
    participant LB as lanceur_binaires.py
    participant CPP as ml_classif.exe
    participant RES as cpp-python/resultats/
    participant RAP as rapport_entrainement.py

    UI->>ENT: executer_meilleur_profil → entrainer_modele(algo, dossier, cible)
    ENT->>ENT: _preparer_dossier_pour_cpp()
    ENT->>LB: entrainer_algorithme(algo, dossier)
    LB->>LB: entrainer_via_ml_core()? (optionnel)
    LB->>CPP: subprocess ml_classif.exe dossier
    CPP->>CPP: lit chemins_jeux.txt + fusion_genre.csv
    CPP->>CPP: entrainer_classification_lineaire()
    CPP->>RES: écrit *_poids.csv, *_metrics.csv…
    CPP-->>LB: code_retour=0
    LB-->>ENT: ResultatExecution
    ENT->>ENT: _promouvoir_resultats_cible()
    ENT->>RAP: archiver_rapport_entrainement()
    RAP-->>ENT: RapportEntrainement
    ENT-->>UI: ResultatEntrainement
```

### 5.4 Adaptations gameplay (899 échantillons)

Le C++ détecte les jeux « haute dimension, peu d'exemples » via `est_gameplay_hd_petit()` :

```
nb_features >= 512  ET  nb_exemples <= 200
→ vecteurs 32×32 (3072 dim) avec ~899 ex. → vrai
→ applique GameplayCycleTuning (gameplay_cycle_tuning.hpp)
  • réduit neurones PMC (facteur 0.75)
  • réduit nb essais PMC (facteur 0.25)
  • limite kMax pas (facteur 0.2)
  • ajuste lambda L2, sigma RBF, etc.
```

---

## 6. Flux d'inférence

### 6.1 Prérequis

1. Un modèle **entraîné** : fichiers CSV dans `cpp-python/resultats/genre/` (ou `mode/`)
2. Une **image** ou un **vecteur** de la bonne dimension (3072 pour 32×32)

### 6.2 Inférence sur une image — pas à pas

**Déclenchement :** ouvrir une image (groupe 5 : Hasard / Téléverser) puis cliquer **« Prédire »**.

```
Étape 1 — Vectorisation
───────────────────────
actions.inferer_sur_image(client, libelle_modele, chemin_image)
  → client.classifier_fichier(chemin, libelle)
  → api/cpp/inference.classifier_fichier_image()

  Sous-étape vectorisation :
  image_vers_vecteur_ml(chemin, resolution=32)
    → vectorisation_sujet.image_vers_vecteur_sujet()
      → redimensionner_image_sujet()  [script sujet, padding N×N]
      → flatten RGB, division par 255
    → vecteur shape (3072,)

Étape 2 — Résolution algorithme
───────────────────────────────
depuis_libelle_client("Classification linéaire")
  → AlgorithmeMl(type_inférence="lineaire", prefixe="classification_lineaire")

Étape 3 — Chargement modèle
───────────────────────────
chemin_poids(algo, cible="genre")
  → cpp-python/resultats/genre/classification_lineaire_poids.csv
  (ou _ovr_poids.csv si multi-classes)

Étape 4 — Prédiction selon type
───────────────────────────────
classifier_vecteur(vecteur, libelle, cible)
  │
  ├── type_inférence == "lineaire" ou "msv"
  │     → predire_un_contre_tous(vecteur, poids, classes)
  │       Vote OVR : argmax des scores binaires
  │
  ├── type_inférence == "pmc"
  │     → predire_pmc_simple(vecteur, chemin_modele)
  │       Rejoue le forward pass NaiveMLP en Python
  │
  ├── type_inférence == "rbf"
  │     → predire_rbf_simple(vecteur, chemin_modele)
  │
  └── type_inférence == "knn"
        → predire_knn_simple(vecteur, chemin_modele)
          Vote majoritaire sur k voisins

Étape 5 — Résultat
──────────────────
PredictionImage(
  modele="Classification linéaire",
  cible="genre",
  classe_id=1,
  classe_nom="MOBA",
  scores={"FPS": -0.3, "MOBA": 0.8, "RTS": -0.1},
  dimension_entree=3072
)

Étape 6 — Affichage UI
──────────────────────
_journal("Prédiction : MOBA (genre)")
```

### 6.3 Diagramme ASCII — inférence

```
  capture.png
       │
       ▼
┌──────────────────┐
│ redimensionner   │  datasets/sujet/scripts_image_vers_vecteurs/
│ _image_sujet()   │  redimensionner_image.py
└────────┬─────────┘
         │ 32×32×3 = 3072 floats [0,1]
         ▼
┌──────────────────┐
│ classifier_      │
│ vecteur()        │
└────────┬─────────┘
         │
    ┌────┴────┬─────────┬─────────┐
    ▼         ▼         ▼         ▼
 lineaire    pmc       rbf       knn
 (OVR)    (NaiveMLP) (centres) (voisins)
    │         │         │         │
    └────┬────┴─────────┴─────────┘
         ▼
   PredictionImage
   classe_nom = "MOBA"
```

### 6.4 Diagramme Mermaid — inférence

```mermaid
flowchart LR
    IMG[Image PNG/JPG] --> VEC[image_vers_vecteur_ml]
    VEC --> V[vecteur 3072D]
    V --> INF[classifier_vecteur]
    INF --> T{type_inférence?}
    T -->|lineaire/msv| OVR[predire_un_contre_tous]
    T -->|pmc| PMC[predire_pmc_simple]
    T -->|rbf| RBF[predire_rbf_simple]
    T -->|knn| KNN[predire_knn_simple]
    OVR --> PRED[PredictionImage]
    PMC --> PRED
    RBF --> PRED
    KNN --> PRED
    PRED --> UI[Affichage client]
```

### 6.5 Comparaison multi-modèles (hors UI principale)

La fenêtre n'expose plus le bouton **« Comparer »**. Une boucle multi-modèles peut encore exister côté `actions.comparer_modeles_sur_image` / services, mais le flux utilisateur standard est : **une image → Prédire** (groupe 5) avec l'algorithme choisi.

```
# Capacité technique (non exposée comme bouton UI)
actions.comparer_modeles_sur_image(client, chemin)
  → pour chaque algo adapté : inferer_sur_image()
```

---

## 7. Flux des cas de tests

Avant le dataset réel, on valide le C++ sur 12 jeux synthétiques.

### 7.1 Déclenchement

Dans le client : groupe **Données** → « Cas de tests du cours », puis **Entraîner** (lance la batterie). Ou depuis les notebooks avec `LANCER_CAS_TESTS = True` / `demo_cas_notebook`.

```
actions.lancer_tous_cas_de_tests(client)
  → executer_tous_cas_de_tests()
```

### 7.2 Séquence

```
Pour chaque cas dans CAS_DE_TESTS (cpp-python/outils/lancer_cas_de_tests.py) :
  1. ecrire_chemins_jeux(datasets/cas de tests/, chemins_pour_cas(cas))
     → pointe vers le CSV synthétique du cas (ex. cl_synth_xor_cpp.csv)
  2. vider_dossier_resultats()
  3. executer_binaire("ml_runner", datasets/cas de tests/)
  4. lire_metriques() pour chaque algorithme
  5. generer_graphiques_cas() → PNG frontières de décision
  6. Agrège dans index_cas_de_tests.json
```

### 7.3 Diagramme

```mermaid
flowchart TB
    START[Cas de tests] --> C1[Cas 1: cl_synth_simple]
    C1 --> RUN[ml_runner.exe]
    RUN --> MET[lire_metriques]
    MET --> GFX[generer_graphiques_cas]
    GFX --> C2[Cas 2: cl_synth_xor]
    C2 --> RUN
    RUN --> INDEX[index_cas_de_tests.json]
```

---

## 8. Mode client local vs API REST

### 8.1 Mode local (UI actuelle)

```
ClientMl ──import direct──► api.services.*
                           api.cpp.*

Le client PyQt5 utilise uniquement ClientMl.
Avantages : pas de serveur à lancer, flux 5 groupes direct.
```

### 8.2 API REST (capacité technique, hors case UI)

L'API existe toujours : `python lancer_api.py` démarre FastAPI sur `127.0.0.1:8000`.  
**Il n'y a plus de case « Utiliser l'API REST »** dans `FenetrePrincipale`.  
`ClientApiHttp` reste dans `facade_api.py` pour une démo client/serveur manuelle ou des appels HTTP.

```
ClientApiHttp ──HTTP──► FastAPI (127.0.0.1:8000) ──► api.services.*

Mapping des opérations :
  charger_dataset  → POST /dataset/charger
  entrainer        → POST /entrainer
  entrainer_tous   → POST /entrainer/tous
  vectoriser       → POST /images/vectoriser
  classifier       → POST /predire
  cas_de_tests     → POST /cas-de-tests/executer
```

### 8.3 Diagramme comparaison modes

```
                    ┌─────────────────┐
                    │ FenetrePrincipale│
                    │  (5 groupes)     │
                    └────────┬────────┘
                             │ ClientMl uniquement
                             ▼
                    ┌────────────────┐
                    │   ClientMl     │
                    │   (local)      │
                    └───────┬────────┘
                            │ import
                            ▼
                    ┌──────────────────────────────────────────┐
                    │              api/services/*               │
                    │              api/cpp/*                    │
                    └──────────────────────────────────────────┘

(Optionnel, hors UI) ClientApiHttp ──HTTP──► lancer_api.py / FastAPI
```

---

## 9. Chronologie complète (exemple concret)

Scénario : un étudiant veut entraîner un PMC tanh sur le genre et prédire sur une capture MOBA.

### Phase 0 — Installation (une fois)

| # | Action | Commande / fichier |
|---|--------|-------------------|
| 0.1 | Créer venv | `python -m venv .venv` |
| 0.2 | Installer deps | `pip install -r requirements.txt -r requirements-client.txt` |
| 0.3 | Compiler C++ (OpenMP) | `.\cpp_lib\compiler_cpp.ps1` |
| 0.4 | Vérifier binaires | `dir cpp_lib\build\ml_*.exe` |

### Phase 1 — Validation C++ (cas de tests)

| # | Action | Résultat attendu |
|---|--------|------------------|
| 1.1 | Lancer client | `python client/main.py` |
| 1.2 | Groupe Données → Cas de tests, puis Entraîner | `executer_tous_cas_de_tests` / ml_runner |
| 1.3 | Consulter journal | Métriques par algorithme, graphiques PNG |

*(Ou notebooks avec `LANCER_CAS_TESTS = True`.)*

### Phase 2 — Dataset gameplay

| # | Action | Fichiers produits |
|---|--------|-------------------|
| 2.1 | Placer X_32.npy | `datasets/sujet/brute/vecteurs/32/` |
| 2.2 | Groupe Données → Jeu du projet (+ partition) | fusion_*.csv, chemins_jeux.txt, indices_*.npy |
| 2.3 | Vérifier journal / statut | « 899 échantillons… » |

### Phase 3 — Entraînement

| # | Action | Fichiers produits |
|---|--------|-------------------|
| 3.1 | Groupe 1 : Type de jeu ; Groupe 3 : PMC tanh | — |
| 3.2 | Groupe 4 : Entraîner | `executer_meilleur_profil` (HP genre ≠ mode) → pmc_tanh_*.csv |
| 3.3 | Consulter onglet Métriques | accuracy, loss, profil appliqué |

### Phase 4 — Inférence

| # | Action | Résultat |
|---|--------|----------|
| 4.1 | Groupe 5 : Hasard ou Téléverser | Aperçu image |
| 4.2 | Prédire | « Prédiction : MOBA (genre) » |

### Timeline ASCII

```
T0 ──── Installation + compilation C++ (OpenMP)
         │
T1 ──── Cas de tests (client ou notebook)
         │
T2 ──── X_32.npy sous datasets/sujet/brute/vecteurs/32/
         │
T3 ──── Chargement dataset (groupe Données)
         │
T4 ──── Entraîner → executer_meilleur_profil (HP genre ≠ mode)
         │
T5 ──── Prédire (groupe 5)
```

---

## Annexe — Où trouver quoi en cas de problème

| Symptôme | Fichier à inspecter |
|----------|---------------------|
| « Binaire absent » | `cpp_lib/build/`, relancer `compiler_cpp.ps1` |
| « Aucun dataset chargé » | Groupe Données → Jeu du projet / Recharger |
| « Modèle non entraîné » | Vérifier `cpp-python/resultats/genre/*_modele.csv` |
| Dimension vecteur incorrecte | Vecteurs sous `datasets/sujet/brute/vecteurs/32/` (résolution active) |
| CSV fusion vide / X_32.npy absent | Placer les NPY sous `datasets/sujet/brute/vecteurs/32/` (plus de `scripts/importer_*.py`) |
| Entraînement long PMC | Normal sur CPU + OpenMP ; timeout HTTP = 1800 s si API |

Pour le détail C++ : `docs/03_CPP.md`.  
Pour le détail API REST : `docs/04_API.md`.  
Pour le client (5 groupes) : `docs/05_CLIENT.md`.

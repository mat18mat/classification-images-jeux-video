# 09 — Guide des évolutions du projet

**Groupe :** Mathis De Castro, Rayane Belkassi, Axel Josse  
**Niveau :** étudiant — PA 3 Big Data & Machine Learning  
**Objectif :** savoir **où modifier le code** pour ajouter, remplacer ou ajuster un algorithme, des hyperparamètres, une route API ou l'intégration client — et comprendre **les conséquences** de chaque changement.

> Ce document ne traite **pas** de la préparation ou du remplacement des fichiers de données (`.npy`, images, fusions CSV). Il se concentre sur le **code applicatif** et le **contrat C++ ↔ Python**.

**Alignement code actuel :** UI client en **5 groupes** ; Entraîner → `executer_meilleur_profil` ; profils **HP distincts genre ≠ mode** (`docs/metriques/registre/meilleurs_hyperparametres.json`) ; pas de dossier `scripts/` (tout via `api.services.*`) ; dossier `tests/` **non livré** comme obligatoire.

---

## Table des matières

1. [Vue d'ensemble des points d'extension](#1-vue-densemble-des-points-dextension)
2. [Ajouter un nouvel algorithme](#2-ajouter-un-nouvel-algorithme)
3. [Remplacer ou modifier un algorithme existant](#3-remplacer-ou-modifier-un-algorithme-existant)
4. [Modifier les hyperparamètres (`gameplay_cycle_tuning.hpp`)](#4-modifier-les-hyperparamètres-gameplay_cycle_tuninghpp)
5. [Ajouter une route API REST](#5-ajouter-une-route-api-rest)
6. [Intégrer côté client PyQt5](#6-intégrer-côté-client-pyqt5)
7. [Checklist après toute évolution](#7-checklist-après-toute-évolution)
8. [Erreurs fréquentes et symptômes](#8-erreurs-fréquentes-et-symptômes)

---

## 1. Vue d'ensemble des points d'extension

Le projet suit une chaîne en couches. Chaque évolution doit rester **cohérente** sur toute la chaîne :

```text
cpp_lib/src/*.cpp          ← logique d'entraînement (C++, CPU + OpenMP)
        ↓ CSV (poids, métriques, modèle)
api/modeles.py             ← registre Enum (identifiant ↔ binaire ↔ CSV)
api/registre_algorithmes.py← façade pour client / API
api/services/meilleurs_hyperparametres.py ← profils HP genre ≠ mode (UI Entraîner)
api/cpp/inference.py       ← prédiction image (Python, lit les CSV)
api/rest/app.py            ← routes HTTP (optionnel, hors case UI)
client/facade_api.py       ← ClientMl local (UI 5 groupes) ; ClientApiHttp optionnel
client/actions.py          ← boutons de l'interface
```

**Règle d'or :** si vous changez le **format d'un CSV de sortie** en C++, vous devez aussi adapter `api/cpp/resultats.py` et le module d'inférence correspondant (`inference.py`, `pmc_inference.py`, `knn_inference.py`, `rbf_inference.py`).

---

## 2. Ajouter un nouvel algorithme

Exemple : ajouter un algorithme « mon_algo » avec binaire `ml_mon_algo`.

### 2.1 Fichiers C++ à créer ou modifier

| Fichier | Action | Conséquence si oublié |
|---------|--------|------------------------|
| `cpp_lib/include/mon_algo.hpp` | Créer l'en-tête | Erreur de compilation |
| `cpp_lib/src/mon_algo.cpp` | Implémenter entraînement + export CSV | Pas de logique ML |
| `cpp_lib/tools/ml_mon_algo.cpp` | Petit `main()` qui appelle la démo | Binaire absent |
| `cpp_lib/build/Makefile` | Ajouter `.cpp` dans `LIB_SOURCES` ou `TOOL_OBJECTS`, cible `ml_mon_algo` | `make` ne produit pas l'exécutable |
| `cpp_lib/compiler_cpp.ps1` | Vérifier qu'il appelle bien `make` | Sous Windows, compilation manuelle oubliée |
| `cpp_lib/src/lancer_taches.cpp` | Ajouter l'appel dans l'orchestrateur (si inclus dans `ml_runner`) | `ml_mon_algo` seul fonctionne, pas `ml_runner` |
| `cpp_lib/src/utilitaires_csv.cpp` | Si nouveau format CSV | Python ne lit plus les résultats |

**Convention de sortie CSV** (à respecter) :

- `{prefixe}_metrics.csv` — métriques (précision, MSE…)
- `{prefixe}_courbe.csv` — courbe de convergence (optionnel mais utilisé par les graphiques)
- `{prefixe}_poids.csv` ou `{prefixe}_modele.csv` — modèle pour l'inférence

Le préfixe doit être **identique** partout (C++, Python, registre).

### 2.2 Fichiers Python à modifier

| Fichier | Action |
|---------|--------|
| `api/modeles.py` | Ajouter un membre `MON_ALGO = "mon_algo"` dans `TypeModele` ; compléter `libelle_client`, `executable_cpp`, `cle_chemins_jeux`, `fichier_modele_persistant`, `pour_client()` |
| `api/registre_algorithmes.py` | Adapter `depuis_type_modele()` si le `type_inférence` est nouveau (ex. `"mon_type"`) |
| `api/donnees/chemins_jeux.py` | Ajouter une clé dans `CLES_STANDARD` **et** mettre à jour le C++ qui lit `chemins_jeux.txt` |
| `api/cpp/lanceur_binaires.py` | Ajouter `"ml_mon_algo"` dans `BINAIRES_ATTENDUS` |
| `api/cpp/resultats.py` | Lecture des nouveaux CSV si format spécial |
| `api/cpp/inference.py` | Branche `elif` pour le nouveau `type_inférence` |
| Nouveau fichier `api/cpp/mon_algo_inference.py` | Si la logique de prédiction est non triviale |

**Optionnel :** `algorithmes/mon_algo.json` — documentation JSON (comme `algorithmes/algorithme.json` pour le k-NN). Ce fichier **n'est pas lu automatiquement** : le registre réel est `api/modeles.py`.

### 2.3 Conséquences fonctionnelles

- Le combo du client affichera le nouvel algorithme **seulement** s'il est dans `TypeModele.pour_client()`.
- L'inférence image ne marchera que si `adapté_inférence_image` est vrai **et** qu'un module d'inférence Python existe.
- Les cas de tests (`ml_runner` sur `datasets/cas de tests/`) n'exécuteront le nouvel algo que s'il est branché dans `lancer_taches.cpp`.
- Après compilation : relancer `.\cpp_lib\compiler_cpp.ps1` puis vérifier avec `api/cpp/lanceur_binaires.py` → `binaires_disponibles()`.

---

## 3. Remplacer ou modifier un algorithme existant

### 3.1 Modifier la logique C++ sans changer le nom

**Fichiers typiques :**

| Algorithme | Fichier principal |
|------------|-------------------|
| Classification linéaire | `cpp_lib/src/classification_lineaire.cpp` |
| MSV (SVM) | `cpp_lib/src/msv.cpp` |
| Régression linéaire | `cpp_lib/src/regression_lineaire.cpp` |
| RBF | `cpp_lib/src/rbf.cpp` |
| PMC tanh / ReLU / sigmoïde | `cpp_lib/src/pmc_tanh.cpp`, `pmc_relu.cpp`, `pmc_sigm.cpp` |
| k-NN (groupe) | `cpp_lib/src/algorithme_personnalise.cpp` |
| Orchestration commune | `cpp_lib/src/lancer_taches.cpp` |

**Conséquences :**

1. Recompiler : `.\cpp_lib\compiler_cpp.ps1`
2. Ré-entraîner : sinon l'inférence utilise d'**anciens** CSV dans `cpp-python/resultats/genre/` ou `mode/`
3. Revalider les **12 cas de tests** : une optimisation pour le gameplay peut casser le cas 1 (3 points) ou le cas 3 (XOR)
4. Si le format CSV change : adapter `api/cpp/inference.py` (et, si vous ajoutez une suite pytest optionnelle, les tests concernés)

### 3.2 Remplacer un algorithme par un autre (même slot UI)

Exemple : remplacer le k-NN par un autre classifieur personnalisé tout en gardant le libellé « k-NN (groupe) ».

**Approche minimale :**

1. Modifier `cpp_lib/src/algorithme_personnalise.cpp` (garder le même préfixe `algorithme_personnalise`)
2. Garder `TypeModele.ALGORITHME_PERSONNALISE` et `ml_custom` inchangés côté Python
3. Si le format de `algorithme_personnalise_modele.csv` change → modifier `api/cpp/knn_inference.py`

**Approche propre (renommage complet) :**

1. Renommer fichiers C++, binaire, préfixe CSV
2. Mettre à jour **tous** les mappings dans `api/modeles.py`
3. Mettre à jour `algorithmes/algorithme.json` si utilisé comme doc

### 3.3 Modifier l'orchestrateur `lancer_taches.cpp`

Ce fichier centralise :

- la boucle d'entraînement (`kMaxPas = 8000`, `kPatience = 80`) ;
- l'adaptation au nombre d'exemples (`max_pas_adaptatif`) ;
- l'application de `gameplay_cycle_tuning.hpp` ;
- l'ordre d'exécution des algorithmes dans `ml_runner`.

**Conséquence :** un changement ici affecte **tous** les algorithmes lancés via `ml_runner`, y compris les cas de tests et le gameplay.

---

## 4. Modifier les hyperparamètres (`gameplay_cycle_tuning.hpp`)

**Fichier unique :** `cpp_lib/include/gameplay_cycle_tuning.hpp`

```cpp
struct GameplayCycleTuning {
    int cycle;                      // numéro de cycle d'optimisation (documentation)
    double facteur_lambda_l2;       // régularisation L2 linéaire (gameplay HD)
    double facteur_lambda_msv;      // régularisation MSV (gameplay HD)
    double facteur_sigma_rbf;       // échelle du σ RBF
    double facteur_k_rbf;           // nombre de centres RBF
    bool rbf_normalisation_l2;      // normaliser features avant RBF
    bool linear_normalisation_l2;   // normaliser features avant classif linéaire
    bool pmc_essais_binaires;       // essais PMC sur jeux binaires gameplay
    int k_knn_force;                // forcer k (0 = sélection auto LOO)
    bool desactiver_norm_knn;       // désactiver normalisation L2 k-NN
    double facteur_lr_pmc;          // learning rate PMC
    double facteur_neurones_pmc;    // taille couche cachée PMC
    double facteur_nb_essais_pmc;   // nombre d'architectures testées
    double facteur_kmax_pmc;        // epochs max PMC
};
```

### 4.1 Où ces valeurs sont lues

| Paramètre | Fichier(s) consommateur(s) | Effet |
|-----------|---------------------------|-------|
| `linear_normalisation_l2` | `lancer_taches.cpp` → `normaliser_jeu_si_requis` | Normalise chaque vecteur feature en L2 sur jeux « HD petits » (ex. 3072-D, ~900 ex.) |
| `facteur_lambda_l2` | `lambda_l2_adaptatif()` | Plus élevé → moins de sur-apprentissage linéaire, risque sous-apprentissage |
| `facteur_lambda_msv` | `lambda_msv_adaptatif()` | Régularisation SVM sur gameplay haute dimension |
| `rbf_normalisation_l2` | `normaliser_features_rbf_si_requis()` | Stabilise RBF en 3072-D |
| `facteur_sigma_rbf` | `sigma_rbf_adaptatif()` | σ trop petit → tout rejeté ; trop grand → frontières plates |
| `facteur_k_rbf` | `lancer_taches.cpp` (section RBF) | Plus de centres → modèle plus flexible, plus lent |
| `k_knn_force` | `algorithme_personnalise.cpp` | Si > 0, ignore la sélection LOO automatique |
| `desactiver_norm_knn` | `algorithme_personnalise.cpp` | k-NN sur vecteurs bruts vs normalisés |
| `facteur_lr_pmc`, `facteur_neurones_pmc`, etc. | `lancer_pmc_commun.hpp` | Réseau PMC : vitesse, taille, nombre d'essais |
| `pmc_essais_binaires` | `lancer_pmc_commun.hpp` | Active des essais supplémentaires PMC sur jeux binaires gameplay |

La fonction `est_gameplay_hd_petit(dim, nb_ex)` dans `lancer_taches.cpp` décide si les réglages « gameplay » s'appliquent (typiquement dimension ≥ 1000 et nombre d'exemples modéré).

### 4.2 Procédure de modification

1. Éditer les valeurs dans `tuning_gameplay_cycle()` (fonction `inline` en bas du `.hpp`)
2. Recompiler : `.\cpp_lib\compiler_cpp.ps1` (CPU + OpenMP)
3. Ré-entraîner au moins un modèle gameplay pour voir l'effet (UI : Entraîner → `executer_meilleur_profil`)
4. **Côté Python :** les profils finaux genre/mode sont aussi dans `docs/metriques/registre/meilleurs_hyperparametres.json` — **HP genre ≠ mode** ; mettre à jour ce registre si le bouton Entraîner doit appliquer de nouveaux meilleurs réglages
5. **Ne pas oublier** : l'inférence Python doit appliquer la **même** normalisation que le C++ si vous activez `linear_normalisation_l2` ou `rbf_normalisation_l2` — vérifier `api/cpp/inference.py` et les modules d'inférence

### 4.3 Conséquences typiques

| Changement | Effet attendu | Risque |
|------------|---------------|--------|
| `facteur_lambda_l2` ↑ | Meilleur test, train peut baisser | Train trop bas → sous-apprentissage |
| `linear_normalisation_l2 = true` | Scores plus stables en 3072-D | Inférence incohérente si Python ne normalise pas |
| `k_knn_force = 5` | k fixe, reproductible | Peut être sous-optimal vs LOO |
| `facteur_sigma_rbf` ↓ | Frontières plus locales | Instabilité, sur-apprentissage |
| `facteur_kmax_pmc` ↑ | PMC converge mieux (cas 7) | Temps d'entraînement plus long |

**Important :** ces réglages ciblent surtout le **gameplay haute dimension**. Les cas de tests synthétiques (2D, peu de points) utilisent souvent les valeurs par défaut des algorithmes, pas les facteurs gameplay.

---

## 5. Ajouter une route API REST

**Fichier principal :** `api/rest/app.py`  
**État serveur :** `api/rest/etat_serveur.py`  
**Lanceur :** `lancer_api.py` (uvicorn sur `http://127.0.0.1:8000`)

### 5.1 Routes existantes (référence)

| Méthode | Route | Rôle |
|---------|-------|------|
| GET | `/health` | Santé du serveur |
| GET | `/modeles` | Liste des algorithmes |
| GET | `/systeme/binaires` | Binaires C++ présents |
| GET | `/systeme/pont-cpp` | État subprocess vs ml_core |
| GET | `/dataset/etat` | Dataset chargé en mémoire |
| POST | `/dataset/charger` | Charge un jeu |
| POST | `/entrainer` | Entraîne un modèle |
| POST | `/entrainer/tous` | Lance `ml_runner` |
| POST | `/cas-de-tests/executer` | 12 cas synthétiques |
| POST | `/images/vectoriser` | Image → dimension vecteur |
| POST | `/predire` | Image → classe prédite |
| GET | `/rapports/fichier` | Télécharge un PNG/CSV de rapport |

### 5.2 Étapes pour une nouvelle route

**Exemple :** `GET /metriques/{libelle_modele}`

1. **`api/rest/app.py`** — ajouter la route :

```python
@app.get("/metriques")
def lire_metriques_route(libelle_modele: str):
    etat = lire_etat_serveur()
    if etat.dossier_jeu is None:
        raise HTTPException(status_code=400, detail="Aucun dataset chargé.")
    algorithme = depuis_libelle_client(libelle_modele)
    from api.services.modeles_cible import dossier_resultats_pour_cible
    from api.cpp.resultats import lire_metriques
    metriques = lire_metriques(algorithme, dossier_resultats_pour_cible(etat.cible))
    return metriques.vers_dict()  # adapter selon le type retourné
```

2. **Réutiliser la logique métier** dans `api/services/` — ne pas dupliquer la logique d'entraînement dans `app.py`.

3. **`client/facade_api.py`** — si le client HTTP doit appeler la route, ajouter une méthode dans `ClientApiHttp` (chercher les appels `httpx` existants comme modèle).

4. **Tests (optionnel)** — le rendu **ne livre pas** un dossier `tests/` obligatoire ; si vous ajoutez une suite pytest en local, couvrir la nouvelle route avec `TestClient`.

### 5.3 Conséquences

- Le mode **local** du client (`ClientMl`) n'utilise pas automatiquement la nouvelle route — il faut aussi une méthode sur `ClientMl` si l'UI en a besoin.
- Les routes avec upload (`File`, `Form`) nécessitent `python-multipart` (`requirements-api.txt`).
- OpenAPI auto : visible sur `http://127.0.0.1:8000/docs` après redémarrage de l'API.

---

## 6. Intégrer côté client PyQt5

### 6.1 Fichiers du client

| Fichier | Rôle |
|---------|------|
| `client/main.py` | Point d'entrée |
| `client/facade_api.py` | `ClientMl` (local, UI) et `ClientApiHttp` (REST, hors case UI) |
| `client/actions.py` | Fonctions appelées par les boutons (dont `executer_meilleur_profil`) |
| `client/interface/fenetre_principale.py` | Widgets en **5 groupes**, combos, signaux |
| `client/interface/ui_helpers.py` | Threads pour ne pas bloquer l'UI pendant le C++ |
| `client/interface/style_fenetre_principale.py` | Apparence Qt |

### 6.2 Ajouter un algorithme dans l'interface

Si l'algorithme est dans `TypeModele.pour_client()` :

- Le combo se remplit via `lister_algorithmes()` — **aucun changement UI obligatoire**.
- Vérifier que `entrainer_modele_selectionne` dans `actions.py` passe le bon libellé.

Si vous ajoutez un **nouveau bouton** ou une **nouvelle action** :

1. `client/interface/fenetre_principale.py` — créer le widget + connecter le signal
2. `client/actions.py` — implémenter la fonction métier (ex. `ma_nouvelle_action(client)`)
3. `client/facade_api.py` — méthode sur `ClientMl` / `ClientApiHttp`
4. Optionnel : `client/interface/ui_helpers.py` — wrapper dans un `QThread` si l'action lance le C++

### 6.3 Mode local vs HTTP

| Mode | Comment ça marche |
|------|-------------------|
| Local (défaut UI) | `ClientMl` importe directement `api.services.*` — **5 groupes**, pas de case Mode API REST |
| HTTP (optionnel) | `ClientApiHttp` + `lancer_api.py` — démo manuelle hors fenêtre |

**Conséquence :** toute nouvelle fonctionnalité API doit être ajoutée dans `ClientApiHttp` **seulement** si la démo client/serveur du rendu 3 en a besoin ; l’UI principale reste locale.

### 6.4 Affichage des métriques et graphiques

- Métriques après entraînement : `client/actions.py` → `formater_resultats_entrainement`
- Graphiques : `api/services/rapport_entrainement.py` → `generer_graphiques`
- Chemin des PNG : `cpp-python/rapports/` et copies dans `datasets/sujet/runs/`

---

## 7. Checklist après toute évolution

```text
[ ] C++ recompilé (cpp_lib/compiler_cpp.ps1, CPU + OpenMP)
[ ] binaires_disponibles() → tous True pour les algos concernés
[ ] api/modeles.py et registre_algorithmes.py cohérents
[ ] Format CSV sortie ↔ api/cpp/resultats.py ↔ inférence Python
[ ] ml_runner sur datasets/cas de tests/ → pas de régression majeure
[ ] Entraînement gameplay via executer_meilleur_profil (HP genre ≠ mode) → métriques et inférence OK
[ ] Client local (UI 5 groupes) : bouton concerné fonctionne
[ ] Client HTTP (si applicable) : route testée via lancer_api.py
[ ] (Optionnel) pytest local si vous maintenez une suite hors livrable
[ ] Note dans docs/EVOLUTIONS_ALGORITHMES_CAS_DE_TESTS.md si impact cas de tests
```

---

## 8. Erreurs fréquentes et symptômes

| Symptôme | Cause probable | Fichier à vérifier |
|----------|----------------|-------------------|
| `Binaire absent : ml_*.exe` | Pas recompilé | `cpp_lib/build/`, `compiler_cpp.ps1` |
| `Modèle non entraîné` à l'inférence | CSV absent dans `cpp-python/resultats/genre/` | Relancer entraînement ; `modeles_cible.py` |
| Algo invisible dans le combo | Pas dans `pour_client()` | `api/modeles.py` |
| `Algorithme inconnu` | Libellé non reconnu | `depuis_libelle_client`, alias dans `modeles.py` |
| Précision 0 % gameplay mais cas OK | Tuning gameplay trop agressif | `gameplay_cycle_tuning.hpp` / registre HP |
| Prédiction incohérente après normalisation L2 | Inférence Python sans normalisation | `api/cpp/inference.py` |
| API 400 « Aucun dataset chargé » | État serveur vide | Charger via `/dataset/charger` ou redémarrer |
| `chemins_jeux.txt` ignoré | Clé absente de `CLES_STANDARD` | `api/donnees/chemins_jeux.py` + C++ |
| Client gelé pendant entraînement | C++ dans le thread UI | `ui_helpers.py` — utiliser un worker Qt |

---

## Références croisées

- Journal détaillé des optimisations cas de tests : `docs/EVOLUTIONS_ALGORITHMES_CAS_DE_TESTS.md`
- Pilote gameplay : `api.services.pilot_gameplay` (`charger_comparatif` / `executer_pilot_complet`) — JSON `datasets/sujet/pilot/comparatif_pilot_32_64.json` (repli `docs/metriques/pilot/`)
- Architecture : `docs/12_CHOIX_ARCHITECTURE.md`
- Parcours fichiers pas à pas : `docs/11_PARCOURS_COMPLETS.md`
- FAQ soutenance : `docs/10_FAQ.md`
- HP genre ≠ mode : `docs/metriques/registre/meilleurs_hyperparametres.json`
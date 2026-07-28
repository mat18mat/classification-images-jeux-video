# 07 — Les 8 algorithmes ML

> **Public visé :** étudiant. Ce document présente **chaque algorithme** du projet : fichiers sources, entraînement, prédiction, hyperparamètres, sauvegarde/chargement, avantages/inconvénients.

**Important :** l’implémentation **principale** est en **C++** (`cpp_lib/`, **CPU + OpenMP**, pas de GPU). Python (`api/cpp/`) relit les **CSV exportés** pour l’inférence sur images gameplay.

**Alignement code actuel :** UI client en **5 groupes** ; bouton Entraîner → `executer_meilleur_profil` avec profils **HP distincts genre ≠ mode** (`docs/metriques/registre/meilleurs_hyperparametres.json`).

---

## 1. Liste des algorithmes

| # | Nom client | Identifiant | Binaire C++ | Type inférence |
|---|------------|-------------|-------------|----------------|
| 1 | Classification linéaire | `classification_lineaire` | `ml_classif` | linéaire |
| 2 | Régression linéaire | `regression_lineaire` | `ml_regression` | regression |
| 3 | SVM (MSV) | `msv` | `ml_msv` | lineaire |
| 4 | RBF | `rbf` | `ml_rbf` | rbf |
| 5 | PMC (tanh) | `pmc_tanh` | `ml_pmc` | pmc |
| 6 | PMC (ReLU) | `pmc_relu` | `ml_pmc_relu` | pmc |
| 7 | PMC (sigmoïde) | `pmc_sigm` | `ml_pmc_sigm` | pmc |
| 8 | k-NN (groupe) | `algorithme_personnalise` | `ml_custom` | knn |

Registre Python : `api/modeles.py` (`TypeModele`) et `api/registre_algorithmes.py` (`AlgorithmeMl`).

Entraînement groupé : binaire **`ml_runner`** exécute tous les algos sur un dossier jeu.

---

## 2. Fichiers communs à tous les algorithmes

### 2.1 C++ — bibliothèque et orchestration

| Fichier | Rôle |
|---------|------|
| `cpp_lib/src/lancer_taches.cpp` | Boucles d’entraînement, early stopping, écriture CSV résultats |
| `cpp_lib/src/utilitaires_csv.cpp` | Lecture/écriture matrices CSV |
| `cpp_lib/include/lancer_taches.hpp` | Déclarations `demo_*` |
| `cpp_lib/tools/ml_*.cpp` | `main()` de chaque binaire (résout CSV via `chemins_jeux.txt`) |
| `cpp_lib/build/Makefile` | Compilation `make ml_classif`, `make ml_runner`, etc. |

### 2.2 Python — inférence gameplay

| Fichier | Rôle |
|---------|------|
| `api/cpp/inference.py` | Route vers le bon prédicteur selon le type |
| `api/cpp/resultats.py` | Chemins CSV métriques / modèles |
| `api/services/modeles_cible.py` | `cpp-python/resultats/genre/` ou `mode/` |

### 2.3 Format d’entrée

Tous lisent un CSV fusionné (`fusion_genre.csv`, cas de tests, etc.) via `chemins_jeux.txt`.

### 2.4 Format de sortie (entraînement)

Dossier par défaut : `cpp-python/resultats/` puis copie vers `cpp-python/resultats/<cible>/`.

Fichiers typiques par algorithme (préfixe = identifiant) :

- `<prefixe>_metrics.csv` — précision, MSE, taux d’erreur…
- `<prefixe>_parametres.csv` — LR, lambda, K, sigma…
- `<prefixe>_courbe.csv` — perte vs itération
- `<prefixe>_poids.csv` ou `<prefixe>_modele.csv` — modèle persisté

---

## 3. Classification linéaire

### Fichiers

| Couche | Fichier |
|--------|---------|
| C++ cœur | `cpp_lib/src/classification_lineaire.cpp`, `include/classification_lineaire.hpp` |
| Entrée binaire | `cpp_lib/tools/ml_classif.cpp` |
| Orchestration | `lancer_taches.cpp` → `demo_classification_lineaire` |
| Inférence Python | `api/cpp/uno_contre_tous.py` |

### Principe

Perceptron / classification **one-vs-rest (OvR)** : une ligne de poids par classe. Score = produit scalaire ; signe → ±1.

### Entraînement

- Descente sur mini-batch avec **biais**
- **Régularisation L2** adaptative (`lambda_l2_adaptatif` dans `lancer_taches.cpp`)
- Taux d’apprentissage : `0.1 / sqrt(dim)`
- Early stopping : patience 80 pas, max 8000 pas (réduit sur gros jeux)

### Prédiction

- C++ : `prediction_classification_lineaire(poids, x)`
- Gameplay Python : `predire_un_contre_tous(vecteur, poids_par_classe, noms)` → classe FPS/MOBA/RTS

### Hyperparamètres clés

| Paramètre | Valeur / règle |
|-----------|----------------|
| `apprentissage` (LR) | Adaptatif selon dimension |
| `lambda_l2` | Adaptatif (dim + nb exemples) |
| `iterations` | Boucle jusqu’à convergence ou max pas |
| `utiliser_biais` | `true` |

### Sauvegarde / chargement

- Fichier : `classification_lineaire_poids.csv` (dans `resultats/<cible>/`)
- Chargement : `api/cpp/uno_contre_tous.charger_poids_multi_classes`

### Avantages / inconvénients

| ✅ Avantages | ❌ Inconvénients |
|-------------|-----------------|
| Rapide, simple à expliquer | Ne modélise pas les frontières courbes |
| Fonctionne bien en haute dimension sparse | Faible sur XOR / motifs non linéaires |
| OvR naturel pour 3 genres | Sensible au déséquilibre de classes |

### Référence code

```61:71:cpp_lib/src/classification_lineaire.cpp
double prediction_classification_lineaire(
    const std::vector<double>& poids,
    const std::vector<double>& x)
{
    // ...
    const double score = produit_scalaire(poids, x);
    return score >= 0.0 ? 1.0 : -1.0;
}
```

---

## 4. Régression linéaire

### Fichiers

| Couche | Fichier |
|--------|---------|
| C++ cœur | `cpp_lib/src/regression_lineaire.cpp` |
| Binaire | `cpp_lib/tools/ml_regression.cpp` |
| Orchestration | `demo_regression_lineaire` |

### Principe

Minimise la **MSE** par descente de gradient sur **tout le batch** à chaque itération.

### Entraînement

- Biais ajouté via colonne de 1
- LR adaptatif, early stopping sur MSE et norme du déplacement des poids

### Prédiction

- Score = produit scalaire (régression pure, valeur réelle)
- Sur cas **classification** du cas de tests : médiane des y → binarisation ±1 pour métriques

### Hyperparamètres

| Paramètre | Rôle |
|-----------|------|
| `apprentissage` | Pas de gradient |
| `iterations` | Jusqu’à `kMaxPas` ou convergence |

### Sauvegarde

- Poids dans les CSV de courbe/paramètres ; pas de fichier modèle dédié gameplay multi-classes
- **Non utilisée** pour inférence screenshot (type `regression`)

### Avantages / inconvénients

| ✅ | ❌ |
|----|-----|
| Interprétable, rapide | Inadaptée à la classification d’images gameplay |
| Bon sur cas 8–12 (régression synthétique) | Hypothèse de linéarité |

---

## 5. SVM — MSV (Machine à Séparation Vecteurs)

### Fichiers

| Couche | Fichier |
|--------|---------|
| C++ cœur | `cpp_lib/src/msv.cpp`, `include/msv.hpp` |
| Binaire | `cpp_lib/tools/ml_msv.cpp` |
| Orchestration | `demo_msv` |
| Inférence | `api/cpp/uno_contre_tous.py` (même format poids que linéaire) |

### Principe

SVM **primal** avec hinge loss, entraînement **SGD** (une mise à jour par exemple).

### Entraînement

- Paramètre **C** (pénalité marge) et **lambda** (régularisation L2) adaptatifs
- `lambda_msv_adaptatif(nb_features, nb_ex)` — important en 12288 dimensions

### Prédiction

Identique au score linéaire signé → OvR en Python pour 3 genres.

### Hyperparamètres

| Paramètre | Rôle |
|-----------|------|
| `taux` | Pas SGD |
| `epochs` | Nombre de passes |
| `C` | Trade-off marge / erreur |
| `lambda` | Régularisation |

### Sauvegarde

- `msv_poids.csv` (comme classification linéaire)

### Avantages / inconvénients

| ✅ | ❌ |
|----|-----|
| Bonnes frontières linéaires max-marge | Coût élevé si mal régularisé en très haute dim |
| Robuste sur cas « croix » linéairement approximable | Pas de noyau explicite ici (version primal) |

---

## 6. RBF (Radial Basis Function)

### Fichiers

| Couche | Fichier |
|--------|---------|
| C++ cœur | `cpp_lib/src/rbf.cpp`, `include/rbf.hpp` |
| Binaire | `cpp_lib/tools/ml_rbf.cpp` |
| Orchestration | `demo_rbf` |
| Inférence | `api/cpp/rbf_inference.py` |

### Principe

1. Choisir **K centres** (k-means sur les features)
2. Calculer φ(x) = exp(−‖x−c‖² / (2σ²))
3. Régression linéaire sur la matrice φ (classification ou régression selon le jeu)

### Entraînement

- **K** adaptatif (borné par nb exemples et tuning `facteur_k_rbf`)
- **σ** via `sigma_rbf_adaptatif(nb_features, nb_ex)`
- Régression sur les cibles (one-hot ou scalaire)

### Prédiction

- C++ : applique φ puis produit scalaire avec poids
- Python : `predire_rbf_simple(vecteur, chemin_modele, noms_classes)`

### Hyperparamètres

| Paramètre | Rôle |
|-----------|------|
| `K` | Nombre de centres RBF |
| `sigma` | Largeur du noyau gaussien |
| `apprentissage` | LR couche linéaire |
| `max_iterations` | k-means |

### Sauvegarde

- `rbf_modele.csv` — centres, sigma, poids

### Avantages / inconvénients

| ✅ | ❌ |
|----|-----|
| Frontières non linéaires | Coût mémoire/calcul si K grand |
| Bon sur cas régression non linéaire 9–12 | Choix de σ et K sensibles |

---

## 7. PMC ×3 (Perceptron Multi-Couches)

Trois variantes = **même architecture MLP**, **fonction d’activation cachée** différente.

| Variante | Fichier activation | Binaire |
|----------|-------------------|---------|
| tanh | `cpp_lib/src/pmc_tanh.cpp` | `ml_pmc` |
| ReLU | `cpp_lib/src/pmc_relu.cpp` | `ml_pmc_relu` |
| sigmoïde | `cpp_lib/src/pmc_sigm.cpp` | `ml_pmc_sigm` |

Code commun : `cpp_lib/include/lancer_pmc_commun.hpp`, classe `NaiveMLP` dans `include/pmc.hpp`.

### Principe

Réseau fully-connected, rétropropagation, perte MSE sur sorties (±1 one-hot en classification).

### Entraînement

- Architecture `[nb_features, nb_neurones_caches, nb_sorties]` adaptée au jeu
- Plusieurs **essais** avec graine / learning rate (tuning via `gameplay_cycle_tuning.hpp`)
- Essais binaires optionnels pour classification 2 classes
- Peut durer **plusieurs minutes** sur gameplay 64×64

### Prédiction

- C++ : `NaiveMLP::predire`
- Python : `api/cpp/pmc_inference.predire_pmc_simple`

### Hyperparamètres (tuning gameplay)

| Paramètre | Source |
|-----------|--------|
| `facteur_lr_pmc` | `gameplay_cycle_tuning.hpp` |
| `facteur_neurones_pmc` | idem |
| `facteur_nb_essais_pmc` | idem |
| `facteur_kmax_pmc` | idem |
| nb pas max | `max_pas_adaptatif(nb_ex)` dans `lancer_taches.cpp` |

### Sauvegarde

- `pmc_tanh_modele.csv`, `pmc_relu_modele.csv`, `pmc_sigm_modele.csv`
- Contient poids des matrices par couche

### Avantages / inconvénients

| ✅ | ❌ |
|----|-----|
| Modèle les XOR et motifs complexes | Lent, risque sur-apprentissage |
| tanh : bon sur cas cours | 12288 entrées = réseau lourd |
| ReLU : convergence parfois plus rapide | sigmoïde : saturation possible |

### Référence code (propagation tanh)

```47:69:cpp_lib/src/pmc_tanh.cpp
void NaiveMLP::propager(const std::vector<double>& entree, bool classification)
{
    // ...
    if (l < L_) {
        total = std::tanh(total);
    }
    X_[l][j] = total;
}
```

---

## 8. k-NN (algorithme personnalisé du groupe)

### Fichiers

| Couche | Fichier |
|--------|---------|
| C++ cœur | `cpp_lib/src/algorithme_personnalise.cpp` |
| Config JSON | `algorithmes/algorithme.json` |
| Binaire | `cpp_lib/tools/ml_custom.cpp` |
| Inférence | `api/cpp/knn_inference.py` |

### Principe

**k plus proches voisins** : stocke tout le jeu d’entraînement, vote majoritaire (classification) ou moyenne (régression).

### Entraînement

1. Charge le CSV fusion
2. **Normalisation L2** des features si dimension ≥ 256 (gameplay)
3. Sélection automatique de **k** impairs par leave-one-out sur une grille
4. Écrit le modèle (features + labels + k retenu)

### Prédiction

- Distance euclidienne (carrée) ; `partial_sort` pour les k plus proches
- Python : `predire_knn_simple`

### Hyperparamètres

| Paramètre | Rôle |
|-----------|------|
| `k` | Nombre de voisins (auto) |
| `k_knn_force` | Forcer k si > 0 (`gameplay_cycle_tuning.hpp`) |
| `desactiver_norm_knn` | Désactive normalisation L2 |

### Sauvegarde

- `algorithme_personnalise_modele.csv` — banque de vecteurs + k

### Avantages / inconvénients

| ✅ | ❌ |
|----|-----|
| Simple, pas d’optimisation itérative | Lent à l’inférence si N grand |
| Bon baseline non paramétrique | Sensible à l’échelle des pixels (d’où L2) |
| Parfait pour petits cas de tests | Mémoire = tout le train |

---

## 9. Tableau : inférence sur image gameplay

| Algorithme | Supporté ? | Fichier modèle |
|------------|------------|----------------|
| Classification linéaire | ✅ | `classification_lineaire_poids.csv` |
| Régression linéaire | ❌ | — |
| MSV | ✅ | `msv_poids.csv` |
| RBF | ✅ | `rbf_modele.csv` |
| PMC ×3 | ✅ | `pmc_*_modele.csv` |
| k-NN | ✅ | `algorithme_personnalise_modele.csv` |

Logique : `api/cpp/inference.py` → `classifier_vecteur`.

---

## 10. Flux entraînement (rappel)

```text
Client « Entraîner » (groupe 4 / UI 5 groupes)
    → api.services.meilleurs_hyperparametres.executer_meilleur_profil
    → docs/metriques/registre/meilleurs_hyperparametres.json  (HP genre ≠ mode)
    → api/services/entrainement.entrainer_modele
    → synchroniser_fusions (80 % train)
    → subprocess cpp_lib/build/ml_classif <dossier_jeu>   (CPU + OpenMP)
    → ml_classif lit chemins_jeux.txt → fusion_genre.csv
    → demo_classification_lineaire écrit cpp-python/resultats/
    → copie vers resultats/genre/ ou mode/
    → archivage rapport + graphiques matplotlib
```

---

## 11. Compilation des binaires

Les binaires tournent en **CPU + OpenMP** (parallélisation multi-cœurs, **pas de GPU**).

```bash
cd cpp_lib/build
make ml_classif ml_regression ml_msv ml_rbf ml_pmc ml_pmc_relu ml_pmc_sigm ml_custom ml_runner
```

Sous Windows : `.\cpp_lib\compiler_cpp.ps1` (appelle le même Makefile ; compilation OpenMP OK).

---

## 12. Aller plus loin

- Données d’entrée : `docs/06_DATASETS.md`
- Client et UI 5 groupes : `docs/05_CLIENT.md`
- Évolutions cas de tests : `docs/EVOLUTIONS_ALGORITHMES_CAS_DE_TESTS.md`
- Choix d’architecture : `docs/12_CHOIX_ARCHITECTURE.md`
- HP genre ≠ mode : `docs/metriques/registre/meilleurs_hyperparametres.json`
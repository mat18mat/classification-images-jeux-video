# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 09:30 UTC
## Itération en cours
### Itération 1
- **Cycle tuning C++ :** 1
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=0.5, essais=1.0, kmax=0.15

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 49.0% | 45.0% | 4.0% | progres_partiel |
| mode | 68.4% | 65.0% | 3.4% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (genre) : 0.15 → 0.165
  - *Raison :* Résultats intermédiaires (test 45.0%) : ajuster finement les hyperparamètres
- **facteur_kmax_pmc** (mode) : 0.165 → 0.18150000000000002
  - *Raison :* Résultats intermédiaires (test 65.0%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_01\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_01\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 09:32 UTC
## Itération en cours
### Itération 2
- **Cycle tuning C++ :** 2
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=0.5, essais=1.0, kmax=0.18150000000000002

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 50.6% | 41.7% | 9.0% | sous_apprentissage |
| mode | 67.6% | 63.9% | 3.7% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (genre) : 0.18150000000000002 → 0.21780000000000002
  - *Raison :* Précision test faible (41.7%) : augmenter le budget d'entraînement (essais, pas)
- **facteur_neurones_pmc** (genre) : 0.5 → 0.55
  - *Raison :* Précision test faible (41.7%) : augmenter le budget d'entraînement (essais, pas)
- **facteur_kmax_pmc** (mode) : 0.21780000000000002 → 0.23958000000000004
  - *Raison :* Résultats intermédiaires (test 63.9%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_02\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_02\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 09:35 UTC
## Itération en cours
### Itération 3
- **Cycle tuning C++ :** 3
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=0.55, essais=1.0, kmax=0.23958000000000004

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 49.7% | 41.1% | 8.5% | sous_apprentissage |
| mode | 66.9% | 69.4% | -2.5% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (genre) : 0.23958000000000004 → 0.28749600000000003
  - *Raison :* Précision test faible (41.1%) : augmenter le budget d'entraînement (essais, pas)
- **facteur_neurones_pmc** (genre) : 0.55 → 0.6050000000000001
  - *Raison :* Précision test faible (41.1%) : augmenter le budget d'entraînement (essais, pas)
- **facteur_kmax_pmc** (mode) : 0.28749600000000003 → 0.31624560000000007
  - *Raison :* Résultats intermédiaires (test 69.4%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_03\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_03\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 09:38 UTC
## Itération en cours
### Itération 4
- **Cycle tuning C++ :** 4
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=0.6050000000000001, essais=1.0, kmax=0.31624560000000007

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.8% | 45.0% | 0.8% | progres_partiel |
| mode | 67.5% | 63.3% | 4.1% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (genre) : 0.31624560000000007 → 0.3478701600000001
  - *Raison :* Résultats intermédiaires (test 45.0%) : ajuster finement les hyperparamètres
- **facteur_kmax_pmc** (mode) : 0.3478701600000001 → 0.38265717600000015
  - *Raison :* Résultats intermédiaires (test 63.3%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_04\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_04\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 09:42 UTC
## Itération en cours
### Itération 5
- **Cycle tuning C++ :** 5
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=0.6050000000000001, essais=1.0, kmax=0.38265717600000015

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.9% | 43.9% | 3.0% | sous_apprentissage |
| mode | 67.0% | 64.4% | 2.6% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (genre) : 0.38265717600000015 → 0.45918861120000015
  - *Raison :* Précision test faible (43.9%) : augmenter le budget d'entraînement (essais, pas)
- **facteur_neurones_pmc** (genre) : 0.6050000000000001 → 0.6655000000000002
  - *Raison :* Précision test faible (43.9%) : augmenter le budget d'entraînement (essais, pas)
- **facteur_kmax_pmc** (mode) : 0.45918861120000015 → 0.5051074723200002
  - *Raison :* Résultats intermédiaires (test 64.4%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_05\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_05\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 09:45 UTC
## Itération en cours
### Itération 6
- **Cycle tuning C++ :** 6
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=0.6655000000000002, essais=1.0, kmax=0.5051074723200002

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.9% | 43.9% | 2.0% | sous_apprentissage |
| mode | 67.2% | 62.8% | 4.4% | progres_partiel |

#### Durées C++

- genre : 0.5 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (genre) : 0.5051074723200002 → 0.6061289667840002
  - *Raison :* Précision test faible (43.9%) : augmenter le budget d'entraînement (essais, pas)
- **facteur_neurones_pmc** (genre) : 0.6655000000000002 → 0.7320500000000003
  - *Raison :* Précision test faible (43.9%) : augmenter le budget d'entraînement (essais, pas)
- **facteur_kmax_pmc** (mode) : 0.6061289667840002 → 0.6667418634624003
  - *Raison :* Résultats intermédiaires (test 62.8%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_06\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_06\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 09:50 UTC
## Itération en cours
### Itération 7
- **Cycle tuning C++ :** 7
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=0.7320500000000003, essais=1.0, kmax=0.6667418634624003

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.8% | 42.8% | 3.0% | sous_apprentissage |
| mode | 66.9% | 62.8% | 4.1% | progres_partiel |

#### Durées C++

- genre : 0.6 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (genre) : 0.6667418634624003 → 0.8000902361548803
  - *Raison :* Précision test faible (42.8%) : augmenter le budget d'entraînement (essais, pas)
- **facteur_neurones_pmc** (genre) : 0.7320500000000003 → 0.8052550000000004
  - *Raison :* Précision test faible (42.8%) : augmenter le budget d'entraînement (essais, pas)
- **facteur_kmax_pmc** (mode) : 0.8000902361548803 → 0.8800992597703684
  - *Raison :* Résultats intermédiaires (test 62.8%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_07\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_07\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 09:57 UTC
## Itération en cours
### Itération 9
- **Cycle tuning C++ :** 8
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=0.8052550000000004, essais=1.0, kmax=0.8800992597703684

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.6% | 44.4% | 2.1% | sous_apprentissage |
| mode | 68.3% | 59.4% | 8.8% | progres_partiel |

#### Durées C++

- genre : 0.9 min
- mode : 0.4 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (genre) : 0.8800992597703684 → 1.0
  - *Raison :* Précision test faible (44.4%) : augmenter le budget d'entraînement (essais, pas)
- **facteur_neurones_pmc** (genre) : 0.8052550000000004 → 0.8857805000000005
  - *Raison :* Précision test faible (44.4%) : augmenter le budget d'entraînement (essais, pas)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_09\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_09\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 10:04 UTC
## Itération en cours
### Itération 10
- **Cycle tuning C++ :** 9
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=0.8857805000000005, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 48.1% | 44.4% | 3.7% | sous_apprentissage |
| mode | 67.5% | 60.0% | 7.5% | progres_partiel |

#### Durées C++

- genre : 1.3 min
- mode : 0.4 min

#### Changements prévus pour la prochaine itération

- **facteur_neurones_pmc** (genre) : 0.8857805000000005 → 0.9743585500000007
  - *Raison :* Précision test faible (44.4%) : augmenter le budget d'entraînement (essais, pas)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_10\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_10\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 10:12 UTC
## Itération en cours
### Itération 11
- **Cycle tuning C++ :** 10
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=0.9743585500000007, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.0% | 42.2% | 3.8% | sous_apprentissage |
| mode | 67.6% | 60.0% | 7.6% | progres_partiel |

#### Durées C++

- genre : 1.5 min
- mode : 0.5 min

#### Changements prévus pour la prochaine itération

- **facteur_neurones_pmc** (genre) : 0.9743585500000007 → 1.0
  - *Raison :* Précision test faible (42.2%) : augmenter le budget d'entraînement (essais, pas)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_11\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_11\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 10:21 UTC
## Itération en cours
### Itération 12
- **Cycle tuning C++ :** 11
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.5% | 44.4% | 1.0% | sous_apprentissage |
| mode | 65.6% | 63.9% | 1.8% | progres_partiel |

#### Durées C++

- genre : 1.7 min
- mode : 0.8 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (les_deux) : 1.0 → 1.0
  - *Raison :* Aucun signal clair : légère augmentation du budget d'essais

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_12\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_12\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 10:29 UTC
## Itération en cours
### Itération 13
- **Cycle tuning C++ :** 12
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.2% | 42.8% | 3.4% | sous_apprentissage |
| mode | 67.0% | 62.2% | 4.8% | progres_partiel |

#### Durées C++

- genre : 1.7 min
- mode : 0.5 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (les_deux) : 1.0 → 1.0
  - *Raison :* Aucun signal clair : légère augmentation du budget d'essais

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_13\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_13\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 10:38 UTC
## Itération en cours
### Itération 14
- **Cycle tuning C++ :** 13
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 44.6% | 43.9% | 0.8% | sous_apprentissage |
| mode | 67.6% | 61.7% | 5.9% | progres_partiel |

#### Durées C++

- genre : 1.8 min
- mode : 1.0 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (les_deux) : 1.0 → 1.0
  - *Raison :* Aucun signal clair : légère augmentation du budget d'essais

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_14\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_14\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 10:44 UTC
## Itération en cours
### Itération 15
- **Cycle tuning C++ :** 14
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.2% | 43.9% | 1.3% | sous_apprentissage |
| mode | 67.6% | 62.2% | 5.4% | progres_partiel |

#### Durées C++

- genre : 1.3 min
- mode : 0.4 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (les_deux) : 1.0 → 1.0
  - *Raison :* Aucun signal clair : légère augmentation du budget d'essais

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_15\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_15\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 10:50 UTC
## Itération en cours
### Itération 16
- **Cycle tuning C++ :** 15
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.6% | 45.0% | 0.6% | progres_partiel |
| mode | 67.6% | 60.6% | 7.0% | progres_partiel |

#### Durées C++

- genre : 1.3 min
- mode : 0.4 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (les_deux) : 1.0 → 1.0
  - *Raison :* Aucun signal clair : légère augmentation du budget d'essais

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_16\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_16\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 10:57 UTC
## Itération en cours
### Itération 17
- **Cycle tuning C++ :** 16
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.6% | 44.4% | 1.2% | sous_apprentissage |
| mode | 68.2% | 59.4% | 8.7% | progres_partiel |

#### Durées C++

- genre : 1.6 min
- mode : 0.4 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (les_deux) : 1.0 → 1.0
  - *Raison :* Aucun signal clair : légère augmentation du budget d'essais

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_17\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_17\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 11:03 UTC
## Itération en cours
### Itération 18
- **Cycle tuning C++ :** 17
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 47.3% | 44.4% | 2.8% | sous_apprentissage |
| mode | 65.9% | 61.1% | 4.8% | progres_partiel |

#### Durées C++

- genre : 1.6 min
- mode : 0.3 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (les_deux) : 1.0 → 1.0
  - *Raison :* Aucun signal clair : légère augmentation du budget d'essais

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_18\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_18\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 11:10 UTC
## Itération en cours
### Itération 19
- **Cycle tuning C++ :** 18
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 34.9% | 33.9% | 1.0% | sous_apprentissage |
| mode | 65.8% | 61.1% | 4.7% | progres_partiel |

#### Durées C++

- genre : 1.6 min
- mode : 0.6 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (les_deux) : 1.0 → 1.0
  - *Raison :* Aucun signal clair : légère augmentation du budget d'essais

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_19\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_19\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 11:16 UTC
## Itération en cours
### Itération 20
- **Cycle tuning C++ :** 19
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.8% | 43.3% | 2.4% | sous_apprentissage |
| mode | 70.7% | 63.9% | 6.8% | progres_partiel |

#### Durées C++

- genre : 1.3 min
- mode : 0.5 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (les_deux) : 1.0 → 1.0
  - *Raison :* Aucun signal clair : légère augmentation du budget d'essais

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_20\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_20\graphiques\mode\convergence_pmc_tanh.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 11:46 UTC
## Itération en cours
### Itération 21
- **Cycle tuning C++ :** 21
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.3% | 42.2% | 4.1% | sous_apprentissage |
| mode | 66.5% | 59.4% | 7.0% | progres_partiel |

#### Durées C++

- genre : 3.0 min
- mode : 0.6 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.0 → 1.2
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 1.0 → 1.18
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 1.0 → 1.12
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.0 → 0.85
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 1.18 → 1.298
  - *Raison :* Résultats intermédiaires (test 59.4%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_21\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_21\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_21\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_21\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_21\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_21\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_21\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_21\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_21\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_21\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_21\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_21\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 11:57 UTC
## Itération en cours
### Itération 22
- **Cycle tuning C++ :** 22
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.8% | 45.6% | 0.2% | sous_apprentissage |
| mode | 68.3% | 63.3% | 5.0% | progres_partiel |

#### Durées C++

- genre : 2.9 min
- mode : 0.6 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.0 → 1.2
  - *Raison :* Précision test faible (45.6%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 1.0 → 1.18
  - *Raison :* Précision test faible (45.6%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 1.0 → 1.12
  - *Raison :* Précision test faible (45.6%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.0 → 0.85
  - *Raison :* Précision test faible (45.6%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 1.18 → 1.298
  - *Raison :* Résultats intermédiaires (test 63.3%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_22\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_22\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_22\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_22\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_22\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_22\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_22\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_22\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_22\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_22\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_22\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_22\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:08 UTC
## Itération en cours
### Itération 23
- **Cycle tuning C++ :** 23
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.85, neurones=1.12, essais=1.2, kmax=1.298

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 48.4% | 39.4% | 9.0% | sous_apprentissage |
| mode | 68.7% | 63.9% | 4.8% | progres_partiel |

#### Durées C++

- genre : 4.6 min
- mode : 0.8 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.2 → 1.44
  - *Raison :* Précision test faible (39.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 1.298 → 1.5
  - *Raison :* Précision test faible (39.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 1.12 → 1.2544000000000002
  - *Raison :* Précision test faible (39.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 0.85 → 0.7224999999999999
  - *Raison :* Précision test faible (39.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_23\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_23\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_23\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_23\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_23\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_23\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_23\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_23\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_23\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_23\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_23\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_23\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:18 UTC
## Itération en cours
### Itération 24
- **Cycle tuning C++ :** 24
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.85, neurones=1.12, essais=1.2, kmax=1.298

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.2% | 41.7% | 4.5% | sous_apprentissage |
| mode | 72.6% | 67.8% | 4.8% | progres_partiel |

#### Durées C++

- genre : 4.5 min
- mode : 1.2 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 0.85 → 0.25
  - *Raison :* Stagnation genre (5 runs) : exploration #1
- **facteur_neurones_pmc** (genre) : 1.12 → 1.35
  - *Raison :* Stagnation genre (5 runs) : exploration #1
- **facteur_nb_essais_pmc** (genre) : 1.2 → 1.6
  - *Raison :* Stagnation genre (5 runs) : exploration #1
- **facteur_kmax_pmc** (genre) : 1.298 → 1.25
  - *Raison :* Stagnation genre (5 runs) : exploration #1
- **facteur_lr_pmc** (mode) : 0.25 → 1.8
  - *Raison :* Stagnation mode (5 runs) : exploration #2
- **facteur_neurones_pmc** (mode) : 1.35 → 0.3
  - *Raison :* Stagnation mode (5 runs) : exploration #2
- **facteur_nb_essais_pmc** (mode) : 1.6 → 1.4
  - *Raison :* Stagnation mode (5 runs) : exploration #2
- **facteur_kmax_pmc** (mode) : 1.25 → 0.45
  - *Raison :* Stagnation mode (5 runs) : exploration #2

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_24\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_24\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_24\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_24\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_24\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_24\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_24\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_24\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_24\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_24\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_24\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_24\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:20 UTC
## Itération en cours
### Itération 25
- **Cycle tuning C++ :** 25
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 48.5% | 46.7% | 1.9% | sous_apprentissage |
| mode | 67.9% | 63.9% | 4.0% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (46.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (46.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (46.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (46.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 63.9%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_25\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_25\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_25\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_25\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_25\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_25\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_25\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_25\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_25\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_25\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_25\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_25\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:22 UTC
## Itération en cours
### Itération 26
- **Cycle tuning C++ :** 26
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.53, neurones=0.336, essais=1.68, kmax=0.5841000000000001

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 47.4% | 41.7% | 5.8% | sous_apprentissage |
| mode | 67.3% | 63.3% | 4.0% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.68 → 2.0
  - *Raison :* Précision test faible (41.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.5841000000000001 → 0.689238
  - *Raison :* Précision test faible (41.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.336 → 0.37632000000000004
  - *Raison :* Précision test faible (41.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.53 → 1.3005
  - *Raison :* Précision test faible (41.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.689238 → 0.7581618000000001
  - *Raison :* Résultats intermédiaires (test 63.3%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_26\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_26\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_26\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_26\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_26\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_26\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_26\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_26\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_26\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_26\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_26\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_26\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:24 UTC
## Itération en cours
### Itération 27
- **Cycle tuning C++ :** 27
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 50.6% | 47.8% | 2.8% | sous_apprentissage |
| mode | 67.7% | 61.7% | 6.1% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (47.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (47.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (47.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (47.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 61.7%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_27\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_27\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_27\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_27\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_27\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_27\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_27\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_27\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_27\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_27\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_27\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_27\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:26 UTC
## Itération en cours
### Itération 28
- **Cycle tuning C++ :** 28
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.53, neurones=0.336, essais=1.68, kmax=0.5841000000000001

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.7% | 42.8% | 4.0% | sous_apprentissage |
| mode | 67.3% | 65.6% | 1.8% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.68 → 2.0
  - *Raison :* Précision test faible (42.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.5841000000000001 → 0.689238
  - *Raison :* Précision test faible (42.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.336 → 0.37632000000000004
  - *Raison :* Précision test faible (42.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.53 → 1.3005
  - *Raison :* Précision test faible (42.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.689238 → 0.7581618000000001
  - *Raison :* Résultats intermédiaires (test 65.6%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_28\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_28\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_28\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_28\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_28\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_28\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_28\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_28\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_28\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_28\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_28\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_28\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:27 UTC
## Itération en cours
### Itération 29
- **Cycle tuning C++ :** 29
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 50.2% | 43.3% | 6.9% | sous_apprentissage |
| mode | 66.6% | 61.1% | 5.5% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (mode) : 1.53 → 0.08
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **facteur_neurones_pmc** (mode) : 0.336 → 1.5
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **facteur_nb_essais_pmc** (mode) : 1.68 → 2.0
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **facteur_kmax_pmc** (mode) : 0.531 → 1.5
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_29\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_29\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_29\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_29\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_29\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_29\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_29\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_29\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_29\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_29\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_29\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_29\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:29 UTC
## Itération en cours
### Itération 30
- **Cycle tuning C++ :** 30
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 48.3% | 43.9% | 4.4% | sous_apprentissage |
| mode | 68.8% | 62.8% | 6.1% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 62.8%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_30\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_30\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_30\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_30\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_30\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_30\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_30\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_30\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_30\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_30\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_30\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_30\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:31 UTC
## Itération en cours
### Itération 31
- **Cycle tuning C++ :** 31
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 49.7% | 43.9% | 5.8% | sous_apprentissage |
| mode | 66.5% | 60.6% | 5.9% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 60.6%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_31\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_31\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_31\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_31\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_31\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_31\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_31\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_31\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_31\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_31\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_31\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_31\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:33 UTC
## Itération en cours
### Itération 32
- **Cycle tuning C++ :** 32
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.6% | 43.3% | 3.3% | sous_apprentissage |
| mode | 68.0% | 62.2% | 5.8% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 1.8 → 0.5
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **facteur_neurones_pmc** (genre) : 0.3 → 0.75
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **facteur_nb_essais_pmc** (genre) : 1.4 → 0.5
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **facteur_kmax_pmc** (genre) : 0.45 → 0.8
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **pmc_essais_binaires** (genre) : True → False
  - *Raison :* Exploration stagnation genre
- **facteur_kmax_pmc** (mode) : 0.8 → 0.8800000000000001
  - *Raison :* Résultats intermédiaires (test 62.2%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_32\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_32\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_32\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_32\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_32\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_32\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_32\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_32\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_32\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_32\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_32\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_32\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:35 UTC
## Itération en cours
### Itération 33
- **Cycle tuning C++ :** 33
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.8% | 41.7% | 4.1% | sous_apprentissage |
| mode | 68.0% | 65.6% | 2.5% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (41.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (41.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (41.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (41.7%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 65.6%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_33\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_33\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_33\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_33\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_33\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_33\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_33\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_33\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_33\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_33\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_33\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_33\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:36 UTC
## Itération en cours
### Itération 34
- **Cycle tuning C++ :** 34
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.6% | 40.0% | 6.6% | sous_apprentissage |
| mode | 66.9% | 62.8% | 4.1% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (40.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (40.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (40.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (40.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (mode) : 1.53 → 0.25
  - *Raison :* Stagnation mode (5 runs) : exploration #1
- **facteur_neurones_pmc** (mode) : 0.336 → 1.35
  - *Raison :* Stagnation mode (5 runs) : exploration #1
- **facteur_nb_essais_pmc** (mode) : 1.68 → 1.6
  - *Raison :* Stagnation mode (5 runs) : exploration #1
- **facteur_kmax_pmc** (mode) : 0.531 → 1.25
  - *Raison :* Stagnation mode (5 runs) : exploration #1
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_34\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_34\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_34\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_34\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_34\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_34\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_34\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_34\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_34\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_34\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_34\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_34\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:38 UTC
## Itération en cours
### Itération 35
- **Cycle tuning C++ :** 35
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 48.4% | 44.4% | 4.0% | sous_apprentissage |
| mode | 68.7% | 67.8% | 0.9% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 67.8%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_35\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_35\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_35\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_35\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_35\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_35\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_35\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_35\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_35\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_35\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_35\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_35\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:40 UTC
## Itération en cours
### Itération 36
- **Cycle tuning C++ :** 36
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.53, neurones=0.336, essais=1.68, kmax=0.5841000000000001

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 47.4% | 43.9% | 3.5% | sous_apprentissage |
| mode | 66.5% | 62.8% | 3.7% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.68 → 2.0
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.5841000000000001 → 0.689238
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.336 → 0.37632000000000004
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.53 → 1.3005
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.689238 → 0.7581618000000001
  - *Raison :* Résultats intermédiaires (test 62.8%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_36\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_36\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_36\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_36\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_36\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_36\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_36\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_36\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_36\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_36\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_36\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_36\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:42 UTC
## Itération en cours
### Itération 37
- **Cycle tuning C++ :** 37
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.0% | 42.8% | 3.3% | sous_apprentissage |
| mode | 69.7% | 62.8% | 6.9% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (mode) : 0.45 → 0.49500000000000005
  - *Raison :* Résultats intermédiaires (test 62.8%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_37\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_37\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_37\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_37\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_37\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_37\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_37\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_37\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_37\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_37\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_37\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_37\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:44 UTC
## Itération en cours
### Itération 38
- **Cycle tuning C++ :** 38
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 48.4% | 45.0% | 3.4% | sous_apprentissage |
| mode | 68.4% | 68.3% | 0.1% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (45.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (45.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (45.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (45.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 68.3%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_38\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_38\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_38\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_38\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_38\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_38\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_38\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_38\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_38\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_38\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_38\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_38\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:46 UTC
## Itération en cours
### Itération 39
- **Cycle tuning C++ :** 39
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.53, neurones=0.336, essais=1.68, kmax=0.5841000000000001

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.6% | 43.9% | 2.7% | sous_apprentissage |
| mode | 68.0% | 63.9% | 4.1% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.68 → 2.0
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.5841000000000001 → 0.689238
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.336 → 0.37632000000000004
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.53 → 1.3005
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (mode) : 1.3005 → 0.08
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **facteur_neurones_pmc** (mode) : 0.37632000000000004 → 1.5
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **facteur_kmax_pmc** (mode) : 0.689238 → 1.5
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_39\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_39\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_39\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_39\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_39\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_39\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_39\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_39\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_39\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_39\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_39\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_39\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:48 UTC
## Itération en cours
### Itération 40
- **Cycle tuning C++ :** 40
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 47.3% | 42.2% | 5.1% | sous_apprentissage |
| mode | 67.6% | 63.3% | 4.3% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 63.3%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_40\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_40\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_40\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_40\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_40\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_40\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_40\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_40\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_40\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_40\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_40\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_40\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:50 UTC
## Itération en cours
### Itération 41
- **Cycle tuning C++ :** 41
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 47.7% | 44.4% | 3.3% | sous_apprentissage |
| mode | 69.5% | 66.1% | 3.4% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 66.1%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_41\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_41\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_41\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_41\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_41\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_41\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_41\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_41\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_41\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_41\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_41\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_41\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:52 UTC
## Itération en cours
### Itération 42
- **Cycle tuning C++ :** 42
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.53, neurones=0.336, essais=1.68, kmax=0.5841000000000001

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 47.6% | 41.1% | 6.5% | sous_apprentissage |
| mode | 66.5% | 61.7% | 4.8% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 1.53 → 0.5
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **facteur_neurones_pmc** (genre) : 0.336 → 0.75
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **facteur_nb_essais_pmc** (genre) : 1.68 → 0.5
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **facteur_kmax_pmc** (genre) : 0.5841000000000001 → 0.8
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **facteur_kmax_pmc** (mode) : 0.8 → 0.8800000000000001
  - *Raison :* Résultats intermédiaires (test 61.7%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_42\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_42\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_42\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_42\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_42\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_42\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_42\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_42\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_42\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_42\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_42\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_42\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:54 UTC
## Itération en cours
### Itération 43
- **Cycle tuning C++ :** 43
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 47.0% | 42.2% | 4.8% | sous_apprentissage |
| mode | 67.7% | 63.3% | 4.4% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 63.3%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_43\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_43\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_43\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_43\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_43\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_43\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_43\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_43\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_43\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_43\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_43\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_43\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 12:55 UTC
## Itération en cours
### Itération 44
- **Cycle tuning C++ :** 44
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.2% | 45.6% | 0.6% | sous_apprentissage |
| mode | 67.6% | 67.2% | 0.4% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (45.6%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (45.6%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (45.6%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (45.6%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (mode) : 1.53 → 0.25
  - *Raison :* Stagnation mode (5 runs) : exploration #1
- **facteur_neurones_pmc** (mode) : 0.336 → 1.35
  - *Raison :* Stagnation mode (5 runs) : exploration #1
- **facteur_nb_essais_pmc** (mode) : 1.68 → 1.6
  - *Raison :* Stagnation mode (5 runs) : exploration #1
- **facteur_kmax_pmc** (mode) : 0.531 → 1.25
  - *Raison :* Stagnation mode (5 runs) : exploration #1

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_44\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_44\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_44\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_44\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_44\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_44\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_44\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_44\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_44\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_44\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_44\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_44\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:08 UTC
## Itération en cours
### Itération 45
- **Cycle tuning C++ :** 45
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.25, neurones=1.35, essais=1.6, kmax=1.25

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 55.6% | 47.8% | 7.9% | sous_apprentissage |
| mode | 66.1% | 60.0% | 6.1% | progres_partiel |

#### Durées C++

- genre : 5.9 min
- mode : 0.8 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.6 → 1.92
  - *Raison :* Précision test faible (47.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 1.25 → 1.4749999999999999
  - *Raison :* Précision test faible (47.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 1.35 → 1.5
  - *Raison :* Précision test faible (47.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 0.25 → 0.2125
  - *Raison :* Précision test faible (47.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 1.4749999999999999 → 1.5
  - *Raison :* Résultats intermédiaires (test 60.0%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_45\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_45\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_45\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_45\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_45\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_45\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_45\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_45\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_45\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_45\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_45\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_45\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:10 UTC
## Itération en cours
### Itération 46
- **Cycle tuning C++ :** 46
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.7% | 43.3% | 3.4% | sous_apprentissage |
| mode | 66.6% | 62.2% | 4.4% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 62.2%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_46\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_46\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_46\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_46\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_46\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_46\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_46\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_46\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_46\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_46\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_46\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_46\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:12 UTC
## Itération en cours
### Itération 47
- **Cycle tuning C++ :** 47
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.6% | 43.3% | 3.3% | sous_apprentissage |
| mode | 67.3% | 60.0% | 7.3% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (mode) : 0.45 → 0.49500000000000005
  - *Raison :* Résultats intermédiaires (test 60.0%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_47\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_47\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_47\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_47\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_47\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_47\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_47\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_47\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_47\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_47\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_47\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_47\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:14 UTC
## Itération en cours
### Itération 48
- **Cycle tuning C++ :** 48
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.6% | 42.2% | 4.4% | sous_apprentissage |
| mode | 69.4% | 61.7% | 7.7% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (42.2%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 61.7%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_48\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_48\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_48\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_48\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_48\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_48\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_48\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_48\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_48\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_48\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_48\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_48\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:16 UTC
## Itération en cours
### Itération 49
- **Cycle tuning C++ :** 49
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 47.0% | 46.1% | 0.9% | sous_apprentissage |
| mode | 66.3% | 61.7% | 4.7% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (46.1%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (46.1%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (46.1%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (46.1%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (mode) : 1.53 → 0.08
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **facteur_neurones_pmc** (mode) : 0.336 → 1.5
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **facteur_nb_essais_pmc** (mode) : 1.68 → 2.0
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **facteur_kmax_pmc** (mode) : 0.531 → 1.5
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_49\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_49\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_49\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_49\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_49\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_49\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_49\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_49\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_49\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_49\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_49\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_49\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:18 UTC
## Itération en cours
### Itération 50
- **Cycle tuning C++ :** 50
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.8% | 44.4% | 1.3% | sous_apprentissage |
| mode | 67.7% | 62.8% | 5.0% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 62.8%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_50\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_50\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_50\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_50\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_50\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_50\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_50\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_50\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_50\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_50\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_50\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_50\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:20 UTC
## Itération en cours
### Itération 51
- **Cycle tuning C++ :** 51
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 48.0% | 43.9% | 4.1% | sous_apprentissage |
| mode | 68.3% | 68.3% | -0.0% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 68.3%) : ajuster finement les hyperparamètres

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_51\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_51\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_51\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_51\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_51\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_51\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_51\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_51\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_51\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_51\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_51\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_51\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:22 UTC
## Itération en cours
### Itération 52
- **Cycle tuning C++ :** 52
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.53, neurones=0.336, essais=1.68, kmax=0.5841000000000001

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.5% | 43.3% | 3.1% | sous_apprentissage |
| mode | 66.8% | 59.4% | 7.3% | progres_partiel |

#### Durées C++

- genre : 0.4 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 1.53 → 0.5
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **facteur_neurones_pmc** (genre) : 0.336 → 0.75
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **facteur_nb_essais_pmc** (genre) : 1.68 → 0.5
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **facteur_kmax_pmc** (genre) : 0.5841000000000001 → 0.8
  - *Raison :* Stagnation genre (5 runs) : exploration #4
- **facteur_kmax_pmc** (mode) : 0.8 → 0.8800000000000001
  - *Raison :* Résultats intermédiaires (test 59.4%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_52\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_52\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_52\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_52\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_52\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_52\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_52\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_52\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_52\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_52\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_52\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_52\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:24 UTC
## Itération en cours
### Itération 53
- **Cycle tuning C++ :** 53
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.3% | 44.4% | 1.9% | sous_apprentissage |
| mode | 67.7% | 60.0% | 7.7% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 60.0%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_53\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_53\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_53\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_53\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_53\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_53\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_53\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_53\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_53\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_53\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_53\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_53\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:25 UTC
## Itération en cours
### Itération 54
- **Cycle tuning C++ :** 54
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.2% | 44.4% | 1.7% | sous_apprentissage |
| mode | 67.0% | 62.8% | 4.3% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (mode) : 1.53 → 0.25
  - *Raison :* Stagnation mode (5 runs) : exploration #1
- **facteur_neurones_pmc** (mode) : 0.336 → 1.35
  - *Raison :* Stagnation mode (5 runs) : exploration #1
- **facteur_nb_essais_pmc** (mode) : 1.68 → 1.6
  - *Raison :* Stagnation mode (5 runs) : exploration #1
- **facteur_kmax_pmc** (mode) : 0.531 → 1.25
  - *Raison :* Stagnation mode (5 runs) : exploration #1
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_54\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_54\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_54\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_54\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_54\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_54\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_54\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_54\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_54\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_54\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_54\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_54\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:27 UTC
## Itération en cours
### Itération 55
- **Cycle tuning C++ :** 55
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.3% | 46.1% | 0.2% | sous_apprentissage |
| mode | 68.0% | 61.7% | 6.3% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (46.1%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (46.1%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (46.1%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (46.1%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 61.7%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_55\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_55\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_55\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_55\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_55\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_55\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_55\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_55\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_55\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_55\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_55\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_55\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:29 UTC
## Itération en cours
### Itération 56
- **Cycle tuning C++ :** 56
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 47.3% | 43.3% | 4.0% | sous_apprentissage |
| mode | 68.6% | 63.9% | 4.7% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.5841000000000001
  - *Raison :* Résultats intermédiaires (test 63.9%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_56\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_56\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_56\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_56\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_56\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_56\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_56\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_56\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_56\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_56\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_56\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_56\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:31 UTC
## Itération en cours
### Itération 57
- **Cycle tuning C++ :** 57
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.6% | 42.8% | 2.8% | sous_apprentissage |
| mode | 67.0% | 62.8% | 4.3% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_kmax_pmc** (mode) : 0.45 → 0.49500000000000005
  - *Raison :* Résultats intermédiaires (test 62.8%) : ajuster finement les hyperparamètres
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_57\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_57\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_57\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_57\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_57\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_57\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_57\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_57\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_57\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_57\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_57\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_57\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:33 UTC
## Itération en cours
### Itération 58
- **Cycle tuning C++ :** 58
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 49.4% | 43.9% | 5.5% | sous_apprentissage |
| mode | 67.2% | 55.0% | 12.2% | sur_apprentissage |

#### Durées C++

- genre : 0.3 min
- mode : 0.1 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (mode) : 0.336 → 0.27552
  - *Raison :* Écart train-test 12.2% : mémorisation train (67.2%) vs test (55.0%)
- **facteur_kmax_pmc** (mode) : 0.531 → 0.46728000000000003
  - *Raison :* Écart train-test 12.2% : mémorisation train (67.2%) vs test (55.0%)
- **facteur_lr_pmc** (mode) : 1.53 → 1.7594999999999998
  - *Raison :* Écart train-test 12.2% : mémorisation train (67.2%) vs test (55.0%)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Régression > 4 pts : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_58\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_58\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_58\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_58\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_58\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_58\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_58\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_58\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_58\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_58\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_58\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_58\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — 899 images (32×32)
Dernière mise à jour : 2026-07-14 13:34 UTC
## Itération en cours
### Itération 59
- **Cycle tuning C++ :** 59
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.5% | 43.9% | 2.6% | sous_apprentissage |
| mode | 66.6% | 66.7% | -0.0% | progres_partiel |

#### Durées C++

- genre : 0.3 min
- mode : 0.2 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (43.9%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (mode) : 1.53 → 0.08
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **facteur_neurones_pmc** (mode) : 0.336 → 1.5
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **facteur_nb_essais_pmc** (mode) : 1.68 → 2.0
  - *Raison :* Stagnation mode (5 runs) : exploration #3
- **facteur_kmax_pmc** (mode) : 0.531 → 1.5
  - *Raison :* Stagnation mode (5 runs) : exploration #3

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_59\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_59\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_59\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_59\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_59\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_59\graphiques\genre\loss_gradient.png`
- `datasets\sujet\optimisation_pmc\iter_59\graphiques\mode\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_59\graphiques\mode\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_59\graphiques\mode\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_59\graphiques\mode\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_59\graphiques\mode\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_59\graphiques\mode\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-15 23:50 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 60
- **Cycle tuning C++ :** 60
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.25, neurones=1.35, essais=1.6, kmax=1.25

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 56.3% | 47.2% | 9.1% | sous_apprentissage |

#### Durées C++

- genre : 6.0 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 0.25 → 0.02
  - *Raison :* Exploration agressive #2 (echapper maximum local)
- **facteur_neurones_pmc** (genre) : 1.35 → 2.0
  - *Raison :* Exploration agressive #2 (echapper maximum local)
- **facteur_nb_essais_pmc** (genre) : 1.6 → 3.0
  - *Raison :* Exploration agressive #2 (echapper maximum local)
- **facteur_kmax_pmc** (genre) : 1.25 → 3.0
  - *Raison :* Exploration agressive #2 (echapper maximum local)
- **pmc_essais_binaires** (genre) : False → True
  - *Raison :* Exploration agressive #2 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_60\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_60\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_60\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_60\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_60\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_60\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 00:26 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 61
- **Cycle tuning C++ :** 61
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.02, neurones=2.0, essais=3.0, kmax=3.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 59.7% | 33.9% | 25.8% | sur_apprentissage |

#### Durées C++

- genre : 30.7 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 0.02 → 2.5
  - *Raison :* Exploration agressive #3 (echapper maximum local)
- **facteur_neurones_pmc** (genre) : 2.0 → 1.8
  - *Raison :* Exploration agressive #3 (echapper maximum local)
- **facteur_nb_essais_pmc** (genre) : 3.0 → 0.1
  - *Raison :* Exploration agressive #3 (echapper maximum local)
- **facteur_kmax_pmc** (genre) : 3.0 → 0.08
  - *Raison :* Exploration agressive #3 (echapper maximum local)
- **pmc_essais_binaires** (genre) : True → False
  - *Raison :* Exploration agressive #3 (echapper maximum local)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 8% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_61\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_61\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_61\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_61\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_61\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_61\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 00:27 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 62
- **Cycle tuning C++ :** 62
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 47.1% | 40.0% | 7.1% | sous_apprentissage |

#### Durées C++

- genre : 0.3 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 1.8 → 0.03
  - *Raison :* Exploration agressive #4 (echapper maximum local)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.1
  - *Raison :* Exploration agressive #4 (echapper maximum local)
- **facteur_nb_essais_pmc** (genre) : 1.4 → 2.5
  - *Raison :* Exploration agressive #4 (echapper maximum local)
- **facteur_kmax_pmc** (genre) : 0.45 → 2.5
  - *Raison :* Exploration agressive #4 (echapper maximum local)
- **pmc_essais_binaires** (genre) : False → True
  - *Raison :* Exploration agressive #4 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_62\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_62\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_62\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_62\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_62\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_62\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 00:29 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 63
- **Cycle tuning C++ :** 63
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.03, neurones=0.1, essais=2.5, kmax=2.5

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 51.7% | 45.0% | 6.7% | sous_apprentissage |

#### Durées C++

- genre : 1.7 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 0.03 → 1.5
  - *Raison :* Exploration agressive #5 (echapper maximum local)
- **facteur_neurones_pmc** (genre) : 0.1 → 0.15
  - *Raison :* Exploration agressive #5 (echapper maximum local)
- **facteur_nb_essais_pmc** (genre) : 2.5 → 2.8
  - *Raison :* Exploration agressive #5 (echapper maximum local)
- **facteur_kmax_pmc** (genre) : 2.5 → 0.12
  - *Raison :* Exploration agressive #5 (echapper maximum local)
- **pmc_essais_binaires** (genre) : True → False
  - *Raison :* Exploration agressive #5 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_63\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_63\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_63\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_63\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_63\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_63\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 00:30 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 64
- **Cycle tuning C++ :** 64
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.5, neurones=0.15, essais=2.8, kmax=0.12

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 48.7% | 40.0% | 8.7% | sous_apprentissage |

#### Durées C++

- genre : 0.5 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 1.5 → 0.06
  - *Raison :* Exploration agressive #6 (echapper maximum local)
- **facteur_neurones_pmc** (genre) : 0.15 → 1.9
  - *Raison :* Exploration agressive #6 (echapper maximum local)
- **facteur_nb_essais_pmc** (genre) : 2.8 → 0.12
  - *Raison :* Exploration agressive #6 (echapper maximum local)
- **facteur_kmax_pmc** (genre) : 0.12 → 2.8
  - *Raison :* Exploration agressive #6 (echapper maximum local)
- **pmc_essais_binaires** (genre) : False → True
  - *Raison :* Exploration agressive #6 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_64\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_64\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_64\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_64\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_64\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_64\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 00:45 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 65
- **Cycle tuning C++ :** 65
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.06, neurones=1.9, essais=0.12, kmax=2.8

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 59.8% | 40.0% | 19.8% | sur_apprentissage |

#### Durées C++

- genre : 10.3 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 0.06 → 2.8
  - *Raison :* Exploration agressive #7 (echapper maximum local)
- **facteur_neurones_pmc** (genre) : 1.9 → 0.5
  - *Raison :* Exploration agressive #7 (echapper maximum local)
- **facteur_nb_essais_pmc** (genre) : 0.12 → 1.5
  - *Raison :* Exploration agressive #7 (echapper maximum local)
- **facteur_kmax_pmc** (genre) : 2.8 → 2.0
  - *Raison :* Exploration agressive #7 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_65\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_65\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_65\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_65\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_65\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_65\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 00:48 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 66
- **Cycle tuning C++ :** 66
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=2.8, neurones=0.5, essais=1.5, kmax=2.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.3% | 43.9% | 1.5% | sous_apprentissage |

#### Durées C++

- genre : 1.7 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 2.8 → 0.04
  - *Raison :* Exploration agressive #8 (echapper maximum local)
- **facteur_neurones_pmc** (genre) : 0.5 → 2.0
  - *Raison :* Exploration agressive #8 (echapper maximum local)
- **facteur_nb_essais_pmc** (genre) : 1.5 → 0.08
  - *Raison :* Exploration agressive #8 (echapper maximum local)
- **facteur_kmax_pmc** (genre) : 2.0 → 0.06
  - *Raison :* Exploration agressive #8 (echapper maximum local)
- **pmc_essais_binaires** (genre) : True → False
  - *Raison :* Exploration agressive #8 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_66\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_66\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_66\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_66\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_66\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_66\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 00:57 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 67
- **Cycle tuning C++ :** 67
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.04, neurones=2.0, essais=0.08, kmax=0.06

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 48.5% | 36.7% | 11.9% | sous_apprentissage |

#### Durées C++

- genre : 4.5 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 0.04 → 2.0
  - *Raison :* Exploration agressive #9 (echapper maximum local)
- **facteur_neurones_pmc** (genre) : 2.0 → 0.08
  - *Raison :* Exploration agressive #9 (echapper maximum local)
- **facteur_nb_essais_pmc** (genre) : 0.08 → 0.15
  - *Raison :* Exploration agressive #9 (echapper maximum local)
- **facteur_kmax_pmc** (genre) : 0.06 → 0.05
  - *Raison :* Exploration agressive #9 (echapper maximum local)
- **pmc_essais_binaires** (genre) : False → True
  - *Raison :* Exploration agressive #9 (echapper maximum local)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 8% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_67\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_67\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_67\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_67\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_67\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_67\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 00:58 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 68
- **Cycle tuning C++ :** 68
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.0% | 41.7% | 4.4% | sous_apprentissage |

#### Durées C++

- genre : 0.3 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 1.8 → 0.02
  - *Raison :* Exploration agressive #10 (echapper maximum local)
- **facteur_neurones_pmc** (genre) : 0.3 → 2.0
  - *Raison :* Exploration agressive #10 (echapper maximum local)
- **facteur_nb_essais_pmc** (genre) : 1.4 → 3.0
  - *Raison :* Exploration agressive #10 (echapper maximum local)
- **facteur_kmax_pmc** (genre) : 0.45 → 3.0
  - *Raison :* Exploration agressive #10 (echapper maximum local)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_68\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_68\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_68\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_68\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_68\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_68\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 11:23 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 69
- **Cycle tuning C++ :** 69
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.5, essais=1.0, kmax=1.2

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 44.5% | 44.4% | 0.1% | sous_apprentissage |

#### Durées C++

- genre : 2.5 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.0 → 1.2
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 1.2 → 1.416
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 1.5 → 1.6800000000000002
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.0 → 0.85
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_69\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_69\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_69\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_69\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_69\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_69\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 11:32 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 70
- **Cycle tuning C++ :** 70
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.85, neurones=1.6800000000000002, essais=1.2, kmax=1.416

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 44.5% | 44.4% | 0.1% | sous_apprentissage |

#### Durées C++

- genre : 4.2 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.2 → 1.44
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 1.416 → 1.67088
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 1.6800000000000002 → 1.8816000000000004
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 0.85 → 0.7224999999999999
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_70\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_70\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_70\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_70\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_70\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_70\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 11:43 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 71
- **Cycle tuning C++ :** 71
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.7224999999999999, neurones=1.8816000000000004, essais=1.44, kmax=1.67088

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 44.8% | 44.4% | 0.3% | sous_apprentissage |

#### Durées C++

- genre : 5.6 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.44 → 1.728
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 1.67088 → 1.9716383999999998
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 1.8816000000000004 → 2.0
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 0.7224999999999999 → 0.6141249999999999
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_71\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_71\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_71\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_71\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_71\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_71\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 12:09 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 72
- **Cycle tuning C++ :** 72
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.6141249999999999, neurones=2.0, essais=1.728, kmax=1.9716383999999998

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 44.8% | 45.6% | -0.8% | sous_apprentissage |

#### Durées C++

- genre : 20.0 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.728 → 2.0736
  - *Raison :* Précision test faible (45.6%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 1.9716383999999998 → 2.3265333119999996
  - *Raison :* Précision test faible (45.6%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 0.6141249999999999 → 0.5220062499999999
  - *Raison :* Précision test faible (45.6%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_72\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_72\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_72\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_72\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_72\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_72\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 12:23 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 73
- **Cycle tuning C++ :** 73
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.5220062499999999, neurones=2.0, essais=2.0736, kmax=2.3265333119999996

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.9% | 43.3% | 2.6% | sous_apprentissage |

#### Durées C++

- genre : 8.7 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 0.5220062499999999 → 1.4
  - *Raison :* Stagnation genre (5 runs) : exploration #11
- **facteur_neurones_pmc** (genre) : 2.0 → 1.5
  - *Raison :* Stagnation genre (5 runs) : exploration #11
- **facteur_nb_essais_pmc** (genre) : 2.0736 → 1.8
  - *Raison :* Stagnation genre (5 runs) : exploration #11
- **facteur_kmax_pmc** (genre) : 2.3265333119999996 → 1.8
  - *Raison :* Stagnation genre (5 runs) : exploration #11
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 4% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_73\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_73\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_73\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_73\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_73\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_73\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 12:25 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 74
- **Cycle tuning C++ :** 74
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.0% | 43.3% | 2.7% | sous_apprentissage |

#### Durées C++

- genre : 0.5 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (43.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 4% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_74\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_74\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_74\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_74\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_74\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_74\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 12:26 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 75
- **Cycle tuning C++ :** 75
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 35.2% | 33.3% | 1.9% | sous_apprentissage |

#### Durées C++

- genre : 0.5 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (33.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (33.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (33.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (33.3%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 4% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_75\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_75\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_75\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_75\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_75\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_75\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 12:28 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 76
- **Cycle tuning C++ :** 76
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.3% | 45.0% | 1.3% | sous_apprentissage |

#### Durées C++

- genre : 0.5 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (45.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (45.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (45.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (45.0%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_76\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_76\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_76\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_76\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_76\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_76\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 12:29 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 77
- **Cycle tuning C++ :** 77
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.53, neurones=0.336, essais=1.68, kmax=0.531

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 44.6% | 44.4% | 0.2% | sous_apprentissage |

#### Durées C++

- genre : 0.6 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.68 → 2.016
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.531 → 0.62658
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.336 → 0.37632000000000004
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.53 → 1.3005
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_77\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_77\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_77\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_77\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_77\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_77\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 12:31 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 78
- **Cycle tuning C++ :** 78
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.3005, neurones=0.37632000000000004, essais=2.016, kmax=0.62658

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.1% | 43.3% | 1.7% | sous_apprentissage |

#### Durées C++

- genre : 0.7 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 1.3005 → 0.35
  - *Raison :* Stagnation genre (5 runs) : exploration #12
- **facteur_neurones_pmc** (genre) : 0.37632000000000004 → 1.6
  - *Raison :* Stagnation genre (5 runs) : exploration #12
- **facteur_nb_essais_pmc** (genre) : 2.016 → 2.5
  - *Raison :* Stagnation genre (5 runs) : exploration #12
- **facteur_kmax_pmc** (genre) : 0.62658 → 2.2
  - *Raison :* Stagnation genre (5 runs) : exploration #12
- **pmc_essais_binaires** (genre) : True → False
  - *Raison :* Stagnation genre (5 runs) : exploration #12
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 4% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_78\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_78\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_78\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_78\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_78\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_78\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 12:32 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 79
- **Cycle tuning C++ :** 79
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.8, neurones=0.3, essais=1.4, kmax=0.45

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 44.9% | 44.4% | 0.5% | sous_apprentissage |

#### Durées C++

- genre : 0.5 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.4 → 1.68
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.45 → 0.531
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.3 → 0.336
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.8 → 1.53
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_79\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_79\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_79\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_79\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_79\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_79\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 13:52 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 80
- **Cycle tuning C++ :** 80
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.53, neurones=0.336, essais=1.68, kmax=0.531

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 45.3% | 44.4% | 0.9% | sous_apprentissage |

#### Durées C++

- genre : 79.0 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 1.68 → 2.016
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.531 → 0.62658
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.336 → 0.37632000000000004
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.53 → 1.3005
  - *Raison :* Précision test faible (44.4%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_80\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_80\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_80\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_80\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_80\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_80\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 13:54 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 81
- **Cycle tuning C++ :** 81
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.3005, neurones=0.37632000000000004, essais=2.016, kmax=0.62658

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 46.6% | 42.8% | 3.8% | sous_apprentissage |

#### Durées C++

- genre : 0.7 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (genre) : 2.016 → 2.4192
  - *Raison :* Précision test faible (42.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_kmax_pmc** (genre) : 0.62658 → 0.7393644
  - *Raison :* Précision test faible (42.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_neurones_pmc** (genre) : 0.37632000000000004 → 0.4214784000000001
  - *Raison :* Précision test faible (42.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **facteur_lr_pmc** (genre) : 1.3005 → 1.1054249999999999
  - *Raison :* Précision test faible (42.8%) sur 180 ex. : augmenter capacité ou budget (lr, neurones, essais, pas)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 4% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_81\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_81\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_81\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_81\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_81\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_81\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 14:25 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 82
- **Cycle tuning C++ :** 82
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 76.9% | 61.7% | 15.2% | objectif_atteint |

#### Durées C++

- genre : 2.8 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (les_deux) : 1.0 → 1.12
  - *Raison :* Aucun signal clair : hausse du budget d'essais

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_82\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_82\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_82\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_82\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_82\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_82\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 14:37 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 83
- **Cycle tuning C++ :** 83
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.0, kmax=1.5

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 81.8% | 68.3% | 13.4% | sur_apprentissage |

#### Durées C++

- genre : 3.2 min

#### Changements prévus pour la prochaine itération

- **facteur_neurones_pmc** (genre) : 1.0 → 0.82
  - *Raison :* Écart train-test 13.4% : mémorisation train (81.8%) vs test (68.3%)
- **facteur_kmax_pmc** (genre) : 1.5 → 1.32
  - *Raison :* Écart train-test 13.4% : mémorisation train (81.8%) vs test (68.3%)
- **facteur_lr_pmc** (genre) : 1.0 → 1.15
  - *Raison :* Écart train-test 13.4% : mémorisation train (81.8%) vs test (68.3%)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_83\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_83\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_83\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_83\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_83\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_83\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 14:46 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 84
- **Cycle tuning C++ :** 84
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.2, kmax=2.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 82.5% | 72.2% | 10.3% | objectif_atteint |

#### Durées C++

- genre : 3.3 min

#### Changements prévus pour la prochaine itération

- **facteur_nb_essais_pmc** (les_deux) : 1.2 → 1.344
  - *Raison :* Aucun signal clair : hausse du budget d'essais

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_84\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_84\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_84\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_84\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_84\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_84\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 15:04 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 85
- **Cycle tuning C++ :** 85
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.0, essais=1.3, kmax=2.5

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 77.7% | 65.6% | 12.2% | sur_apprentissage |

#### Durées C++

- genre : 6.7 min

#### Changements prévus pour la prochaine itération

- **facteur_neurones_pmc** (genre) : 1.0 → 0.82
  - *Raison :* Écart train-test 12.2% : mémorisation train (77.7%) vs test (65.6%)
- **facteur_kmax_pmc** (genre) : 2.5 → 2.2
  - *Raison :* Écart train-test 12.2% : mémorisation train (77.7%) vs test (65.6%)
- **facteur_lr_pmc** (genre) : 1.0 → 1.15
  - *Raison :* Écart train-test 12.2% : mémorisation train (77.7%) vs test (65.6%)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 4% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_85\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_85\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_85\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_85\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_85\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_85\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 15:16 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 86
- **Cycle tuning C++ :** 86
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.75, neurones=1.0, essais=1.2, kmax=2.5

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 78.7% | 64.4% | 14.3% | sur_apprentissage |

#### Durées C++

- genre : 4.9 min

#### Changements prévus pour la prochaine itération

- **facteur_neurones_pmc** (genre) : 1.0 → 0.82
  - *Raison :* Écart train-test 14.3% : mémorisation train (78.7%) vs test (64.4%)
- **facteur_kmax_pmc** (genre) : 2.5 → 2.2
  - *Raison :* Écart train-test 14.3% : mémorisation train (78.7%) vs test (64.4%)
- **facteur_lr_pmc** (genre) : 0.75 → 0.8624999999999999
  - *Raison :* Écart train-test 14.3% : mémorisation train (78.7%) vs test (64.4%)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 4% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_86\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_86\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_86\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_86\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_86\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_86\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 15:33 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 87
- **Cycle tuning C++ :** 87
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.25, essais=1.2, kmax=2.2

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 81.8% | 68.3% | 13.4% | sur_apprentissage |

#### Durées C++

- genre : 8.8 min

#### Changements prévus pour la prochaine itération

- **facteur_neurones_pmc** (genre) : 1.25 → 1.025
  - *Raison :* Écart train-test 13.4% : mémorisation train (81.8%) vs test (68.3%)
- **facteur_kmax_pmc** (genre) : 2.2 → 1.9360000000000002
  - *Raison :* Écart train-test 13.4% : mémorisation train (81.8%) vs test (68.3%)
- **facteur_lr_pmc** (genre) : 1.0 → 1.15
  - *Raison :* Écart train-test 13.4% : mémorisation train (81.8%) vs test (68.3%)

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_87\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_87\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_87\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_87\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_87\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_87\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 15:48 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 88
- **Cycle tuning C++ :** 88
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=0.9, neurones=1.0, essais=1.2, kmax=2.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 80.7% | 64.4% | 16.2% | sur_apprentissage |

#### Durées C++

- genre : 5.5 min

#### Changements prévus pour la prochaine itération

- **facteur_neurones_pmc** (genre) : 1.0 → 0.82
  - *Raison :* Écart train-test 16.2% : mémorisation train (80.7%) vs test (64.4%)
- **facteur_kmax_pmc** (genre) : 2.0 → 1.76
  - *Raison :* Écart train-test 16.2% : mémorisation train (80.7%) vs test (64.4%)
- **facteur_lr_pmc** (genre) : 0.9 → 1.035
  - *Raison :* Écart train-test 16.2% : mémorisation train (80.7%) vs test (64.4%)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 4% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_88\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_88\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_88\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_88\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_88\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_88\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 16:01 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 89
- **Cycle tuning C++ :** 89
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.1, neurones=1.0, essais=1.2, kmax=1.8

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 81.8% | 69.4% | 12.3% | sur_apprentissage |

#### Durées C++

- genre : 6.3 min

#### Changements prévus pour la prochaine itération

- **facteur_lr_pmc** (genre) : 1.1 → 1.0
  - *Raison :* Stagnation genre (5 runs) : exploration #13
- **facteur_neurones_pmc** (genre) : 1.0 → 1.8
  - *Raison :* Stagnation genre (5 runs) : exploration #13
- **facteur_nb_essais_pmc** (genre) : 1.2 → 2.0
  - *Raison :* Stagnation genre (5 runs) : exploration #13
- **facteur_kmax_pmc** (genre) : 1.8 → 2.0
  - *Raison :* Stagnation genre (5 runs) : exploration #13

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_89\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_89\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_89\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_89\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_89\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_89\graphiques\genre\loss_gradient.png`


---

# Optimisation PMC tanh — genre + modes de jeu
Dernière mise à jour : 2026-07-16 16:17 UTC
> Limite méthodologique : 180 ex. test (20 %). Une accuracy élevée ne garantit pas la généralisation.

## Itération en cours
### Itération 90
- **Cycle tuning C++ :** 90
- **Train :** 719 vecteurs | **Test :** 180 vecteurs
- **Hyperparamètres :** lr=1.0, neurones=1.1, essais=1.4, kmax=2.0

#### Métriques

| Cible | Train | Test | Écart | Verdict |
|-------|-------|------|-------|----------|
| genre | 78.9% | 63.9% | 15.0% | sur_apprentissage |

#### Durées C++

- genre : 8.2 min

#### Changements prévus pour la prochaine itération

- **facteur_neurones_pmc** (genre) : 1.1 → 0.902
  - *Raison :* Écart train-test 15.0% : mémorisation train (78.9%) vs test (63.9%)
- **facteur_kmax_pmc** (genre) : 2.0 → 1.76
  - *Raison :* Écart train-test 15.0% : mémorisation train (78.9%) vs test (63.9%)
- **facteur_lr_pmc** (genre) : 1.0 → 1.15
  - *Raison :* Écart train-test 15.0% : mémorisation train (78.9%) vs test (63.9%)
- **rollback** (les_deux) : profil_exploration → meilleur_profil
  - *Raison :* Regression > 4% : retour au meilleur profil connu

#### Graphiques générés

- `datasets\sujet\optimisation_pmc\iter_90\graphiques\genre\convergence_pmc_tanh.png`
- `datasets\sujet\optimisation_pmc\iter_90\graphiques\genre\convergence_perte_vs_test.png`
- `datasets\sujet\optimisation_pmc\iter_90\graphiques\genre\train_vs_test_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_90\graphiques\genre\ecart_generalisation_pmc.png`
- `datasets\sujet\optimisation_pmc\iter_90\graphiques\genre\diagnostic_biasing.png`
- `datasets\sujet\optimisation_pmc\iter_90\graphiques\genre\loss_gradient.png`

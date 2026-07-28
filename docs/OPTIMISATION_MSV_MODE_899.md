# Optimisation SVM (MSV) — mode (899 ex.)

Derniere MAJ : 2026-07-14 21:08 UTC

> 180 ex. test (20 %) — interpreter avec prudence.

### Iteration 1
- Algorithme : **SVM (MSV)** (mode de jeu)
- Cycle : 1
- Train : 93.2% | Test : 69.4% | Ecart : 23.7% | sur_apprentissage
- Duree C++ : 0.6 min
- Changements :
  - facteur_lambda_msv : 1.0 -> 1.5


---

### Iteration 2
- Algorithme : **SVM (MSV)** (mode de jeu)
- Cycle : 2
- Train : 84.8% | Test : 64.4% | Ecart : 20.4% | sur_apprentissage
- Duree C++ : 0.6 min
- Changements :
  - facteur_lambda_msv : 1.5 -> 0.01
  - linear_normalisation_l2 : False -> True


---

### Iteration 3
- Algorithme : **SVM (MSV)** (mode de jeu)
- Cycle : 3
- Train : 87.3% | Test : 75.0% | Ecart : 12.3% | objectif_atteint
- Duree C++ : 0.6 min
- Changements :
  - facteur_lambda_msv : 0.01 -> 0.1
  - linear_normalisation_l2 : True -> False

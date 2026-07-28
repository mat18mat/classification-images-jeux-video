"""Clés standard de `chemins_jeux.txt` (contrat `cpp_lib`)."""

from __future__ import annotations

from pathlib import Path

CLES_STANDARD: tuple[str, ...] = (
    "classification_binaire",
    "regression_diabetes",
    "rbf_regression",
    "pmc_tanh_iris_2d",
    "algorithme_personnalise",
)

NOM_FICHIER = "chemins_jeux.txt"


def lire_chemins_jeux(dossier: Path) -> dict[str, str]:
    """Parse `cle=fichier.csv` (ignore commentaires et lignes vides)."""
    chemin = dossier / NOM_FICHIER
    if not chemin.is_file():
        return {}

    mapping: dict[str, str] = {}
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        texte = ligne.strip()
        if not texte or texte.startswith("#"):
            continue
        if "=" not in texte:
            continue
        cle, valeur = texte.split("=", 1)
        mapping[cle.strip()] = valeur.strip()
    return mapping


def ecrire_chemins_jeux(
    dossier: Path,
    mapping: dict[str, str],
    *,
    cles_ordre: tuple[str, ...] | None = None,
) -> Path:
    """Écrit `chemins_jeux.txt` avec les clés dans l'ordre attendu par le C++."""
    ordre = cles_ordre or CLES_STANDARD
    lignes = ["# genere par api.donnees.chemins_jeux", ""]
    for cle in ordre:
        if cle in mapping:
            lignes.append(f"{cle}={mapping[cle]}")
    for cle, valeur in mapping.items():
        if cle not in ordre:
            lignes.append(f"{cle}={valeur}")

    chemin = dossier / NOM_FICHIER
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return chemin


def assurer_chemins_gameplay(dossier: Path, cible: str) -> Path:
    """Chemins pour entraînement gameplay (fusion_genre / fusion_mode)."""
    nom_csv = f"fusion_{cible}.csv"
    mapping = {cle: nom_csv for cle in CLES_STANDARD}
    return ecrire_chemins_jeux(dossier, mapping)


def assurer_chemins_cas_tests(dossier: Path, csv_principal: str = "cl_synth_simple_cpp.csv") -> Path:
    """Chemins par défaut pour le dossier cas de tests."""
    mapping = {
        "classification_binaire": csv_principal,
        "regression_diabetes": "reg_synth_lin1d_cpp.csv",
        "rbf_regression": "reg_synth_lin1d_cpp.csv",
        "pmc_tanh_iris_2d": csv_principal,
        "algorithme_personnalise": csv_principal,
    }
    return ecrire_chemins_jeux(dossier, mapping)

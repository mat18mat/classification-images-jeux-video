"""Génération de captures gameplay synthétiques pour la démo image (syllabus).

Produit des PNG dans l'arborescence FPS|MOBA|RTS × Solo|Multijoueur avec des
motifs visuels distincts par genre et par mode, puis vectorise via le pipeline
sujet (128×128 → redimensionnement → vecteurs 32/64).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from api.config import DOSSIER_SUJET_BRUTE
from api.donnees.chemins_jeux import assurer_chemins_gameplay
from api.donnees.csv_fusion import synchroniser_fusions
from api.images.vectorisation_sujet import GENRE_MAP, MODE_MAP
from api.services.consolidation_vecteurs import consolider_toutes_resolutions
from api.services.partition_jeu import partitionner_et_sauvegarder
from api.services.resolution_gameplay import ecrire_resolution_active, publier_fichiers_canoniques


@dataclass(frozen=True)
class ResumeJeuSynthetique:
    nb_images: int
    dossier_brut: Path
    par_dossier: dict[str, int]
    resolutions: tuple[int, ...]


_PALETTE_GENRE: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "FPS": ((18, 22, 28), (200, 60, 50)),
    "MOBA": ((24, 48, 72), (90, 180, 120)),
    "RTS": ((58, 42, 28), (120, 150, 70)),
}

_COULEUR_UI_MULTI = (255, 210, 80)
_COULEUR_UI_SOLO = (180, 200, 220)


def _dessiner_fps(draw: ImageDraw.ImageDraw, w: int, h: int, rng: np.random.Generator) -> None:
    cx, cy = w // 2, h // 2
    draw.line([(cx - 12, cy), (cx + 12, cy)], fill=(240, 240, 240), width=2)
    draw.line([(cx, cy - 12), (cx, cy + 12)], fill=(240, 240, 240), width=2)
    draw.rectangle([4, h - 18, w - 4, h - 6], fill=(180, 40, 40))
    for _ in range(6):
        x = int(rng.integers(0, w))
        y = int(rng.integers(0, h // 2))
        draw.ellipse([x, y, x + 3, y + 3], fill=(220, 220, 220))


def _dessiner_moba(draw: ImageDraw.ImageDraw, w: int, h: int, rng: np.random.Generator) -> None:
    draw.rectangle([w - 28, 4, w - 4, 28], outline=(200, 220, 255), width=2)
    draw.line([(8, h - 10), (w - 8, h - 10)], fill=(100, 200, 160), width=3)
    for i in range(4):
        draw.rectangle([6 + i * 14, h - 22, 16 + i * 14, h - 12], fill=(80, 120, 200))
    for _ in range(8):
        x = int(rng.integers(w // 4, 3 * w // 4))
        y = int(rng.integers(h // 4, 3 * h // 4))
        draw.polygon([(x, y - 4), (x + 4, y + 4), (x - 4, y + 4)], fill=(240, 200, 60))


def _dessiner_rts(draw: ImageDraw.ImageDraw, w: int, h: int, rng: np.random.Generator) -> None:
    pas = max(8, w // 8)
    for x in range(0, w, pas):
        draw.line([(x, 0), (x, h)], fill=(70, 90, 50), width=1)
    for y in range(0, h, pas):
        draw.line([(0, y), (w, y)], fill=(70, 90, 50), width=1)
    for _ in range(5):
        bx = int(rng.integers(0, w - pas))
        by = int(rng.integers(0, h - pas))
        draw.rectangle([bx, by, bx + pas - 2, by + pas - 2], fill=(140, 110, 70))


def _dessiner_mode(draw: ImageDraw.ImageDraw, w: int, h: int, mode: str) -> None:
    couleur = _COULEUR_UI_MULTI if mode == "Multijoueur" else _COULEUR_UI_SOLO
    if mode == "Multijoueur":
        for i, nom in enumerate(("P1", "P2", "P3", "P4")):
            draw.text((4, 4 + i * 12), nom, fill=couleur)
        draw.rectangle([w - 20, h // 3, w - 4, 2 * h // 3], outline=couleur, width=1)
    else:
        draw.text((4, 4), "Solo", fill=couleur)
        draw.arc([w // 2 - 20, h // 2 - 20, w // 2 + 20, h // 2 + 20], 200, 340, fill=couleur, width=2)


def generer_capture_synthetique(
    genre: str,
    mode: str,
    *,
    resolution: int = 128,
    graine: int = 0,
) -> Image.Image:
    """Image RGB simulant un screenshot (HUD, palette, bruit léger)."""
    rng = np.random.default_rng(graine)
    fond, accent = _PALETTE_GENRE.get(genre, ((30, 30, 30), (200, 200, 200)))
    tableau = np.zeros((resolution, resolution, 3), dtype=np.uint8)
    tableau[:, :] = fond

    bruit = rng.integers(-12, 13, size=tableau.shape, dtype=np.int16)
    tableau = np.clip(tableau.astype(np.int16) + bruit, 0, 255).astype(np.uint8)

    image = Image.fromarray(tableau, mode="RGB")
    draw = ImageDraw.Draw(image)

    if genre == "FPS":
        _dessiner_fps(draw, resolution, resolution, rng)
    elif genre == "MOBA":
        _dessiner_moba(draw, resolution, resolution, rng)
    else:
        _dessiner_rts(draw, resolution, resolution, rng)

    draw.rectangle([0, 0, resolution - 1, resolution - 1], outline=accent, width=2)
    _dessiner_mode(draw, resolution, resolution, mode)
    return image


def generer_images_synthetiques(
    dossier_brut: Path | None = None,
    *,
    par_classe: int = 20,
    resolution_source: int = 128,
    graine: int = 42,
) -> ResumeJeuSynthetique:
    """Écrit les PNG dans brute/<Genre>/<Mode>/capture_XXX.png."""
    racine = dossier_brut or DOSSIER_SUJET_BRUTE
    compteur = 0
    par_dossier: dict[str, int] = {}
    generateur = np.random.default_rng(graine)

    for genre in GENRE_MAP:
        for mode in MODE_MAP:
            dossier = racine / genre / mode
            dossier.mkdir(parents=True, exist_ok=True)
            for index in range(par_classe):
                graine_image = int(generateur.integers(0, 2**31 - 1))
                image = generer_capture_synthetique(
                    genre,
                    mode,
                    resolution=resolution_source,
                    graine=graine_image + index,
                )
                chemin = dossier / f"capture_{index:03d}.png"
                image.save(chemin, format="PNG")
                compteur += 1
            par_dossier[f"{genre}/{mode}"] = par_classe

    return ResumeJeuSynthetique(
        nb_images=compteur,
        dossier_brut=racine,
        par_dossier=par_dossier,
        resolutions=(32, 64),
    )


def _vectoriser_depuis_png(dossier_brut: Path, resolution: int) -> None:
    from api.images.vectorisation_sujet import image_vers_vecteur_sujet

    dossier_vecteurs = dossier_brut / "vecteurs" / str(resolution)
    dossier_vecteurs.mkdir(parents=True, exist_ok=True)

    for chemin_png in sorted(dossier_brut.rglob("*.png")):
        if "vecteurs" in chemin_png.parts:
            continue
        relatif = chemin_png.relative_to(dossier_brut)
        if len(relatif.parts) < 3:
            continue
        genre, mode = relatif.parts[0], relatif.parts[1]
        destination = dossier_vecteurs / genre / mode / f"{chemin_png.stem}.npy"
        destination.parent.mkdir(parents=True, exist_ok=True)
        vecteur = image_vers_vecteur_sujet(chemin_png, resolution=resolution)
        np.save(destination, vecteur)


def preparer_jeu_gameplay_complet(
    dossier_brut: Path | None = None,
    *,
    par_classe: int = 20,
    resolutions: tuple[int, ...] = (32, 64),
    graine: int = 42,
) -> ResumeJeuSynthetique:
    """
    Pipeline E2E : PNG synthétiques → vecteurs → fusion CSV → partition 80/20.
    """
    racine = dossier_brut or DOSSIER_SUJET_BRUTE
    resume = generer_images_synthetiques(
        racine,
        par_classe=par_classe,
        graine=graine,
    )

    for resolution in resolutions:
        _vectoriser_depuis_png(racine, resolution)

    consolider_toutes_resolutions(racine, resolutions=resolutions, forcer=True)
    ecrire_resolution_active(resolutions[0])
    publier_fichiers_canoniques(racine, resolutions[0])

    y_genre = np.load(racine / "vecteurs" / str(resolutions[0]) / "y_genre.npy")
    partitionner_et_sauvegarder(racine, y_genre)
    synchroniser_fusions(racine, cible="genre")
    synchroniser_fusions(racine, cible="mode")
    assurer_chemins_gameplay(racine, "genre")
    assurer_chemins_gameplay(racine, "mode")

    return resume

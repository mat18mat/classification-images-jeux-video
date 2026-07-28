"""Réexport inférence gameplay (couche services)."""

from api.cpp.inference import PredictionImage, classifier_fichier_image, classifier_vecteur

__all__ = ["PredictionImage", "classifier_fichier_image", "classifier_vecteur"]

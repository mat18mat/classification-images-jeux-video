"""
Lib Python du projet : lien entre `cpp_lib`, les scripts de vectorisation et le reste.

Usage depuis la racine du dépôt :

    from api.config import s_assurer_racine_dans_path
    s_assurer_racine_dans_path()
    from api.services.entrainement import entrainer_modele
    from api.modeles import TypeModele
"""

from api.config import racine_projet, s_assurer_racine_dans_path
from api.modeles import TypeModele
from api.registre_algorithmes import AlgorithmeMl, libelles_pour_client, lister_algorithmes

__all__ = [
    "AlgorithmeMl",
    "TypeModele",
    "lister_algorithmes",
    "libelles_pour_client",
    "racine_projet",
    "s_assurer_racine_dans_path",
]

__version__ = "0.1.0"

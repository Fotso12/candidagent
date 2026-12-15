"""Règles déterministes qui ne dépendent pas du modèle.

Ces fonctions servent de garde-fou : même si le modèle se trompe, une compétence
n'est jamais déclarée « présente » si elle n'apparaît pas dans le CV.
"""

import re
import unicodedata


def normaliser(texte: str) -> str:
    """Minuscules, sans accents, ponctuation réduite à des espaces."""
    sans_accents = unicodedata.normalize("NFKD", texte)
    sans_accents = "".join(c for c in sans_accents if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9+#.]+", " ", sans_accents.lower()).strip()


def apparait_dans(competence: str, texte: str) -> bool:
    """Vrai si la compétence apparaît comme un mot ou une expression entière du texte.

    Une précision entre parenthèses est ignorée :
    « LangGraph (multi-agents) » cherche « LangGraph ».
    """
    cible = normaliser(re.sub(r"\(.*?\)", " ", competence))
    if not cible:
        return False
    motif = r"(?<![a-z0-9+#])" + re.escape(cible) + r"(?![a-z0-9+#])"
    return re.search(motif, normaliser(texte)) is not None

# Importation des dictionnaires de langues depuis les modules
from modules.lang_fr import LANG_FR
from modules.lang_en import LANG_EN
from modules.lang_zh import LANG_ZH
from modules.lang_pt import LANG_PT

# Agrégation de toutes les traductions dans un dictionnaire global
TRANSLATIONS = {
    # Langue française
    'fr': LANG_FR,
    # Langue anglaise
    'en': LANG_EN,
    # Langue chinoise
    'zh': LANG_ZH,
    # Langue portugaise
    'pt': LANG_PT
}

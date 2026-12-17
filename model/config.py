
from pathlib import Path

# Racine du projet
BASE_DIR = Path(__file__).resolve().parent.parent

# Répertoires
RAW_DIR = BASE_DIR / "01_DONNEES_BRUTES"
PREPROCESSED_DIR = BASE_DIR / "02_DONNEES_PRETRAITEES"
ANALYSIS_DIR = BASE_DIR / "03_ANALYSES"
RESULTS_DIR = BASE_DIR / "04_RESULTATS"
DOCUMENTATION_DIR = BASE_DIR / "05_DOCUMENTATION"

# Données administratives
ADMIN_DIR = RAW_DIR / "ADMINISTRATION" / "mdg_admin_boundaries"

REGION_SOURCE = ADMIN_DIR / "mdg_admin1.shp"
DISTRICTS_SOURCE = ADMIN_DIR / "mdg_admin2.shp"

ARRONDISSEMENTS_FILE = (
    PREPROCESSED_DIR / "VECTEUR" /
    "arrondissements_antananarivo.gpkg"
)

CUA_FILE = (
    PREPROCESSED_DIR / "VECTEUR" /
    "cua_antananarivo.gpkg"
)

# Données raster
MNT_SOURCE = RAW_DIR / "MNT" / "SRTM_reprojetté_Antananarivo.tif"

MNT_CUA = (
    PREPROCESSED_DIR / "RASTER" /
    "MNT_CUA_Antananarivo.tif"
)

# Système de coordonnées
TARGET_CRS = "EPSG:29702"

# Identifiants des six arrondissements
ARRONDISSEMENTS_CODES = [
    "MDG.001.008",
    "MDG.001.009",
    "MDG.001.010",
    "MDG.001.011",
    "MDG.001.012",
    "MDG.001.013",
]

# Création des répertoires de travail
for directory in [
    PREPROCESSED_DIR / "RASTER",
    PREPROCESSED_DIR / "VECTEUR",
    ANALYSIS_DIR,
    RESULTS_DIR / "CARTES",
    RESULTS_DIR / "STATISTIQUES",
    DOCUMENTATION_DIR,
]:
    directory.mkdir(parents=True, exist_ok=True)

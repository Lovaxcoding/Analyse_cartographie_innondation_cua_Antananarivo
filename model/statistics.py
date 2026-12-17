
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = (
    BASE_DIR
    / "04_RESULTATS"
    / "STATISTIQUES"
    / "statistiques_susceptibilite.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "04_RESULTATS"
    / "STATISTIQUES"
    / "repartition_classes_susceptibilite.png"
)

# Couleurs identiques à celles de la carte QGIS
COLORS = [
    "#2E8B57",  # Très faible
    "#A8C95A",  # Faible
    "#F5D547",  # Modérée
    "#F28C28",  # Forte
    "#C62828",  # Très forte
]

# ==================================================
# LECTURE DES DONNÉES
# ==================================================

df = pd.read_csv(
    CSV_FILE,
    sep=";",
    decimal=",",
    encoding="utf-8-sig"
)

df["Classe"] = pd.to_numeric(df["Classe"])
df["Pourcentage"] = pd.to_numeric(df["Pourcentage"])
df["Superficie_km2"] = pd.to_numeric(df["Superficie_km2"])

df = df.sort_values("Classe")

# Vérification
print("\n=== RÉPARTITION DE LA SUSCEPTIBILITÉ ===")
print(df[["Nom", "Pourcentage", "Superficie_km2"]].to_string(index=False))

# ==================================================
# CRÉATION DU GRAPHIQUE
# ==================================================

plt.rcParams["font.family"] = "DejaVu Sans"

fig, ax = plt.subplots(figsize=(11, 6.5))

x = np.arange(len(df))

bars = ax.bar(
    x,
    df["Pourcentage"],
    color=COLORS,
    width=0.62,
    edgecolor="#333333",
    linewidth=0.7
)

# Valeurs au-dessus des barres
for i, bar in enumerate(bars):
    percentage = df.iloc[i]["Pourcentage"]
    area = df.iloc[i]["Superficie_km2"]

    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.8,
        f"{percentage:.2f} %\n{area:.2f} km²",
        ha="center",
        va="bottom",
        fontsize=9,
        fontweight="bold"
    )

# ==================================================
# MISE EN FORME
# ==================================================

ax.set_title(
    "Répartition spatiale des classes de susceptibilité",
    fontsize=15,
    fontweight="bold",
    pad=20
)

ax.set_xlabel(
    "Classes de susceptibilité",
    fontsize=11,
    labelpad=12
)

ax.set_ylabel(
    "Superficie relative (%)",
    fontsize=11,
    labelpad=12
)

ax.set_xticks(x)
ax.set_xticklabels(
    df["Nom"],
    fontsize=10
)

ax.set_ylim(
    0,
    max(df["Pourcentage"]) * 1.25
)

ax.grid(
    axis="y",
    linestyle="--",
    alpha=0.35
)

ax.set_axisbelow(True)

# Suppression des bordures supérieures et droites
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# ==================================================
# EXPORT
# ==================================================

plt.tight_layout()

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

plt.savefig(
    OUTPUT_FILE,
    dpi=300,
    bbox_inches="tight",
    facecolor="white"
)

print("\n[OK] Graphique généré :", OUTPUT_FILE)

plt.show()

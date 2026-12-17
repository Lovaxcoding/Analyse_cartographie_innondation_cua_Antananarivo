import csv
import numpy as np
import rasterio

from model.config import ANALYSIS_DIR, RESULTS_DIR


INPUT_RASTER = (
    ANALYSIS_DIR / "RASTER" /
    "INDICE_SUSCEPTIBILITE_CONTINU.tif"
)

OUTPUT_RASTER = (
    ANALYSIS_DIR / "RASTER" /
    "SUSCEPTIBILITE_INONDATION.tif"
)

OUTPUT_CSV = (
    RESULTS_DIR / "STATISTIQUES" /
    "statistiques_susceptibilite.csv"
)

# Seuils de classification
BREAKS = [1.8, 2.6, 3.4, 4.2]

CLASS_NAMES = {
    1: "Tres faible",
    2: "Faible",
    3: "Moderee",
    4: "Forte",
    5: "Tres forte",
}


def classify_susceptibility():
    print("\n=== CLASSIFICATION DE LA SUSCEPTIBILITE ===")

    if not INPUT_RASTER.exists():
        raise FileNotFoundError(
            f"Raster introuvable : {INPUT_RASTER}"
        )

    with rasterio.open(INPUT_RASTER) as src:

        data = src.read(1, masked=True)
        valid_mask = ~np.ma.getmaskarray(data)
        values = data.data[valid_mask]

        # Vérification des valeurs
        if not np.all(np.isfinite(values)):
            raise ValueError(
                "Le raster contient des valeurs non finies."
            )

        # Classification en cinq classes
        classified = np.zeros(data.shape, dtype=np.uint8)

# Classe 1 : 1.0 <= indice < 1.8
        classified[valid_mask & (data.data < 1.8)] = 1

# Classe 2 : 1.8 <= indice < 2.6
        classified[
            valid_mask & (data.data >= 1.8) & (data.data < 2.6)
        ] = 2

# Classe 3 : 2.6 <= indice < 3.4
        classified[
            valid_mask & (data.data >= 2.6) & (data.data < 3.4)
        ] = 3

# Classe 4 : 3.4 <= indice < 4.2
        classified[
            valid_mask & (data.data >= 3.4) & (data.data < 4.2)
        ] = 4

# Classe 5 : 4.2 <= indice <= 5.0
        classified[
            valid_mask & (data.data >= 4.2)
        ] = 5

        # Création d'un profil raster propre
        profile = {
            "driver": "GTiff",
            "height": src.height,
            "width": src.width,
            "count": 1,
            "dtype": "uint8",
            "crs": src.crs,
            "transform": src.transform,
            "nodata": 0,
            "compress": "DEFLATE",
            "tiled": True,
            "blockxsize": 256,
            "blockysize": 256,
        }

        pixel_area_km2 = abs(
            src.transform.a * src.transform.e
            - src.transform.b * src.transform.d
        ) / 1_000_000

    # Export du raster classé
    with rasterio.open(OUTPUT_RASTER, "w", **profile) as dst:
        dst.write(classified, 1)

    print(f"[OK] Raster exporte : {OUTPUT_RASTER}")

    # ========================================================
    # STATISTIQUES
    # ========================================================

    total = int(valid_mask.sum())
    statistics = []

    print("\n=== STATISTIQUES PAR CLASSE ===")

    for class_id, class_name in CLASS_NAMES.items():

        count = int(np.count_nonzero(classified == class_id))
        percentage = count / total * 100
        area_km2 = count * pixel_area_km2

        statistics.append({
            "classe": class_id,
            "nom": class_name,
            "cellules": count,
            "pourcentage": percentage,
            "superficie_km2": area_km2,
        })

        print(
            f"Classe {class_id} - {class_name:12s} | "
            f"{count:7d} cellules | "
            f"{percentage:6.2f} % | "
            f"{area_km2:7.2f} km²"
        )

    # Export CSV
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file, delimiter=";")

        writer.writerow([
            "Classe",
            "Nom",
            "Cellules",
            "Pourcentage",
            "Superficie_km2",
        ])

        for item in statistics:
            writer.writerow([
                item["classe"],
                item["nom"],
                item["cellules"],
                f"{item['pourcentage']:.2f}".replace(".", ","),
                f"{item['superficie_km2']:.2f}".replace(".", ","),
            ])

    print(f"\n[OK] Statistiques exportees : {OUTPUT_CSV}")
    print(f"[OK] Total : {total} cellules valides")
    print("\n=== CLASSIFICATION TERMINEE ===")


# ============================================================
# EXECUTION
# ============================================================

if __name__ == "__main__":
    classify_susceptibility()

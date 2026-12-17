
import geopandas as gpd
import rasterio

from rasterio.mask import mask
from shapely.geometry import mapping

from .config import (
    ARRONDISSEMENTS_FILE,
    ARRONDISSEMENTS_CODES,
    CUA_FILE,
    MNT_SOURCE,
    MNT_CUA,
    TARGET_CRS,
)


def load_arrondissements():
    """Charge les six arrondissements d'Antananarivo."""

    if not ARRONDISSEMENTS_FILE.exists():
        raise FileNotFoundError(ARRONDISSEMENTS_FILE)

    gdf = gpd.read_file(ARRONDISSEMENTS_FILE)

    if gdf.empty:
        raise ValueError("La couche des arrondissements est vide.")

    if "adm2_pcode" not in gdf.columns:
        raise ValueError("Champ adm2_pcode introuvable.")

    if len(gdf) != 6:
        raise ValueError(
            f"6 arrondissements attendus, {len(gdf)} trouvés."
        )

    if set(gdf["adm2_pcode"]) != set(ARRONDISSEMENTS_CODES):
        raise ValueError("Les codes des arrondissements sont incorrects.")

    if gdf.crs is None:
        raise ValueError("Le système de coordonnées est absent.")

    if gdf.crs.to_string() != TARGET_CRS:
        gdf = gdf.to_crs(TARGET_CRS)

    if not gdf.geometry.is_valid.all():
        raise ValueError("Une ou plusieurs géométries sont invalides.")

    print(f"[OK] {len(gdf)} arrondissements chargés.")

    return gdf


def merge_arrondissements(gdf):
    """Fusionne les six arrondissements en une seule géométrie."""

    merged_geometry = gdf.geometry.union_all()

    if merged_geometry.is_empty:
        raise ValueError("La géométrie fusionnée est vide.")

    if not merged_geometry.is_valid:
        raise ValueError("La géométrie fusionnée est invalide.")

    cua = gpd.GeoDataFrame(
        {"nom": ["Commune urbaine d'Antananarivo"]},
        geometry=[merged_geometry],
        crs=gdf.crs,
    )

    cua.to_file(CUA_FILE, driver="GPKG", index=False)

    print("[OK] Limite CUA exportée :", CUA_FILE)

    return cua


def clip_mnt(cua):
    """Découpe le MNT avec la limite de la CUA."""

    if not MNT_SOURCE.exists():
        raise FileNotFoundError(MNT_SOURCE)

    with rasterio.open(MNT_SOURCE) as src:

        if src.crs is None:
            raise ValueError("Le MNT ne possède pas de CRS.")

        cua_raster = cua.to_crs(src.crs)

        geometries = [
            mapping(geometry)
            for geometry in cua_raster.geometry
        ]

        out_image, out_transform = mask(
            src,
            geometries,
            crop=True,
            nodata=-9999,
            filled=True,
        )

        out_meta = src.meta.copy()

        out_meta.update({
            "driver": "GTiff",
            "height": out_image.shape[1],
            "width": out_image.shape[2],
            "transform": out_transform,
            "nodata": -9999,
            "compress": "deflate",
        })

        with rasterio.open(MNT_CUA, "w", **out_meta) as dst:
            dst.write(out_image)

    print("[OK] MNT découpé :", MNT_CUA)


def validate_mnt():
    """Contrôle les caractéristiques du MNT découpé."""

    with rasterio.open(MNT_CUA) as src:

        print("\n--- VALIDATION DU MNT ---")
        print("CRS :", src.crs)
        print("Dimensions :", src.width, "x", src.height)
        print("Résolution :", src.res)
        print("NoData :", src.nodata)

        band = src.read(1, masked=True)

        if band.count() == 0:
            raise ValueError("Le MNT ne contient aucune donnée valide.")

        print("Altitude minimale :", float(band.min()))
        print("Altitude maximale :", float(band.max()))
        print("Altitude moyenne :", float(band.mean()))

        print("[OK] MNT validé.")


def run_preprocessing():
    """Exécute le pipeline de prétraitement."""

    print("=== PRÉTRAITEMENT GÉOSPATIAL ===")

    arrondissements = load_arrondissements()

    cua = merge_arrondissements(arrondissements)

    clip_mnt(cua)

    validate_mnt()

    print("\n=== PRÉTRAITEMENT TERMINÉ ===")

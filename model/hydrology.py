
import numpy as np
import rasterio

from pysheds.grid import Grid

from .config import MNT_SOURCE, ANALYSIS_DIR


HYDRO_DIR = ANALYSIS_DIR / "RASTER"

MNT_FILLED = HYDRO_DIR / "MNT_FILLED.tif"
FLOW_DIRECTION = HYDRO_DIR / "FLOW_DIRECTION.tif"
FLOW_ACCUMULATION = HYDRO_DIR / "FLOW_ACCUMULATION.tif"

D8_CODES = np.array(
    [1, 2, 4, 8, 16, 32, 64, 128],
    dtype=np.uint8,
)


# Compatibilité PySheds avec NumPy récent
if not hasattr(np, "in1d"):
    np.in1d = np.isin


def prepare_directories():
    HYDRO_DIR.mkdir(parents=True, exist_ok=True)


def load_dem():
    if not MNT_SOURCE.exists():
        raise FileNotFoundError(MNT_SOURCE)

    grid = Grid.from_raster(str(MNT_SOURCE))
    dem = grid.read_raster(str(MNT_SOURCE))

    print("[OK] MNT source chargé.")
    print("Dimensions :", dem.shape)

    return grid, dem


def fill_depressions(grid, dem):
    print("\n--- CORRECTION DU MNT ---")

    pit_filled = grid.fill_pits(dem)
    depression_filled = grid.fill_depressions(pit_filled)
    filled_dem = grid.resolve_flats(depression_filled)

    print("[OK] Dépressions et surfaces planes traitées.")

    return filled_dem


def calculate_flow_direction(grid, dem):
    print("\n--- DIRECTION DES ÉCOULEMENTS ---")

    flow_direction = grid.flowdir(
        dem,
        routing="d8",
        nodata_out=0,
    )

    direction_array = np.asarray(flow_direction)

    invalid = ~np.isin(direction_array, D8_CODES)

    print("[OK] Direction des écoulements calculée.")
    print("[INFO] Cellules sans direction D8 :", int(invalid.sum()))

    # Conserver le Raster PySheds original.
    # Il sera utilisé pour calculer l'accumulation.

    return flow_direction


def calculate_flow_accumulation(grid, flow_direction):
    print("\n--- ACCUMULATION DES ÉCOULEMENTS ---")

    accumulation = grid.accumulation(
        flow_direction,
        routing="d8",
        nodata_out=0,
    )

    print("[OK] Accumulation des écoulements calculée.")

    return accumulation


def export_pysheds_raster(grid, data, output_path, dtype, nodata):
    grid.to_raster(
        data,
        str(output_path),
        dtype=dtype,
        nodata=nodata,
        apply_input_mask=True,
        apply_output_mask=True,
    )

    print("[OK] Export :", output_path.name)



def export_array_raster(data, output_path, dtype, nodata, valid_mask):
    with rasterio.open(MNT_SOURCE) as src:
        profile = src.profile.copy()

        # Supprimer les paramètres de tuilage hérités
        profile.pop("blockxsize", None)
        profile.pop("blockysize", None)

        profile.update(
            driver="GTiff",
            dtype=dtype,
            nodata=nodata,
            compress="DEFLATE",
            tiled=False,
        )

        array = np.asarray(data).copy()

        if array.shape != (src.height, src.width):
            raise ValueError(
                f"Dimensions incompatibles pour {output_path.name}"
            )

        if valid_mask.shape != array.shape:
            raise ValueError("Masque et raster de dimensions différentes.")

        array[~valid_mask] = nodata

        with rasterio.open(output_path, "w", **profile) as dst:
            dst.write(array.astype(dtype), 1)

    print("[OK] Export :", output_path.name)

def export_flow_direction(flow_direction):
    direction_array = np.asarray(flow_direction).copy()

    with rasterio.open(MNT_SOURCE) as src:
        source_valid = src.read_masks(1) > 0

    # Seules les huit directions D8 sont conservées.
    valid_directions = (
        source_valid &
        np.isin(direction_array, D8_CODES)
    )

    direction_array[~valid_directions] = 0

    export_array_raster(
        direction_array,
        FLOW_DIRECTION,
        "uint8",
        0,
        valid_directions,
    )

    print(
        "[INFO] Directions D8 conservées :",
        int(valid_directions.sum()),
    )
    print(
        "[INFO] Cellules sans direction :",
        int((~valid_directions).sum()),
    )


def export_flow_accumulation(accumulation):
    accumulation_array = np.ma.asarray(accumulation)

    with rasterio.open(MNT_SOURCE) as src:
        source_valid = src.read_masks(1) > 0

    accumulation_data = accumulation_array.filled(-9999).copy()

    valid_accumulation = (
        source_valid &
        ~np.ma.getmaskarray(accumulation_array) &
        np.isfinite(accumulation_data)
    )

    export_array_raster(
        accumulation_data,
        FLOW_ACCUMULATION,
        "float32",
        -9999,
        valid_accumulation,
    )


def validate_raster(path):
    with rasterio.open(path) as src:
        band = src.read(1, masked=True)

        print("\n--- VALIDATION :", path.name, "---")
        print("Dimensions :", src.width, "x", src.height)
        print("CRS :", src.crs)
        print("Résolution :", src.res)
        print("NoData :", src.nodata)
        print("Pixels valides :", band.count())
        print("Pixels masqués :", np.ma.count_masked(band))

        if band.count() == 0:
            raise ValueError(f"Aucune donnée valide dans {path.name}")

        print("Minimum :", float(band.min()))
        print("Maximum :", float(band.max()))
        print("Moyenne :", float(band.mean()))

        print("[OK] Raster valide.")


def run_hydrology():
    print("=== ANALYSE HYDROLOGIQUE ===")

    prepare_directories()

    grid, dem = load_dem()

    # 1. Correction du MNT
    filled_dem = fill_depressions(grid, dem)

    export_pysheds_raster(
        grid,
        filled_dem,
        MNT_FILLED,
        "float32",
        -32767,
    )

    # 2. Direction des écoulements
    flow_direction = calculate_flow_direction(
        grid,
        filled_dem,
    )

    export_flow_direction(flow_direction)

    # 3. Accumulation des écoulements
    flow_accumulation = calculate_flow_accumulation(
        grid,
        flow_direction,
    )

    export_flow_accumulation(flow_accumulation)

    # 4. Validation
    validate_raster(MNT_FILLED)
    validate_raster(FLOW_DIRECTION)
    validate_raster(FLOW_ACCUMULATION)

    print("\n=== ANALYSE HYDROLOGIQUE TERMINÉE ===")


if __name__ == "__main__":
    run_hydrology()

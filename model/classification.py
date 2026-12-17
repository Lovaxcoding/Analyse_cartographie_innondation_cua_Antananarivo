
import numpy as np
import rasterio
from pathlib import Path

directory = Path("03_ANALYSES/RASTER")

source = directory / "DISTANCE_RESEAU_10000_CUA.tif"
destination = directory / "DISTANCE_CLASSEE.tif"

with rasterio.open(source) as src:
    distance = src.read(1)

    valid = (
        (distance != src.nodata)
        & np.isfinite(distance)
        & (distance >= 0)
    )

    classified = np.zeros(
        distance.shape,
        dtype=np.uint8
    )

    # Classes de susceptibilité
    classified[valid & (distance <= 319.29)] = 5

    classified[
        valid & (distance > 319.29) & (distance <= 845.84)
    ] = 4

    classified[
        valid & (distance > 845.84) & (distance <= 1585.98)
    ] = 3

    classified[
        valid & (distance > 1585.98) & (distance <= 2365.28)
    ] = 2

    classified[valid & (distance > 2365.28)] = 1

    profile = src.profile.copy()
    profile.update(
        dtype="uint8",
        count=1,
        nodata=0,
        compress="DEFLATE",
        tiled=False
    )

    with rasterio.open(destination, "w", **profile) as dst:
        dst.write(classified, 1)

    print("=== CLASSIFICATION DES DISTANCES ===")

    for c in range(1, 6):
        count = np.count_nonzero(classified == c)
        percentage = count / np.count_nonzero(valid) * 100

        print(
            f"Classe {c} : {count:,} pixels "
            f"({percentage:.2f} %)"
        )

    print(f"\n[OK] Export : {destination}")

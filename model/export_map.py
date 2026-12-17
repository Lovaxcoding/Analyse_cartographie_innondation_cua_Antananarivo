from pathlib import Path

from qgis.core import (
    QgsApplication,
    QgsProject,
    QgsPrintLayout,
    QgsLayoutSize,
    QgsLayoutPoint,
    QgsLayoutItemMap,
    QgsLayoutItemLabel,
    QgsLayoutItemLegend,
    QgsLayoutExporter,
    QgsUnitTypes,
    QgsLayoutItemPage,
)
from qgis.PyQt.QtGui import QFont, QColor
from qgis.PyQt.QtCore import Qt

BASE = Path(__file__).resolve().parent.parent
PROJECT_FILE = BASE / "Innondation_projet.qgz"
OUTPUT_DIR = BASE / "04_RESULTATS" / "CARTES"

app = QgsApplication([], False)
app.initQgis()

project = QgsProject.instance()

if not project.read(str(PROJECT_FILE)):
    raise RuntimeError("Impossible de charger le projet QGIS.")

layout = QgsPrintLayout(project)
layout.initializeDefaults()
layout.setName("Carte de susceptibilité - A4")

page = layout.pageCollection().pages()[0]
page.setPageSize(
    "A4",
    QgsLayoutItemPage.Orientation.Landscape
)

# Fond blanc
page.setBackgroundColor(QColor("white"))

# Titre
title = QgsLayoutItemLabel(layout)
title.setText(
    "CARTE DE SUSCEPTIBILITÉ AUX INONDATIONS\n"
    "Commune Urbaine d'Antananarivo"
)
title.setFont(QFont("Arial", 17, QFont.Bold))
title.setHAlign(Qt.AlignHCenter)
title.setVAlign(Qt.AlignVCenter)
layout.addLayoutItem(title)
title.attemptMove(QgsLayoutPoint(10, 7))
title.attemptResize(QgsLayoutSize(277, 18))

# Carte principale
map_item = QgsLayoutItemMap(layout)
layout.addLayoutItem(map_item)
map_item.attemptMove(QgsLayoutPoint(10, 30))
map_item.attemptResize(QgsLayoutSize(185, 165))

susceptibility = project.mapLayersByName(
    "SUSCEPTIBILITE_INONDATION"
)[0]

map_item.setCrs(susceptibility.crs())
map_item.setLayers([
    project.mapLayersByName("mdg_admin3")[0],
    project.mapLayersByName("cua_antananarivo")[0],
    susceptibility,
])
map_item.setKeepLayerSet(True)

extent = susceptibility.extent()
extent.scale(1.08)
map_item.zoomToExtent(extent)
map_item.setFrameEnabled(True)

# Légende
legend_title = QgsLayoutItemLabel(layout)
legend_title.setText("NIVEAU DE SUSCEPTIBILITÉ")
legend_title.setFont(QFont("Arial", 10, QFont.Bold))
layout.addLayoutItem(legend_title)
legend_title.attemptMove(QgsLayoutPoint(205, 35))
legend_title.attemptResize(QgsLayoutSize(75, 10))

legend = QgsLayoutItemLegend(layout)
layout.addLayoutItem(legend)
legend.setTitle("")
legend.setAutoUpdateModel(False)
legend.attemptMove(QgsLayoutPoint(205, 48))
legend.attemptResize(QgsLayoutSize(75, 75))

# Informations méthodologiques
info = QgsLayoutItemLabel(layout)
info.setText(
    "MÉTHODOLOGIE\n"
    "Analyse multicritère fondée sur :\n"
    "• la pente du terrain ;\n"
    "• la proximité du drainage modélisé ;\n"
    "• la hauteur au-dessus du drainage (HAND).\n\n"
    "Pondérations : HAND 50 %, distance 30 %, pente 20 %.\n\n"
    "Les classes indiquent une susceptibilité relative.\n"
    "Elles ne représentent pas des profondeurs d'eau\n"
    "ni une simulation d'inondation."
)
info.setFont(QFont("Arial", 8))
layout.addLayoutItem(info)
info.attemptMove(QgsLayoutPoint(205, 130))
info.attemptResize(QgsLayoutSize(75, 65))

# Sources et système de coordonnées
footer = QgsLayoutItemLabel(layout)
footer.setText(
    "Sources : MNT SRTM, limites administratives HDX/OCHA, "
    "réseau de drainage modélisé.\n"
    "Système de coordonnées : EPSG:29702 | "
    "Réalisation : décembre 2026"
)
footer.setFont(QFont("Arial", 7))
footer.setHAlign(Qt.AlignLeft)
layout.addLayoutItem(footer)
footer.attemptMove(QgsLayoutPoint(10, 200))
footer.attemptResize(QgsLayoutSize(277, 12))

# Enregistrement du layout dans le projet en mémoire
project.layoutManager().addLayout(layout)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

exporter = QgsLayoutExporter(layout)

settings = QgsLayoutExporter.ImageExportSettings()
settings.dpi = 300

png_path = str(OUTPUT_DIR / "carte_susceptibilite_A4.png")
svg_path = str(OUTPUT_DIR / "carte_susceptibilite_A4.svg")

png_result = exporter.exportToImage(png_path, settings)
svg_result = exporter.exportToSvg(
    svg_path,
    QgsLayoutExporter.SvgExportSettings()
)

print("Export PNG :", png_result)
print("Export SVG :", svg_result)
print("Fichiers enregistrés dans :", OUTPUT_DIR)

app.exitQgis()
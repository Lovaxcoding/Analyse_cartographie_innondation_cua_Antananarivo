# 🌊 Cartographie de la susceptibilité aux inondations — Antananarivo

## Présentation

Ce projet consiste à analyser et cartographier les zones potentiellement susceptibles aux inondations dans la région d'Antananarivo, à Madagascar.

L'étude repose sur l'exploitation de données géospatiales ouvertes, l'analyse topographique et hydrologique ainsi que la combinaison de plusieurs indicateurs spatiaux dans un modèle de susceptibilité.

## Objectifs

- Identifier les secteurs présentant une susceptibilité élevée aux inondations.
- Exploiter un modèle numérique de terrain (MNT) SRTM.
- Analyser les caractéristiques topographiques et hydrologiques du territoire.
- Produire une carte thématique facilitant la compréhension de la distribution spatiale du risque potentiel.

## Technologies et outils

- **QGIS** : traitement et visualisation des données géographiques.
- **Python** : automatisation et analyses géospatiales.
- **GDAL / Rasterio** : traitement des données raster.
- **PySheds** : analyses hydrologiques.
- **SRTM** : données d'altitude.
- **Données administratives Madagascar** : délimitation géographique.

## Organisation du projet

```text
INONDATION_ANTANANARIVO/
├── 01_DONNEES_BRUTES/
│   ├── ADMINISTRATION/
│   ├── HYDROGRAPHIE/
│   ├── MNT/
│   ├── POPULATION/
│   └── SATELLITES/
├── 02_DONNEES_PRETRAITEES/
│   ├── RASTER/
│   └── VECTEUR/
├── 03_ANALYSES/
├── 04_RESULTATS/
│   ├── CARTES/
│   └── STATISTIQUES/
├── 05_DOCUMENTATION/
├── reports/
└── Innondation_projet.qgz
```

## Résultats attendus

- Carte de susceptibilité aux inondations.
- Identification des zones de susceptibilité faible, moyenne et élevée.
- Indicateurs et statistiques spatiales.
- Documentation de la méthodologie et des traitements réalisés.

## Avertissement méthodologique

La carte produite représente une estimation de la susceptibilité spatiale aux inondations à partir des données et indicateurs disponibles. Elle ne constitue pas une prévision en temps réel ni une délimitation officielle des zones inondables.

## Contexte académique

Projet réalisé dans le cadre d'un travail universitaire en géomatique, portant sur l'analyse spatiale et la cartographie des phénomènes d'inondation à Madagascar.

---

**Statut :** Projet académique en cours de réalisation.  
**Zone d'étude :** Antananarivo, Madagascar.

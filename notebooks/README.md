# Notebooks

Add the Colab notebooks (`.ipynb`) for the full pipeline here, in running order, for example:

1. Landsat export from Google Earth Engine (LST, NDVI, NDBI, NDWI)
2. Planet mosaic clipping and grid alignment
3. Reference labelling and spatial-block split
4. Random Forest training, cross-validation and held-out test
5. Aggregation to 30 m and heat analysis
6. Priority score, clustering and desk-validation sheet

The notebooks were written for Google Colab with the project folder at `/content/drive/MyDrive/Project/`. Outside Colab, point that path at this repository's `data/` folder. Clear notebook outputs before committing if they contain imagery.

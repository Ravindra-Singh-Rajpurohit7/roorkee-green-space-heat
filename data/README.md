# Input files

Copy these files from the project Drive folder into this `data/` folder. The three files below are small derived products and are meant to be committed.

Needed by `src/reproduce_metrics.py`:

* `test_predictions.csv`  (columns: id, y, x, set, source, strategy, label, skipped, block, pred)
* `roorkee_fractions_final_30m.tif`  (bands: green, built, bare, water fractions on the 30 m grid)
* `roorkee_landsat_v2_may2026.tif`  (bands: LST, NDVI, NDBI, NDWI, N_obs)

Used by the notebooks. Large or Planet-derived files are listed in `.gitignore` and are not committed; share them through GitHub Releases or Git LFS only if the Planet licence allows:

* `labelled_points_final.csv`, `points_v2.json`, `labels_v2.json`, `corrections.json`
* `roorkee_aoi.geojson`, `valid_mask_5m_v2.npy`
* `roorkee_planet_rgb_5m.tif`, `rf_final.joblib`
* `roorkee_classified_final_5m.tif`, `roorkee_confidence_final_5m.tif`
* `priority_clusters_final.csv`, `cluster_feasibility_template.csv` (filled desk-validation sheet)

# Green spaces and urban heat in Roorkee

![Python](https://img.shields.io/badge/python-3.11-blue)
![Docker](https://img.shields.io/badge/docker-reproducible-2496ED)
![License](https://img.shields.io/badge/code-MIT-green)

**AI-Based Identification of Green Spaces and Their Optimization for Urban Heat Mitigation, using Planet imagery.**
A case study of Roorkee, India (171 km², May 2026).

We map vegetation, built-up land and bare ground from 5 m Planet RGB imagery with a Random Forest, relate the resulting green fraction to Landsat land surface temperature (LST), and rank hot, low-green urban clusters as candidates for greening. Every accuracy number comes from a spatially separated test set, and the priority list was checked by hand against imagery.

![Methodology overview](assets/methodology.png)

## Key results

| Question | Result |
|---|---|
| How accurate is the land-cover map? | **81.3%** on 150 spatially separated test points (95% CI 74.7 to 87.3%) |
| Per-class F1 | vegetation **0.87**, bare/other **0.82**, built-up **0.69** (weakest) |
| Does more green mean a cooler surface? | Yes, as an association: Pearson **r = −0.60** over 189,414 cells of 30 m |
| How large is the effect? | about **−0.33 °C per +10 percentage points** of green fraction (95% CI −0.36 to −0.31) |
| Inside the urban core? | r = −0.38, slope −0.27 °C per +10 pp (built fraction within 450 m ≥ 0.3) |
| Where to green first? | Top 10% of urban cells = **422 ha in 130 clusters**; the ten largest hold 69% |
| Are the top clusters real? | Desk check of the top 8: **4 genuine, 1 partly valid, 3 probable false positives** |

Land-cover shares of the study area: vegetation 32.6%, built-up 21.7%, bare/other 45.2%, water 0.6%. Bare/other is large because May fields are harvested and dry.

<p align="center">
  <img src="assets/classified_map.png" width="48%" alt="5 m land-cover map of Roorkee">
  <img src="assets/confusion_matrix.png" width="48%" alt="Confusion matrix on the held-out test set">
</p>

![Green fraction vs land surface temperature](assets/green_vs_lst.png)

## How it works

1. **Data.** Planet Basemap (Global Monthly, Visual RGB, May 2026, about 5 m); Landsat 8/9 Collection 2 Level-2 through Google Earth Engine for LST, NDVI, NDBI and NDWI (cloud-masked); Sentinel-2 (28 May 2026) for visual validation only.
2. **One shared grid.** The Landsat layers define a 30 m grid (490 × 411 cells, EPSG:32643). The Planet mosaic is clipped to the same extent at 5 m (2940 × 2466 pixels), so each 30 m cell holds exactly 6 × 6 Planet pixels and the 5 m map aggregates to class fractions by block averaging, with no interpolation.
3. **Labels.** 520 points labelled by visual interpretation (370 train, 150 test). Each training label is extended to a 5 × 5 pixel patch.
4. **Honest validation.** Points are split by 2 km spatial blocks with a 300 m buffer, model choices use spatial cross-validation on the training data, and the frozen test set is scored once.
5. **Classifier.** Random Forest (300 trees, balanced class weights) on 12 RGB-derived features: R, G, B, ExG, GRVI, brightness, texture at 5, 15 and 45 px, and neighbourhood means.
6. **Heat analysis.** Pearson r and linear slope of LST on green fraction with block-bootstrap intervals, for all cells and an urban subset, with the urban threshold varied from 0.2 to 0.4 and a repeat at 90 m to respect the native 100 m thermal resolution.
7. **Priority screen.** Score = mean percentile rank of LST, (1 − green fraction) and NDBI over urban cells; the top 10% are merged by binary dilation and connected-component labelling, then ranked by area.

## What we tested, including what did not work

- **Mixed-pixel explanation for weak built-up accuracy: not supported.** Wrongly classified built-up points had lower local texture than correct ones (22.9 vs 29.0). Errors do follow model confidence (52.6% error in the lowest-confidence quartile, about 9% in the top two), and the main confusion is built-up versus bare ground, which look alike in RGB.
- **Adding Landsat NDVI, NDBI and NDWI as features:** cross-validation accuracy rose from 0.819 to 0.832, but held-out test accuracy fell from 81.3% to 76.7%. Both gaps are within the noise of 150 test points, so the RGB-only model was kept, which also keeps the Landsat NDVI comparison independent of the classifier.
- **Fresh 64-point check: 89.8% (CI 81.9 to 96.1%).** Reported as supplementary only, because it is small, area-weighted toward easy classes and not a strict spatial test.
- **Priority clusters 4, 6 and 7** turned out to be farmland where dry May soil resembles built surfaces in RGB.

## Limitations

- RGB Visual mosaic only: no near-infrared band and no calibrated reflectance.
- 150 test points: wide intervals, and built-up (26 test points) is the most uncertain class.
- LST is surface temperature, not air temperature; its native resolution is 100 m; one month (May 2026).
- The green–temperature relation is an association, not proof of cause, and the priority score is a relative screen with no cooling estimate.
- Desk validation used imagery only; there was no field visit.
- Validated in Roorkee only. The workflow should transfer to other cities, but the trained model should be re-checked on local labels before use elsewhere.

## Reproduce the headline numbers

```bash
git clone https://github.com/<your-username>/roorkee-green-space-heat.git
cd roorkee-green-space-heat
docker build -t roorkee-green .
docker run --rm -v "$(pwd)/results:/app/results" roorkee-green
```

Without Docker: `pip install -r requirements.txt && bash run_all.sh`.

The script reads three small derived files from `data/` (see [`data/README.md`](data/README.md)) and writes `results/reproduced_metrics.json`. Expected output: test accuracy 81.3%, F1 0.87 / 0.69 / 0.82, r ≈ −0.60 and slope ≈ −0.33 °C per +10 pp.

## Repository layout

```
.
├── src/reproduce_metrics.py   headline accuracy and heat statistics
├── notebooks/                 Colab notebooks for the full pipeline
├── data/                      small derived inputs (see data/README.md)
├── results/                   output of the reproduction script
├── assets/                    figures used in this README
├── docs/LLM_log.pdf           log of the AI assistance used in the project
├── Dockerfile, requirements.txt, run_all.sh
└── CITATION.cff, LICENSE
```

## Data sources and licences

- Planet Labs PBC, Basemaps, May 2026, used under the Planet Education and Research programme. **Raw Planet imagery is not redistributed here.**
- USGS Landsat 8/9 Collection 2 Level-2 (public domain), accessed through Google Earth Engine.
- Copernicus Sentinel-2 (28 May 2026), used for visual validation only.
- The code is released under the MIT licence. Please check Planet's terms before reusing any Planet-derived imagery.

## Use of AI assistance

An AI assistant (Claude) was used for coding help, debugging, and drafting. The labelling, the validation design, the choice to keep the RGB-only model, the desk review of the priority clusters and the interpretation of results were our own decisions. The prompt and answer log is in [`docs/LLM_log.pdf`](docs/LLM_log.pdf).

## Team

Rahul Kumar Meena, Rajat Muradya, Ravindra Singh Rajpurohit, Rishabh Yadav, Ritesh Rauta, Ronit Garg.
Guide: Prof. Prakhar Misra. October 2026.

## Citation

See [`CITATION.cff`](CITATION.cff).

# E3WS at a station with a failed horizontal channel (EC.ISPT, 2014): code, results and models

Supplementary archive for the manuscript "E3WS at a Station with a Failed Horizontal Channel:
Isla de la Plata, Ecuador" (H. A. Raulino, P. Lara, C. A. R. Fernandes), submitted to Seismica.

Live repository: https://github.com/rickalves/E3WS (branch `experimentos`, folder
`experimentos/exp02_ispt_2014`). This archive is a static snapshot of that folder; the exact
commit is in `COMMIT.txt`.

DOI of this record (all versions): https://doi.org/10.5281/zenodo.25301618

## Files

### `E3WS_ISPT2014_code_results.zip`

| Folder | Content |
|---|---|
| `scripts/` | Python scripts for every step: data inventory, noise-day selection, feature extraction, detector training (`treinar_DET.py`), day-long processing (`e3ws_dia.py`), evaluation against the catalog and figures |
| `functions/` | E3WS helper functions used by the scripts (from the E3WS repository) |
| `pz/` | Instrument responses of ISPT used in 2014 |
| `treino_DET/saved_models/` | The two retrained E3WS detectors (XGBoost, `.joblib`): NZ (vertical and north channels) and 3C |
| `treino_DET/pb_index_*.csv` | Feature index files of E3WS |
| `results/` | Detections per day (`det_YYYYDDD.csv`), probability and pick checks, logs, detection rates, metrics used in the paper (`metricas_artigo.json`), the IG-EPN catalog subset within 200 km of ISPT, ISC and USGS catalog queries, dead-channel and data-coverage tables, and figures |
| `paper/` | LaTeX sources, figures and the scripts that produce each figure and number of the manuscript |
| `GUIA.md`, `DIARIO.md`, `CONCEITOS.md` | Step-by-step guide to reproduce the work, research log and concepts (in Portuguese) |

### `E3WS_ISPT2014_noise_features.zip` (if present)

E3WS features (10 s windows sliding by 2 s) computed from the ISPT noise days of 2014 used to
train the detectors. One CSV per day. These features are derived from the IG-EPN waveforms.

## Data not included

- **ISPT waveforms (network EC).** Station ISPT is operated by the Instituto Geofisico de la
  Escuela Politecnica Nacional (IG-EPN). Its waveforms are not distributed through public FDSN
  data centres and are not redistributed here; they can be requested from IG-EPN.
- **Earthquake feature set and original E3WS models.** Distributed with E3WS
  (Lara et al., 2023, https://doi.org/10.1029/2023JB026575).

## Reproducing

Follow `GUIA.md`. The scripts expect the ISPT day files in the SeisComP/SDS-like layout
`2014/EC/ISPT/<channel>.D/EC.ISPT..<channel>.D.2014.<day>`.

## Use of AI tools

Claude (Anthropic) was used through Claude Code to help write scripts, trace numbers to their
sources and draft text. It did not produce or alter data. All results were checked by the authors.

## License

CC BY 4.0, the same license as the E3WS repository.

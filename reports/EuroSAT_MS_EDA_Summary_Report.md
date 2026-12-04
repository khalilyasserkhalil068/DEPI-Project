# EuroSAT-MS Stage 1 EDA

- Dataset location: `data/raw/EuroSAT_MS/EuroSAT_MS`
- TIFF images discovered: 27,000
- Valid unique images: 27,000
- Invalid/unreadable images: 0
- Duplicate content groups: 0
- Expected shape and type: `(13, 64, 64)`, `uint16`

## Class distribution

| Class | Images | Share |
|---|---:|---:|
| AnnualCrop | 3,000 | 11.11% |
| Forest | 3,000 | 11.11% |
| HerbaceousVegetation | 3,000 | 11.11% |
| Highway | 2,500 | 9.26% |
| Industrial | 2,500 | 9.26% |
| Pasture | 2,000 | 7.41% |
| PermanentCrop | 2,500 | 9.26% |
| Residential | 3,000 | 11.11% |
| River | 2,500 | 9.26% |
| SeaLake | 3,000 | 11.11% |

## Existing stratified manifests

| Split | Rows |
|---|---:|
| train | 18,900 |
| validation | 4,050 |
| test | 4,050 |

RGB uses B4/B3/B2. NDVI uses B8 and B4. Spectral signatures summarize up to 100 valid images per class.

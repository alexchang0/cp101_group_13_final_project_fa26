# CYPLAN 101 Final Project

**Identifying Flood Risk Reduction from Marshes — San Francisco Bay Area**

## Research Question

How does modeled wave attenuation vary across tidal marshes in the San Francisco Bay Area, and how do these patterns spatially relate to shoreline community vulnerability?

## 1. Getting Started

Clone the repository:

```sh
git clone https://github.com/alexchang0/cp101_group_13_final_project_fa26.git
cd cp101_group_13_final_project_fa26
```

### Requirements

- Python 3.12
- Git
- Raw datasets (see Section 2)

Python 3.12 is required for compatibility with the project's dependencies, including Rasterio 1.5.2.

## 2. Raw Data Setup

Raw source data are excluded from Git due to file size limitations. A fresh clone does not contain `data/raw/`. Do not commit raw datasets to GitHub.

### Recommended: Download All Datasets

1. Download `raw.zip` from our [Google Drive folder](https://drive.google.com/drive/folders/1QnaMeTZ5n4VgfJnbUcf0XkPHmH2FnAhk?usp=sharing).
2. Extract the archive directly into the repository's `data/` directory.
3. Verify that the resulting folder is `data/raw/`, not `data/raw/raw/`.

Download the ZIP file itself rather than the entire Google Drive folder to avoid additional timestamped folders and split downloads.

The archive is intended to provide all five required datasets organized according to the paths expected by the analysis pipeline.

### Expected Directory Structure

```text
data/
└── raw/
    ├── BHM2020/
    │   └── BHM2020_v1_3/
    │       └── BHM2020_v1_3.gdb/
    ├── Baylands_Resilience_Metrics_v1_2.gdb/
    ├── e221c89f-01bd-4e37-a742-31a7735df244.gdb/
    ├── SFBayShoreInventory_SFEI_2016_0/
    │   └── ESRI ArcGIS/
    │       └── SFBayShoreInventory__SFEI_2016.gdb/
    └── SFEI_BayShoreInventory_BHM2020update_v1/
        └── SFEI_BayShoreInventory_BHM2020update_v1.gdb/
```

Each `.gdb` is a directory containing multiple geodatabase files. Keep its contents together and preserve the required directory names.

### Alternative: Download from Original Sources

The datasets can also be downloaded individually from their original sources and extracted to the following repository-relative paths.

| Dataset | Download Source | Required Geodatabase Path |
|---|---|---|
| Baylands Habitat Map 2020 v1.3 | [SFEI / WRMP](https://www.sfei.org/data/baylands-habitat-map-2020-bhm-2020-version-13-gis-data) | `data/raw/BHM2020/BHM2020_v1_3/BHM2020_v1_3.gdb` |
| Baylands Resilience Metrics v1.2 | [SFEI](https://www.sfei.org/data/baylands-resilience-metrics) | `data/raw/Baylands_Resilience_Metrics_v1_2.gdb` |
| Community Vulnerability (BCDC 2020) | [CA Open Data](https://data.ca.gov/@san-francisco-bay-conservation-and-development-commission/community-vulnerability-bcdc-2020) | `data/raw/e221c89f-01bd-4e37-a742-31a7735df244.gdb` |
| SF Bay Shore Inventory (SFEI 2016) | [SFEI GIS Data](https://www.sfei.org/data/sf-bay-shore-inventory-gis-data) | `data/raw/SFBayShoreInventory_SFEI_2016_0/ESRI ArcGIS/SFBayShoreInventory__SFEI_2016.gdb` |
| SF Bay Shore Inventory BHM2020 Update | [SFEI GIS Data](https://www.sfei.org/data/sf-bay-shore-inventory-gis-data) | `data/raw/SFEI_BayShoreInventory_BHM2020update_v1/SFEI_BayShoreInventory_BHM2020update_v1.gdb` |

For the Community Vulnerability dataset, select **Download → File Geodatabase**. Keep the original directory name, `e221c89f-01bd-4e37-a742-31a7735df244.gdb`.

## 3. Environment Setup

Run all commands from the repository root, where `requirements.txt` and `src/` are located.

### macOS / Linux

Verify that Python 3.12 is installed:

```sh
python3.12 --version
```

Create a virtual environment and install dependencies:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

### Windows (PowerShell)

Verify that Python 3.12 is installed:

```powershell
py -3.12 --version
```

If Python 3.12 is not installed, download it from the [official Python website](https://www.python.org/downloads/) or install it using:

```powershell
winget install -e --id Python.Python.3.12
```

Restart your terminal after installation.

Create a virtual environment and install dependencies:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Ensure that all dependencies are installed successfully before continuing.

## 4. Run the Analysis Pipeline

From the repository root, run the full pipeline with the Python environment installed for this project:

```sh
.venv/bin/python main.py
```

On Windows PowerShell, run `main.py` with the project environment:

```powershell
.\.venv\Scripts\python.exe main.py
```

## 5. Workflow and Outputs

### Step 1: Data Cleaning

**Script:** `src/clean_data.py`

Reads raw inputs and rebuilds GeoParquet files under `data/processed/`. Raw files are not modified. The Community Vulnerability layer is copied to GeoParquet without changing its attributes or geometry.

**Outputs:**

- Cleaned geospatial datasets in `data/processed/`

### Step 2: Wave Attenuation

**Script:** `src/wave_attenuation.py`

Calculates wave attenuation for each modeled marsh as the difference between the modeled 100-year wave height offshore and at the back of the marsh, following SFEI's definition.

**Outputs:**

- `outputs/tables/wave_attenuation_*.csv`
- `outputs/figures/wave_attenuation_by_subembayment.png`
- `data/processed/wave_attenuation.parquet`

### Step 3: Shoreline Communities

**Script:** `src/shoreline_communities.py`

Identifies block groups within 1 km of the shoreline and assigns each block group the average attenuation of modeled marshes within 1 km (0 if none), a marsh group, and its closest part of the Bay.

**Outputs:**

- `outputs/tables/shoreline_communities.csv`
- `data/processed/shoreline_communities.parquet`

### Step 4: Community Comparison

**Script:** `src/compare_communities.py`

Compares demographics, social vulnerability, and flood exposure across marsh groups and parts of the Bay.

**Outputs:**

- `outputs/tables/community_comparison*.csv`
- `outputs/tables/homes_exposed_by_water_level.csv`
- Three charts in `outputs/figures/`

### Step 5: Marsh Protection by Vulnerability

**Script:** `src/vulnerability_by_marsh.py`

Compares marsh protection and flood exposure for high vulnerability communities and everyone else, and tests how the results change with a different marsh distance.

**Outputs:**

- `outputs/tables/protection_by_vulnerability.csv`
- `outputs/tables/distance_check.csv`
- `outputs/figures/protection_by_vulnerability.png`

### Step 6: Priority Index

**Script:** `src/priority_index.py`

Flags communities that are flood exposed, socially vulnerable, and receive less than half the wave cut.

**Outputs:**

- `outputs/tables/priority_communities*.csv`
- Priority index chart in `outputs/figures/`

### Step 7: Tidal Marsh Map

**Script:** `src/map_tidal_marsh.py`

Maps every tidal marsh and the mapped shoreline around the Bay.

**Output:**

- `outputs/figures/tidal_marsh_shoreline_map.png`

### Step 8: Interactive Wave Attenuation Map

**Script:** `src/map_wave_attenuation.py`

Generates an interactive map of marsh wave attenuation using Lonboard.

**Output:**

- `outputs/maps/marsh_wave_attenuation_map.html`

### Step 9: Animated Flood Exposure Map

**Script:** `src/map_flood_exposure.py`

Generates an animated flood exposure map using Plotly.

**Outputs:**

- `outputs/maps/flood_exposure_animation.html`
- `outputs/tables/people_flooding_by_protection.csv`

## 6. Repository Structure

The repository should have the following structure after completing the setup and running the analysis pipeline:

```text
cp101_group_13_final_project_fa26/
├── data/
│   ├── raw/
│   └── processed/
├── outputs/
│   ├── figures/
│   ├── maps/
│   └── tables/
├── src/
│   ├── clean_data.py
│   ├── wave_attenuation.py
│   ├── shoreline_communities.py
│   ├── compare_communities.py
│   ├── vulnerability_by_marsh.py
│   ├── priority_index.py
│   ├── map_tidal_marsh.py
│   ├── map_wave_attenuation.py
│   └── map_flood_exposure.py
├── .gitignore
├── index.html
├── main.py
├── README.md
└── requirements.txt
```

### Output Directories

| Directory | Description |
|---|---|
| `data/raw/` | Original geospatial datasets |
| `data/processed/` | Cleaned and processed GeoParquet datasets |
| `outputs/figures/` | Generated charts and visualizations |
| `outputs/maps/` | Interactive HTML maps |
| `outputs/tables/` | CSV analysis results |
| `src/` | Data processing, analysis, and visualization scripts |

Raw datasets and local virtual environments should not be committed to GitHub.

## 7. Troubleshooting

### Python Command Not Recognized

Ensure Python 3.12 is installed and restart your terminal.

Windows users should use `py -3.12` rather than `python3.12`. If the Python launcher is unavailable, ensure it is installed or use the executable for your Python 3.12 installation.

### No Matching Distribution Found for Rasterio

Rasterio 1.5.2 requires Python 3.12 or newer. This project uses Python 3.12.

If an existing virtual environment was created using Python 3.11 or earlier, delete and recreate it using Python 3.12.

### ModuleNotFoundError

Ensure all dependencies were successfully installed using the virtual environment's Python executable.

Do not proceed with the analysis if dependency installation fails.

### Raw Dataset Not Found

Verify that:

- `raw.zip` has been fully extracted.
- The extracted datasets are located inside `data/raw/`.
- All five geodatabases match the paths listed in Section 2.
- There are no additional timestamped wrapper folders.
- The geodatabase directories contain their original files.

The current analysis scripts expect extracted geodatabase directories rather than ZIP archives.

### requirements.txt or Python Script Not Found

Ensure that your terminal is located in the repository root rather than its parent directory.

### Virtual Environment Path Not Recognized

Virtual environment executable paths differ by operating system:

| Operating System | Python Executable |
|---|---|
| macOS / Linux | `.venv/bin/python` |
| Windows | `.\.venv\Scripts\python.exe` |

Use the commands corresponding to your operating system.

## 8. Earlier Exploratory Scripts

The following scripts were used during earlier stages of the project and are not part of the main analysis pipeline:

- `src/inspect_data.py`
- `src/plot_marsh_area_by_class.py`
- `src/plot_shoreline_by_marsh_proximity.py`
- `src/plot_wave_height_by_connectivity.py`
- `src/analyze_community_vulnerability.py` (reads `data/processed/cleaned_community_vulnerability.parquet`)

## 9. Reproducibility

To reproduce the analysis from a fresh clone:

1. Clone the repository.
2. Download and extract the consolidated raw data archive.
3. Install Python 3.12 and create a virtual environment.
4. Install the dependencies listed in `requirements.txt`.
5. Run `main.py`, which runs the nine analysis scripts in order.
6. Review the generated tables, figures, and interactive maps in `outputs/`.

The original data sources and required dataset versions are documented in Section 2 to support transparency and reproducibility.

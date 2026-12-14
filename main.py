#!/usr/bin/env python3
"""Run the complete analysis pipeline (used by the website)"""

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
PIPELINE = [
    "clean_data.py",
    "wave_attenuation.py",
    "shoreline_communities.py",
    "compare_communities.py",
    "vulnerability_by_marsh.py",
    "priority_index.py",
    "map_tidal_marsh.py",
    "map_wave_attenuation.py",
    "map_flood_exposure.py",
]


def main() -> None:
    for step, script in enumerate(PIPELINE, start=1):
        script_path = ROOT / "src" / script
        print(f"\n[{step}/{len(PIPELINE)}] Running {script}", flush=True)
        subprocess.run([sys.executable, str(script_path)], cwd=ROOT, check=True)

    print("\nAnalysis pipeline completed successfully.")


if __name__ == "__main__":
    main()

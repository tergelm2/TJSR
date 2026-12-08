import subprocess
import sys

STEPS = [
    "download_acs.py",
    "acs_cdc.py",
    "hash.py",
    "quality.py",
    "epa_fips.py",
    "integrate.py",
    "post_quality.py",
    "build_sample.py",
    "analyze.py",
]


def main():
    for step in STEPS:
        print(f"\n=== {step} ===", flush=True)
        subprocess.run([sys.executable, step], check=True)
    print("\nAll steps finished.")


if __name__ == "__main__":
    main()

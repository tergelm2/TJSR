import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from acs_cdc import RAW, verify_download


FILENAME = "acsdt5y2023-b17001.dat"


def main():
    manifest = json.loads((RAW / "sources.json").read_text(encoding="utf-8"))
    source = next(file for file in manifest["files"] if file["filename"] == FILENAME)
    destination = RAW / FILENAME
    if destination.exists():
        verify_download(destination, source)
        print(f"Already verified {destination}")
        return

    with TemporaryDirectory(dir=RAW, prefix=".acs-download-") as directory:
        temporary_file = Path(directory) / FILENAME
        with urlopen(source["box_download_url"], timeout=60) as response:
            with temporary_file.open("wb") as output:
                shutil.copyfileobj(response, output)
        verify_download(temporary_file, source)
        temporary_file.replace(destination)
    print(f"Downloaded and verified {destination}")


if __name__ == "__main__":
    main()

"""Download the Copenhagen tablet spectra into this folder, write them as one CSV, and check it.

M. Dyrby, S. B. Engelsen, L. Nørgaard, M. Bruhn, and L. Lundsberg-Nielsen, "Chemometric
Quantitation of the Active Substance (Containing C≡N) in a Pharmaceutical Tablet Using
Near-Infrared (NIR) Transmittance and NIR FT-Raman Spectra", Applied Spectroscopy 56, 579 (2002),
doi:10.1366/0003702021955358. The data are distributed by the University of Copenhagen
chemometrics group as Tablets.zip, linked from https://ucphchemometrics.com/tablet/. The
group's data page says its material "is available for public use" and names no licence, so the
course does not copy the file into the repository: each student downloads it once, here, and
git ignores it.

The notebook runs this script in its first section with

    %run data/fetch_tablets.py

It downloads the zip only if tablets.csv is not already here, checks the zip's SHA-256 against
the value recorded on 2026-11-28, reads the NIR table from the MATLAB file inside it, writes
tablets.csv into this folder, and deletes the zip. On every run it checks the CSV's SHA-256, so
every student and every grader reads the same bytes. It stops with a RuntimeError, which halts
Run All, if the download fails or a file differs. The download is 3.8 MB and the CSV takes
2.4 MB of disk.

tablets.csv has one row for each of the 310 tablets: tablet, batch, type, scale,
nominal_pct_ww, hplc_pct_ww, then 404 absorbances headed by their wavenumbers in cm-1.
data/README.md describes each column.
"""

import csv
import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://sid.erda.dk/share_redirect/HbpPvIEvTg/Tablets.zip"
ZIP_SHA256 = "b583e3ad176ad6571d2f38c63dc4af3e9a9f283d59d004f85f3ae85d7a212289"   # 3,822,359 bytes, 2026-11-28
CSV_NAME = "tablets.csv"
CSV_SHA256 = "0e44fc08d3583c6d9efde68903d7001018967c5f8d6b2b800b082bd0b21e69e2"   # 2,430,768 bytes
SCALE_NAMES = {0: "full", 1: "pilot", 2: "laboratory"}   # the file's codes; data/README.md says how they were read
NOMINAL_PCT_WW = {1: 5.6, 2: 8.0, 3: 8.0, 4: 8.0}        # % w/w on the label, by tablet type (the paper's abstract)
HERE = Path(__file__).resolve().parent
BACKUP = ("We will post the file on Canvas, in the Session 18 module, if the source refuses. "
          f"Download it from there and put it in {HERE}, then run this cell again.")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(zip_path, csv_path):
    """Read NIRdata_tablets.MAT from the zip inside the zip, and write one tidy CSV."""
    from scipy.io import loadmat   # imported here, so a notebook with tablets.csv in place needs no MATLAB reader

    with zipfile.ZipFile(zip_path) as outer:
        with zipfile.ZipFile(io.BytesIO(outer.read("Tablets_matlab.zip"))) as inner:
            mat = loadmat(io.BytesIO(inner.read("NIRdata_tablets.MAT")), squeeze_me=True)
    matrix = mat["Matrix"]                                      # 310 rows: HPLC content, type, scale, 404 absorbances
    labels = [str(label).strip() for label in mat["ObjLabels"]]   # "BB_TT": batch, then tablet within the batch
    wavenumbers = [str(label).strip() for label in mat["VarLabels"]][3:]   # cm-1, as the file writes them
    with open(csv_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["tablet", "batch", "type", "scale", "nominal_pct_ww", "hplc_pct_ww"] + wavenumbers)
        for label, row in zip(labels, matrix):
            tablet_type = int(row[1])
            writer.writerow([label, label.split("_")[0], tablet_type, SCALE_NAMES[int(row[2])],
                             repr(NOMINAL_PCT_WW[tablet_type]), repr(float(row[0]))]
                            + [repr(float(value)) for value in row[3:]])


csv_path = HERE / CSV_NAME
if not csv_path.exists():
    zip_path = HERE / URL.rsplit("/", 1)[1]
    if not zip_path.exists():
        print(f"Downloading {URL}")
        request = urllib.request.Request(URL, headers={"User-Agent": "chem427-course-fetch"})
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                zip_path.write_bytes(response.read())
        except OSError as err:
            zip_path.unlink(missing_ok=True)
            raise RuntimeError(f"The download failed ({err}).\n{BACKUP}")
    digest = sha256(zip_path)
    if digest != ZIP_SHA256:
        raise RuntimeError(f"{zip_path.name} is not the file the course recorded (SHA-256 {digest[:12]}..., "
                           f"expected {ZIP_SHA256[:12]}...). Delete it and run this cell again.\n{BACKUP}")
    write_csv(zip_path, csv_path)
    zip_path.unlink()

digest = sha256(csv_path)
if digest != CSV_SHA256:
    raise RuntimeError(f"{CSV_NAME} is not the file the course recorded (SHA-256 {digest[:12]}..., "
                       f"expected {CSV_SHA256[:12]}...). Delete it and run this cell again.\n{BACKUP}")
print(f"{CSV_NAME}: {csv_path.stat().st_size:,} bytes, SHA-256 checked")

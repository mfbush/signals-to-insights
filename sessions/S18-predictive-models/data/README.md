# Data for session 18

One real table of near-infrared (NIR) spectra of pharmaceutical tablets, each with its active content by HPLC, and one table of labels. The data file is downloaded in class by `fetch_tablets.py`, the first code cell of section 1, and is not in the repository; `shipments.csv` is, and holds tablet labels only, no spectra and no contents. Dataset A, the worked example of section 1, is all 310 tablets. Dataset B is your shipment, 100 of them.

## Downloading the file: `fetch_tablets.py`

The notebook runs `%run data/fetch_tablets.py`. The script downloads `Tablets.zip` from the University of Copenhagen if `tablets.csv` is not already here, checks the zip's SHA-256 against the value recorded on 2026-11-28, reads the NIR table from the MATLAB file inside it, writes `tablets.csv` into this folder, and deletes the zip. On every run it checks the CSV's SHA-256, so every student and every grader reads the same bytes. The download is 3.8 MB, a few seconds on campus Wi-Fi, and the CSV takes 2.4 MB of disk. If the download fails or a file differs, the script stops with a `RuntimeError` that says what to do. We will post the file on Canvas, in the Session 18 module, if the source refuses. If you download the zip by hand, put it in `data/` unopened and run the cell: the script reads the table out of it. The repository's `.gitignore` keeps the zip and the CSV out of git, so `git pull` keeps working.

## Source and terms

M. Dyrby, S. B. Engelsen, L. Nørgaard, M. Bruhn, and L. Lundsberg-Nielsen, "Chemometric Quantitation of the Active Substance (Containing C≡N) in a Pharmaceutical Tablet Using Near-Infrared (NIR) Transmittance and NIR FT-Raman Spectra", *Applied Spectroscopy* 56, 579 (2002), [doi:10.1366/0003702021955358](https://doi.org/10.1366/0003702021955358). The University of Copenhagen chemometrics group distributes the data as `Tablets.zip`, linked from its [tablet data page](https://ucphchemometrics.com/tablet/), accessed 2026-11-28. The group's [data page](https://ucphchemometrics.com/datasets/) says its material is available for public use and is provided as is. It names no licence, so the course does not copy the file or any value from it into the repository.

The zip also holds Raman spectra of 120 of the tablets and both tables in a second format. The notebook reads neither.

## The tablets: `tablets.csv`

310 tablets, one per row, in 31 batches of 10, with no missing values. The script writes the columns below from the file's own table; the labels, contents, and absorbances are the file's, and the course adds `batch`, `nominal_pct_ww`, and the names in `scale`.

| Column | What it is |
|---|---|
| `tablet` | the tablet's label in the file, such as `07_03`: batch 07, tablet 03 |
| `batch` | the batch, `01` to `31`, the first half of the label |
| `type` | the tablet type, 1 to 4, as the file codes it |
| `scale` | the production scale of the tablet's batch: `full`, `pilot`, or `laboratory` |
| `nominal_pct_ww` | the active content on the label, % w/w: 5.6 for type 1 and 8.0 for types 2 to 4 |
| `hplc_pct_ww` | the tablet's active content measured by HPLC, % w/w, the reference value |
| `7398.337` to `10507.30` | 404 absorbances, each column headed by its wavenumber in cm⁻¹ as the file writes it |

**The spectra.** Each tablet was measured in transmission, with the light passing through the tablet. The 404 points run from 7,398 to 10,507 cm⁻¹ in steps of about 7.7 cm⁻¹, which is 952 to 1,352 nm. The values run from −0.65 to 2.90 absorbance units, and some of them are below zero. The notebook's first step on the spectra, the standard normal variate, removes each spectrum's own level and scale.

**The contents.** `hplc_pct_ww` is the reference value for each tablet. The paper's abstract estimates the error of that HPLC method at 3.5%. The notebook divides each content by `nominal_pct_ww` to give % of label.

**The types.** The paper's abstract describes four dosages with two concentrations of active substance: 5 mg at 5.6% w/w, and 10, 15, and 20 mg at 8.0% w/w. Type 1 is the 5 mg tablet: its 70 tablets have a mean HPLC content of 5.35% w/w, whereas types 2 to 4 have 8.0 to 8.1. The file does not say which of types 2 to 4 is which dosage, and the notebook does not need to know.

**The scales.** The file codes the scale as 0, 1, or 2, and its ReadMe lists the scales as laboratory, pilot, and full without saying which code is which. The course read the codes against the paper, which describes 7 full-scale production batches, 12 pilot-plant batches, and 12 laboratory batches prepared at 85 to 115% of the nominal content to widen the calibration range. In the file, code 0 has 7 batches, code 1 has 12 batches whose tablets are all within 90 to 110% of label, and code 2 has 12 batches whose mean contents run from 84 to 115% of label. The script therefore writes code 0 as `full`, code 1 as `pilot`, and code 2 as `laboratory`. The paper also says that the pilot tablets are film coated and the others are not.

**The specification.** The paper's title describes the active substance only as containing a C≡N group. The course takes as the specification the assay range of the [USP monograph for Escitalopram Tablets](https://doi.org/10.31003/USPNF_M1413_06_01), 90.0 to 110.0% of the labeled amount. By HPLC, 215 tablets are inside that range and 95 are outside it: 84 laboratory tablets and 11 full-scale tablets. The lowest is at 82.3% of label and the highest at 122.3%. These tablets were made to build a calibration, so this is a development set, and its out-of-specification tablets are close to the range. A falsified tablet with no active substance would be an easier case than any tablet here.

## Who has which shipment: `shipments.csv`

Columns: `student`, your student number from session 4, two digits; `tablet`, the label of one tablet in your shipment. Each student has 100 rows: 90 tablets in specification by HPLC and 10 out, 1 in 10. Student 27 sets `SHIPMENT = "27"`. Numbers 27 to 29 are spares, and number 30 is the shipment the instructors' solution uses. A tablet can be in more than one shipment.

The shipments were drawn by the instructors' script `select_shipments.py` with a fixed random seed, and a draw was kept only when the notebook's model, at each of the three acceptance windows of section 3, catches at least one out-of-specification tablet, when the 90 to 110 window both rejects an in-specification tablet and passes an out-of-specification one, and when the narrower window both catches more and rejects more than the 90 to 110 window does. No two shipments give the same table of counts.

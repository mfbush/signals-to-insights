# Session 18: Predictive models and their evaluation

Thursday, December 3. An inspector with a near-infrared (NIR) spectrometer rejects a tablet when the active content predicted from its spectrum falls outside an acceptance window around 90.0 to 110.0% of the amount on the label. A tablet outside that range that passes reaches a patient, and a tablet inside it that is rejected is a medicine withheld. This is the inspector of the syllabus's first paragraph. Today you find how large the model's error is, which future tablets each estimate of that error describes, and how many tablets a window calls wrongly on your shipment of 100, on the University of Copenhagen's [NIR spectra of 310 tablets](https://ucphchemometrics.com/tablet/).

## Learning objectives

By the end of this session you can:

1. Estimate a model's error on the samples it was fitted to, by cross-validation with random folds, and by cross-validation with folds that hold out whole groups. Say which future samples each estimate describes.
2. Check a set of folds against the structure of the data: which groups each fold holds out, and whether any group is on both sides.
3. Turn predictions and an acceptance window into counts of each kind of error. Choose a window from how the counts trade as it moves.
4. Treat a rate counted on one sample as an estimate, by setting it beside its spread over other samples of the same size.
5. Name a check when you ask an assistant for an analysis. Read what the check printed before you use the number.

**AI practice.** *Give the assistant a check to run*, reused from sessions 6 and 9. With TASK 2 you ask the assistant, in your own words, for the cell that predicts every tablet from a model fitted without its batch, and you name a check: the batches each fold holds out, and whether any batch has tablets on both sides. You read what the check printed and decide whether the folds are the task's. A three-line prompt record holds your prompt, the check and its printout, and what you changed or verified, and the execution point needs it.

## 1. A content specification and two errors

[Dyrby and colleagues (2002)](https://doi.org/10.1366/0003702021955358) name the tablets' active substance only as containing a C≡N group. Today's specification is 90.0 to 110.0% of the labeled amount, the assay range of the [USP monograph for Escitalopram Tablets](https://doi.org/10.31003/USPNF_M1413_06_01). The reference method, HPLC, dissolves the tablet, whereas an NIR spectrum takes seconds and leaves it whole.

A window on the prediction makes two errors, and each has a cost. An out-of-specification tablet that passes reaches a patient. The [World Health Organization](https://www.who.int/news/item/28-11-2017-1-in-10-medical-products-in-developing-countries-is-substandard-or-falsified) estimates that 1 in 10 medical products in low- and middle-income countries is substandard or falsified, and cites a model in which 72,000 to 169,000 children may die each year of pneumonia treated with such antibiotics. It adds that these estimates indicate only the scale of the problem. An in-specification tablet that is rejected is withheld: [Zambrzycki and colleagues (2021)](https://doi.org/10.1371/journal.pntd.0009360) report that samples failing a screen are quarantined or withdrawn, and [Luangasanatip and colleagues (2021)](https://doi.org/10.1371/journal.pntd.0009539) count the cost as a reference HPLC test and a replacement medicine.

The decision turns on a ratio, **rejected per caught**: the in-specification tablets rejected for each out-of-specification tablet caught. It depends on the model, on the window, and on the **prevalence**, the fraction of tablets that are out of specification:

rejected per caught = (1 − p) × F / (p × C)

Here p is the prevalence, F is the fraction of in-specification tablets the window rejects, and C is the fraction of out-of-specification tablets it catches. In Dataset A, 95 of 310 tablets are out of specification, 31%. With each tablet predicted without its batch, a 90 to 110 window rejects 18 of the 215 in specification and catches 67 of the 95 out: 0.27 rejected per caught. The same F and C at 1 in 10 give 1.07. Your shipment is drawn at 1 in 10, so its counts need no rescaling.

## 2. The training error

Session 17's model returns: a partial least squares (PLS) regression of content on the spectrum, with the root-mean-square error (RMSE) as its error, here in % of label. The **standard normal variate (SNV)** is new. It subtracts from each spectrum its own mean and divides by its own standard deviation, which removes most of the level and scale that a tablet's thickness and scattering add.

The **training error** is the RMSE on the samples the model was fitted to. It falls with every latent variable added, because a larger model follows more of those samples' noise, so it cannot choose a model's size. Session 17 used a validation set to choose the size, which makes the error on that set slightly optimistic, as its notes said. An error describes future samples only when it comes from samples the model was not fitted to.

## 3. Cross-validation

[Cross-validation](https://en.wikipedia.org/wiki/Cross-validation_(statistics)) gets that error without setting samples aside for good. Divide the samples into k **folds**. Fit the model to all folds but one, predict the fold left out, and repeat until every sample has been predicted once by a model that was not fitted to it. The RMSE of those predictions is the cross-validated error. Session 14's leave-one-out error is the case in which each fold is one sample.

The cross-validated error turns upward where added latent variables begin to fit noise, so it can choose the size. Where the curve is nearly flat, take the smallest model within a few percent of the lowest error. Today `N_LV` is given by that rule, at about 2%, so that every shipment's table comes from the same model.

## 4. Folds that hold out whole groups

A cross-validated error describes new samples only if the held-out samples differ from the training set as much as new samples will. Measurements often come in groups that share something a model can learn: tablets of one batch share a blend and a pressing, and replicate injections share a vial. With random folds, most of a held-out tablet's batch-mates stay in the training set. To describe a tablet from a new batch, put every tablet of a batch into the same fold.

![Three grids, each 31 rows by 10 columns, one row per batch and one square per tablet, grouped by production scale. Filled squares mark held-out tablets: 31 scattered over many rows, one whole row, and the seven full-scale rows.](figures/folds.png)

*Figure 1. The tablets one fold holds out, as filled squares, under three schemes: a random fold, one batch, and one production scale.*

Check the folds before you read the error. For each fold, list the groups it holds out, and count the groups with samples on both the training and the held-out side. Folds by group give zero. Several ways of holding out groups are correct and give different errors: one group at a time, or several in each fold. Today's folds hold out one batch at a time, 31 folds.

## 5. Beyond the batch: scale, instrument, and range

A new batch was still made as the others were, and a larger held-out group asks a harder question. Today's tablets were made at three production scales. Full scale held out is the inspector's case, a model built in development that meets production. Pilot scale held out is a film coating absent from the training set. Laboratory scale held out is mostly a content range outside the training set: those batches were made off the label content on purpose, at 85 to 115% of it, to widen the calibration, and a model fitted without them must extrapolate.

A second instrument is the next group out: on the tablets of the [2002 International Diffuse Reflectance Conference shootout](https://doi.org/10.1255/nirn.735), measured on two spectrometers of one make, a PLS model we fitted to the first instrument's spectra rejects 2 to 5 of 319 in-specification test tablets on that instrument and 12 to 34 on the second, over 4 to 8 latent variables.

Of today's 95 out-of-specification tablets, 84 are laboratory tablets made that way and 11 are full-scale tablets; the lowest is at 82.3% of label and the highest at 122.3%. By the WHO's [definitions of substandard and falsified products](https://www.who.int/news-room/fact-sheets/detail/substandard-and-falsified-medical-products) they are substandard, products that do not meet their specifications, and most are close to the range. A falsified tablet with no active substance is an easier call than any here.

## 6. From an error to a table of counts

An error in % of label becomes a decision through a window. Reject every tablet whose prediction is outside the window, then sort the tablets four ways against the reference value: in specification and passed or rejected, and out of specification and caught or passed.

The window is the inspector's choice, because a prediction carries an error of several percent of label, and a tablet near an edge of the specification can be predicted on either side of it. A narrower window catches more out-of-specification tablets and rejects more in-specification ones, whereas a wider window does the reverse. No window removes both errors, so the choice rests on what each one costs.

A count on 100 tablets is an estimate. With 10 out-of-specification tablets, the fraction caught moves in steps of a tenth, and another 100 tablets give other counts, as a [binomial](https://en.wikipedia.org/wiki/Binomial_distribution) count does. The solution's shipment, student 30's, is one example: at 90 to 110 the window rejects 5 of its 90 in-specification tablets and catches 3 of its 10 out-of-specification tablets, 1.67 rejected per caught.

## 7. Give the assistant a check to run

A cross-validated error does not say what its folds were, and a number that looks reasonable can come from folds that answer a different question. A check that works names something countable in the output that would differ if the method were not the one you meant: here, the batches each fold holds out. Decide before you send what the printout should show. Then read the printout itself, the command's output, not the assistant's sentence about it: how many folds there are, how many batches each holds out, and whether any batch is on both sides.

## 8. Today

Section 1 downloads the file and measures the training error and the random-fold error on Dataset A, all 310 tablets. Section 2 is your shipment, 100 tablet labels beside your student number in `data/shipments.csv`, 90 in specification by HPLC and 10 out. TASK 2, the predictions with one batch held out at a time, is a cell you write whole, with the practice. If no neighbor is ready for the pair Explain, use the solution's shipment in section 6. Section 3 compares three windows on your shipment and places it among 2,000 random shipments.

The judgment cell is scored 0 to 2 by the rubric in the syllabus: part (a) is which window you would use as the inspector, and part (b) one entry, from your prompt record or elsewhere. To submit, click **Restart**, then **Run All**, save, and upload `activity.ipynb` to Canvas by 1:30 pm on Tuesday, December 8. The final project is due Wednesday, December 9, and the gallery is Thursday, December 10.

A model's error is a statement about the samples that come next, and the folds decide which samples those are.

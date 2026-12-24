# inkroute: ink scores in 3D from the raw scan of a scroll

For scans without a finished segmentation: inkroute finds the sheets and writes one volume of ink scores in the shape of the scan, without mesh or centre line. [Others](SPEED.md#other-public-programs) do this too. The ink reader is [Reader V3](https://github.com/DomRusso2/reader-v3), by Domenico Russo; the sheet finder, written-side choice, filter and runner are ours.

**What it adds is speed against vesuvius-ink3d,** the one program we ran, at its defaults (its faster switch off), on one RTX 4090. Our time as a share of theirs, and AUC (1 perfect, .5 chance):

|Place|[Steady rate](SPEED.md#details-of-the-speed-test), without start and rim|Whole runs|AUC, ours and theirs|
|---|---|---|---|
|PHerc0841, one box, three pairs|.29 to .47|.36 to .58|.7827 and .8333|
|PHerc0841, sheet ag896, one box|.54|.63|.8540 and .8715 (whole sheet)|
|PHerc1447, four of six small boxes|.36 to .46|.44 to .54|.8497 and .8472 (all six)|

Our times in this table and all accuracy figures of inkroute on this page are of the program before its last repairs; the speed test was not repeated ([more](SPEED.md#limits)). Two boxes, disturbed twice, have no time. We [eased our rules twice](SPEED.md#how-the-test-rules-changed): we dropped whole-run times and later, knowing earlier run times, allowed short disturbances. Without the second, none of the three pairs would count.

**It is not shown to be more accurate.** Mean AUC of three sheets of PHerc0841, over 3 voxels to each side:

|Program|AUC|By|
|---|---:|---|
|inkroute|.8534|us|
|[vesuvius-ink3d](https://github.com/yuichi916/vesuvius-ink3d)|.8343|us|
|[yupengtang](https://github.com/yupengtang/vesuvius-3d-ink)|.8584|author|
|yupengtang, another reader|.8799|author|
|[ToukoUrsin](https://github.com/ToukoUrsin/ink3d)|.7965|author|

Ours less vesuvius-ink3d: +.0191, 95% range −.0451 to +.0749; ours is higher on one sheet. In [another reading](SPEED.md#other-public-programs) ToukoUrsin is above us, .8498 against .8400.

## Limits

- No letters have been read, and no whole region has been run.
- No independent test: the labels had shaped our settings.
- It marks blank papyrus: 23.8% to 32.7% of it at the cutoff that finds 80% of the marked ink, more than vesuvius-ink3d in five of six comparisons. inkroute's ink [is not shown to stay on one sheet](SPEED.md#limits).
- It can miss the sheets (the finder failed on one of two check scrolls) or take the wrong side without warning. A supplied surface does better.
- In development we trained networks, also on two judged volumes, and ran detectors in reserved thirds: [what and where](#training-and-the-reserved-thirds).

## Run it

You need Linux, Python 3.12, an NVIDIA card (tested: one RTX 4090, 24 GB) and a driver for CUDA 13.0 or higher. Without a card, `--device cpu` reads the example in about 20 minutes on 4 cores, silent until the end. Clone this repository; in `entry/`:

```
python3.12 -m venv venv && . venv/bin/activate
pip install --require-hashes --no-deps -r requirements.lock
curl -L -o reader-v3.pth https://huggingface.co/domenicor046/reader-v3/resolve/aee1d64bced4eb35546348f3d276b9e2a0b99c46/reader-v3.pth
python example.py example-8.640um.zarr          # a made-up volume, without ink
python -m inkroute example-8.640um.zarr example-ink.zarr --weights reader-v3.pth
```

The last line that it prints begins with `DONE` and holds `"crops": 27, "read": 22`. On our card this took 14 to 48 seconds. The volume has no ink in it: this shows that the program runs, and not how well it reads.

**A box of a public scan:** [read_box.py](entry/README.md#from-a-web-address-in-one-command) copies it from the web and reads it; without a card, add `--device cpu` (very slow, and not tried on a real box). **Your own scan:**

```
python -m inkroute SCAN.zarr INK.zarr --weights reader-v3.pth --z0 Z0 --z1 Z1 --streams 3   # 24 GB card; else --streams 1
python was_read.py INK.zarr READ.zarr
python look.py INK.zarr SEGMENT.tifxyz OUT.tif   # only if you have a surface
```

`Z0` is the first slice to read and `Z1` the one after the last. A 0 in the output can mean no ink, not read, or set aside by the filter. The largest 3D ink prize region would take 57 to 168 hours on one card; this is [calculated](entry/README.md#what-it-needs), not measured. `places.py` [ranks places by strong scores](entry/README.md#where-to-look-first). It is no proof of ink; in one test, on one scroll, its first places were not shown to hold more marked ink than chance.

The scan must be an 8-bit OME-Zarr volume in a local folder, with voxels of about 7.5 to 9.47 um. More: [instructions](entry/README.md), [if it stops](entry/README.md#if-it-stops), [method](entry/METHOD.md), [check our AUC on PHerc0841](entry/README.md#check-our-accuracy-table), with public labels, a card and six runs. Our other accuracy figures cannot be checked from the package.

We show no pictures of ink here; we can send them to the Vesuvius Challenge team. On one line of PHerc0306B, at the same false alarms, the same reader found 76.5% to 78.9% of the marked ink on a supplied surface and 58.4% with our route.

## Training and the reserved thirds

No network trained by us is in this package. In development we trained some that are not used, also on two judged volumes, PHerc1447 and PHerc0211, below their reserved thirds ([where](entry/TRAINING_DATA.md#4-networks-we-trained-that-are-not-in-this-package)). The prize reserves the highest third of each judged volume and forbids training there. We also ran detectors with fixed weights in the reserved thirds of PHerc0191 and PHerc0125, which the prize rules allow ([what ran there](entry/TRAINING_DATA.md#what-ran-in-the-reserved-thirds)). By our records nothing was trained there.

By Vaughn DiMarco. MIT licence for our own code. [More limits](SPEED.md#limits). Thanks to Domenico Russo, ViewsEngineer (GitHub account yuichi916), DeepakEz and the Vesuvius Challenge team.

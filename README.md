# inkroute: ink scores in 3D from the raw scan of a scroll

By Vaughn DiMarco. MIT licence for our own code.

**For people who have a scan of a scroll and no finished segmentation.** inkroute reads the raw CT in small crops, finds the sheets inside each crop by itself, and writes an ink score for every voxel. It needs no mesh and no centre line. With a surface, `look.py` shows the scores on it, without a new run.

**The ink reader is [Reader V3](https://github.com/DomRusso2/reader-v3), by Domenico Russo.** No network trained by us is in this package. In development we trained some that are not used, four of these runs on a judged volume, PHerc1447, below its reserved third ([where](entry/TRAINING_DATA.md#4-networks-we-trained-that-are-not-in-this-package)). We also ran detectors with fixed weights in the reserved thirds of PHerc0191 and PHerc0125, which the prize rules allow ([what ran there](entry/TRAINING_DATA.md#what-ran-in-the-reserved-thirds)). The sheet finder, the choice of the written side, the filter and the runner are ours. His newer Readers V4 and V5 are not supported.

**[HerculeX](https://github.com/adambetka2/HerculeX),** by Adam Betka, also starts from the raw scan and by default uses the same reader. It lays the sheets out and shows flat ink maps of whole scrolls; inkroute gives a score volume. We have not run it.

## What to expect

**With the same reader, inkroute read a box of 5.8 x 4.5 x 5.4 mm in 610 to 997 seconds and [vesuvius-ink3d](https://github.com/yuichi916/vesuvius-ink3d), which works most like it, in 1,654 to 1,748; our accuracy is level at best, and on sheet ag896 our AUC is .0175 lower.**

![Times and AUC of both programs](results.svg)

- **Accuracy:** the mean AUC is .8534 against .8343 (1 is perfect, .5 is chance), but ours is lower on two of three sheets. The higher mean rests on the third, ag405. In the timed box our scores are weakest: .7827 against .8333.
- **One scroll,** PHerc0841, on one RTX 4090, with one stream. We had used its labels before: this is no independent test, and it says nothing about another scroll. Our time depends on the processor cores.
- **No letters.** No region has shown letters that can be read in a row.
- **No whole region has been run.** The largest prize region would take 54 to 161 hours on one card ([calculated](entry/README.md#what-it-needs)).
- **The test:** we changed our own rules twice, and both changes made it easier to pass. Without the second, made when we knew run times of an earlier set, none of the three pairs in the picture would count. That earlier set, partly beside a computer game, is not in the picture: ours took up to 1,177 seconds there, theirs up to 2,252. One run on another box (ag896) missed our limit of half their steady rate (.54). Theirs has a faster switch that was off; its author publishes .8380 and .8400 for other versions. [Rules](SPEED.md#how-the-test-rules-changed), [versions](SPEED.md#evidence), [every run](SPEED.md#every-run-and-how-to-repeat-the-test).

## Run it

You need Linux, Python 3.12, an NVIDIA card (tested: one RTX 4090, 24 GB) and a driver for CUDA 13.0 or higher. Without a card, `--device cpu` reads the example in about 20 minutes on 4 cores, silent until the end. In `entry/`:

```
python3.12 -m venv venv && . venv/bin/activate
pip install --require-hashes --no-deps -r requirements.lock
curl -L -o reader-v3.pth https://huggingface.co/domenicor046/reader-v3/resolve/aee1d64bced4eb35546348f3d276b9e2a0b99c46/reader-v3.pth
python example.py example-8.640um.zarr          # a made-up volume, without ink
python -m inkroute example-8.640um.zarr example-ink.zarr --weights reader-v3.pth   # checks the weights first
```

**A box of a public scan:** [read_box.py](entry/README.md#from-a-web-address-in-one-command) copies it from the web, reads it and marks what was read. **Your own scan:**

```
python -m inkroute SCAN.zarr INK.zarr --weights reader-v3.pth --z0 Z0 --z1 Z1 --streams 3
python was_read.py INK.zarr READ.zarr
python places.py INK.zarr PLACES.csv --read READ.zarr
python look.py INK.zarr SEGMENT.tifxyz OUT.tif
```

`places.py` [ranks places by strong scores](entry/README.md#where-to-look-first). It is no proof of ink; in one test, on one scroll, its first places were not shown to hold more marked ink than chance.

The scan must be an 8-bit OME-Zarr volume in a local folder, with voxels of about 7.5 to 9.47 um. More: [instructions](entry/README.md), [if it stops](entry/README.md#if-it-stops), [method](entry/METHOD.md), [check our AUC](entry/README.md#check-our-accuracy-table).

## What it offers

- **The written side, chosen from the fibres in one crop.** On four scrolls it faces the organisers' published scroll centre at 96.4% to 99.5% of the points. This is agreement and no proof, at 113 keV only, in places that are easier than most; one of the four helped to choose the rule, and an earlier rule, which failed, had been tuned on another and tried on a third. On PHerc0846B it agrees with a mesh on only 21%; which is right is not settled. Both other programs use the fibres too; vesuvius-ink3d keeps both sides where the sign is weak.
- **Stop and go on.** On the same card the result had the same bytes on 880 crops of a real scan with an earlier filter. This version was tested on made-up volumes only.
- **One output volume in the shape of the scan,** also from several cards (tested on one card).

## Limits

- **A supplied surface does better.** On one line of PHerc0306B, at the same false alarms, the same reader found 76.5% to 78.9% of the marked ink on a surface at its best settings, our route 58.4%.
- **The sheet finder failed on PHerc0846A,** one of two check scrolls. We do not know why.
- **Our filter loses ink on PHerc1447:** at 5% false alarms, 43.2% of the marked ink found with it, 45.6% without.
- **The middle of a roll is fitted poorly,** by tests on made-up sheets. Where no written side is found, one is taken without a warning.
- **0 is not "no ink".** It can also mean not read or set aside. `was_read.py` tells only "not read" apart. vesuvius-ink3d tells "no answer" from "no ink" by itself, and it reads a scan straight from a web address; ours needs a copy of the box.

[All limits](SPEED.md#limits). Thanks to Domenico Russo, ViewsEngineer, DeepakEz and the Vesuvius Challenge team.

# inkroute: ink scores in 3D from the raw scan of a scroll

By Vaughn DiMarco. MIT licence for our own code.

**For people who have a scan of a scroll and no finished segmentation.** inkroute reads the raw CT in small crops, finds the sheets inside each crop by itself, and writes an ink score for every voxel. It needs no mesh and no centre line. When you have a surface later, `look.py` shows the scores on it. The model does not run again.

**The ink reader is [Reader V3](https://github.com/DomRusso2/reader-v3), by Domenico Russo.** We trained no network. The sheet finder, the choice of the written side, the filter and the runner are ours.

We ran it beside [vesuvius-ink3d](https://github.com/yuichi916/vesuvius-ink3d), the closest public program, with the same reader on the same card (RTX 4090), on one scroll, PHerc0841. The times are for one small box, from start to exit, with one stream. The AUC (1 is perfect, .5 is chance) is for three sheets with public ink labels:

| | inkroute | vesuvius-ink3d |
|---|---:|---:|
| Small box, run 1, slow processor cores only | 997 s | 1,732 s |
| Small box, run 2, some fast cores | 615 s | 1,748 s |
| Small box, run 3, some fast cores | 610 s | 1,654 s |
| AUC, sheet w00 | .8690 | .8777 |
| AUC, sheet ag896 | .8540 | .8715 |
| AUC, sheet ag405 | .8373 | .7538 |
| AUC, mean of the three | .8534 | .8343 |

- **Speed:** .29 to .47 of their time at the steady rate (without the start and the rim of the box), depending on processor cores. A single run on another box, on ag896, gave .54; a game ran beside part of our run there. Their experimental speed switch, `TANREAD_WIDE=1`, was off, as it is by default. The timed box is where our scores are weakest: AUC .7827 against .8333.
- **Accuracy: level at best.** Ours is lower on two of three sheets. The higher mean rests on ag405. Their own scorer gives .8343 on the output we made with their program, as they publish.
- **We changed our own test rules twice.** Before any timed run we took whole-run times out of the pass rule, which made it easier for us. Later we allowed up to three short visits of other programs to the card in a pair of runs. We had seen no score then, but we knew run times of the first set. Without that second change, none of the three pairs of runs in the table would count. An earlier set of runs, partly beside a computer game, is not in the table. [The test in full](SPEED.md)

## Run it

You need Linux, Python 3.12, an NVIDIA card (tested: one RTX 4090, 24 GB) and a driver for CUDA 13.0 or higher. The scan must be an OME-Zarr volume of 8 bits with voxels of about 7.5 to 9.47 um, in a local folder. In `entry/`:

```
python3.12 -m venv venv && . venv/bin/activate
pip install --require-hashes --no-deps -r requirements.lock
curl -L -o reader-v3.pth https://huggingface.co/domenicor046/reader-v3/resolve/aee1d64bced4eb35546348f3d276b9e2a0b99c46/reader-v3.pth
python example.py example-8.640um.zarr          # a made-up volume, without ink
python -m inkroute example-8.640um.zarr example-ink.zarr --weights reader-v3.pth
```

**On a real scan:** [get_box.py](entry/README.md#get-one-small-box-of-a-real-scan) copies one small box of PHerc0841, 134 MB, and prints the command for it. That run took us about half a minute. Then, on your own scan and with your own segment:

```
python -m inkroute SCAN.zarr INK.zarr --weights reader-v3.pth --z0 Z0 --z1 Z1 --streams 3
python look.py INK.zarr SEGMENT.tifxyz OUT.tif
```

[score_points.py](entry/README.md#check-our-accuracy-table) prints our AUC rows from your own runs. If card memory is short, use `--streams 1`. More: [instructions](entry/README.md), [if it stops](entry/README.md#if-it-stops), [method](entry/METHOD.md).

## What it offers

- **The written side, chosen from the fibres in one crop.** At points on traced sheets it faces the organisers' published scroll centre in 99.5% (PHerc0125), 98.3% (PHerc0813), 97.5% (PHerc0211, partly used to choose the rule) and 96.4% (PHerc0358). This is agreement and no proof, at 113 keV only, and in places chosen because sheets could be traced there, so easier than most. On PHerc0846B it agrees with a mesh on only 21%; which is right is not settled. vesuvius-ink3d also uses the fibres, in its own way, and keeps both sides where the sign is weak.
- **Stop and go on.** On the same card the result had the same bytes. Shown on 880 crops of a real scan, all read, with an earlier filter; this version was tested on made-up volumes only. A run of 10,360 crops used a partial copy of a scan and tests stopping and going on, not reading.
- **One output volume in the shape of the scan,** also when several cards share the job (tested on one card).

## Limits

- **No letters.** No region has shown letters that can be read in a row. No whole region has been run.
- **The comparison is on one scroll, with labels we had used before.** This is no independent test, and it says nothing about speed or accuracy on another scroll.
- **A supplied surface does better.** On one line of PHerc0306B, at the same false alarms, the same reader found 76.5% to 78.9% of the marked ink on a surface at its best settings, our route 58.4%.
- **The sheet finder failed on PHerc0846A,** one of two check scrolls. We do not know why.
- **Our filter loses ink on PHerc1447:** at 5% false alarms, 43.2% of the marked ink found with it, 45.6% without.
- **The middle of a roll is fitted poorly,** by tests on made-up sheets. Where no written side is found, one is taken without a warning.
- **0 is not "no ink".** It can also mean not read or set aside. vesuvius-ink3d tells "no answer" from "no ink", and it can read a scan from a web address; ours needs a local copy.

[All limits](SPEED.md#limits). Thanks to Domenico Russo, ViewsEngineer, DeepakEz and the Vesuvius Challenge team.

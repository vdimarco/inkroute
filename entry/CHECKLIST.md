# The rules, and how the package meets them

The rules are those of the [prize page](https://scrollprize.org/prizes#3d-ink-detection-prize) as read on 21 December 2026. **met** means that a test or a record shows it. **OPEN** means that it is not met yet, or that the rule leaves a question. Meeting these rules says nothing about how many letters can be read.

## The model

| Rule | State | How |
|---|---|---|
| Input is one 3D crop, at most 2.5 mm on each side | met | A crop is 264 voxels: 2.28 mm at 8.64 um, 2.47 mm at 9.362 um, the two voxel sizes of the 13 judged volumes. `route.allowed` refuses a larger one for the whole run; an unclear voxel size stops the run (tests `test_size_limit`, `test_voxel_size`, `test_refusals`) |
| Output is an ink prediction for that crop | met | `route.run` |
| No segmentation, mesh or anything else from outside the crop | met | `route.run` takes the crop, the voxel size, the weights and the settings, nothing else |
| Surfaces and fibres only as predicted from the same crop | met | `sheets.py`, `route.side_map` |
| Post-processing only within the crop | met | the thinning, `route.thin`, works on the layers of one crop |
| Allowed exception: a centre file | not used | the package has no such option |
| Allowed exception: simple blending of overlapping crops | met | a weighted mean, `blend.py` (test `test_whole_volume_is_the_plain_weighted_mean`) |
| The same weights and settings on every scroll | met | one `settings.json`; no answer depends on the scroll's name or voxel size |

## Training

| Rule | State | How |
|---|---|---|
| Nothing trained on the highest third of a judged volume | met, by our records and as far as the public list shows | No network trained by us is in this package. In development we did train on one judged volume, PHerc1447, up to z 14,592; its highest third starts at 16,198. By our records we trained on no highest third. On two of them, those of PHerc0191 (759 finished windows reach into it) and PHerc0125, we ran detectors with fixed weights, which the rules allow ([what ran there](TRAINING_DATA.md#what-ran-in-the-reserved-thirds)). One rebuilt cross-section of PHerc1447, on which by our records no detector ran, may lie in its highest third; we could not place it (same part). None of the scrolls in Reader V3's public training list is among the 13 judged volumes ([TRAINING_DATA.md](TRAINING_DATA.md)). We cannot check Reader V3's training ourselves. The teacher of 70 rows of labels is not certain ([THIRD_PARTY.md](THIRD_PARTY.md)) |
| Third-party model | met | The organisers name Reader V3 as allowed. Six rows of its training list use labels made by a model that we keep out ([THIRD_PARTY.md](THIRD_PARTY.md)); we rely on the organisers' naming |
| Every training volume and region, with coordinates | OPEN | All 99 rows of Reader V3's list are given: 87 with the box of the whole segment, 12 by name only. The patches used in training are not public. Our own development boxes are given with coordinates; some of them are bounds worked out from our records. The regions where we trained networks that are not in this package are given too ([TRAINING_DATA.md](TRAINING_DATA.md), section 4); for one flattened sheet, of PHerc0814, we give only the box of the whole sheet |
| Training that can be repeated from what is handed in | OPEN | No training of ours is in this package. Reader V3's training cannot be repeated from this package |

## What is handed in

| Rule | State | How |
|---|---|---|
| Code | met | this folder, with a container recipe: a fixed base image and 37 packages fixed by hash |
| Model weights | OPEN | Reader V3's weights are public. `weights.json` gives the address, revision, size and SHA-256, and the program checks the hash. The page does not say whether a fixed link to someone else's public weights is enough |
| A script for a whole volume or a range of slices | met on test ranges | `python -m inkroute`, with `--z0` and `--z1` for a range. On a box of 24 crops of PHerc0813 the written volume equals the method we measured at all 150,994,944 voxels, of which 87,228,416 lie inside the crops; this was done with the version before the last repairs and not repeated. The container wrote the same 128 blocks as the program outside it, with that version and with this one. An earlier version with another filter was stopped and started again on two real ranges and wrote the same bytes as without a stop: 880 crops of PHerc0139, all read, and 10,360 crops visited on PHerc0211, 2,375 of them read. The second used a partial copy (336 of the 5,148 blocks of its box) and tests stopping and going on, not reading. This version was stopped twice and started again on one box of PHerc0841, 420 crops, all read, on one card, and wrote the same 160 blocks of scores as without a stop |
| Instructions | met | [README.md](README.md) |
| A short write-up of the method | met | [METHOD.md](METHOD.md) |

## Release

| Rule | State | How |
|---|---|---|
| Public by the deadline, under an open licence | met | The package is public in this repository. Our own code and documents are under the MIT License. The weights, scans, labels and NVIDIA libraries keep their own terms |
| Licence notices of others | met | [THIRD_PARTY.md](THIRD_PARTY.md) and `licences/` |
| No hidden text made public without written approval | met | The package holds code, settings and documents only: no picture, no ink output and no letters |
| Written approval for associated code | OPEN | The organisers' FAQ asks for approval before associated code is published; this prize asks for public code. The page does not say how the two fit |

## Not shown yet

- **Ten letters in a row, anywhere.** No region has reached the bar.
- **A run over a whole prize third.** The largest run on a complete copy of its box had 880 crops, all read, with an earlier version. A run of 10,360 crops, 2,375 of them read, used a partial copy (336 of the 5,148 blocks of its box) and tests stopping and going on, not reading. By calculation, all 13 regions take 18 to 54 days on one card: from the lowest papyrus share of seven scrolls that we measured ([TRAINING_DATA.md](TRAINING_DATA.md), section 3), four of them among the 13, at 0.76 seconds a crop, to the highest share at 1.31 seconds. These are the fastest and the slowest undisturbed run of the last public version with one stream on PHerc0841. The true share is not known.
- **Ink on one sheet only.** Our own test of this failed on both scrolls, PHerc0306B and PHerc1447: 6 voxels off the sheet many places are still called ink (`README.md`, "Ink is not shown to stay on one sheet").
- **Ink on a fresh scroll.** The last check, on PHerc0358 and PHerc0846A, had no labels and so measured no ink. PHerc0358 was not fresh: we had used another part of it before (`TRAINING_DATA.md`, section 3). PHerc0846A failed on the shape of the sheets.
- **A scan of another resolution.** The organisers may also judge unreleased data and do not state its voxel size. The program refuses voxels over about 9.47 um, because its crop would then be larger than 2.5 mm.
- **Another card or another machine.** Tried once (v0.1.0, L40S, 27 crops): 54 of 64 pieces equal. See "Near ties" in [METHOD.md](METHOD.md).
- **Other ways of storing a volume.** All 256 made-up patterns of left-out blocks gave the expected result, on local, uncompressed Zarr 2 with fill 0, blocks of 128 and keys with `/`. On other made-up volumes the names and shards came from the volume's description, and the count was right; a file under another name stops the run if the described file is not there. Only blocks left out inside shards of an unusual form are not counted, and a NOTE says so. No real scan with another layout was tried, and no damaged shard.
- **Reading a volume over the network.** The program reads local folders only. `read_box.py`, beside it, copies a small box first.

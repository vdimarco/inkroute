# Method

Steps 1 to 6 happen inside one crop of 264 voxels a side, from that crop's voxels only. Blending then joins the crops.

1. **Sheets.** At every place the direction across the papyrus is found from the grey slopes around it (a structure tensor). Then a smooth function is fitted whose slope follows these directions. Its level surfaces run along the sheets. No sheet is traced and no surface network is used. How much each direction is trusted is weighed against the median of its strength over the crop; empty places count in that median, so at the rim of the scroll, where many places are empty, the test is weaker. That is part of the method as measured, and is left as it is. **The middle of a roll is fitted poorly:** on made-up round sheets the fit was poor when the middle of the roll lay in the crop, and good once it lay 150 voxels or more from the middle of the crop. We have not measured this on a scan.
2. **Flat layers.** Level surfaces 3 units of the fitted function apart (about 3 voxels; the spacing varies) are laid flat on a square of 288 pixels. It is larger than a side of the crop (264 voxels) because the network needs a multiple of 32. Where the square reaches outside the crop it holds zeros: a rim on a level sheet, and more than half of the square on some layers of a tilted one. Nothing of the scan outside the crop reaches it. With each layer go 10 voxels to both sides, taken along the surface's own normal.
3. **The written side.** Each place keeps the answer read from its own written side, except in a layer that is over 98% one side: there all places are read from that side. Papyrus has fibres around the scroll on the written side and along the scroll on the other. For every place the program finds which of the two lies on which face. Where that sign is weak, the sign of the whole crop is taken. No centre of the scroll is needed. **Where the whole crop gives no sign either, one side is taken by default, and the program does not say so.** On sheets whose normal lies less than 30° from the z axis (sheets lying across it, or nearly) it looks for no sign, so a crop that holds only such sheets always gets the default.
4. **Reading.** Every second layer with at least 4,000 known places is read by Reader V3, a public network for flattened sheets, at one depth: the layer and 8 voxels to each side of it. A layer between takes the mean of the read layers beside it, or 0 if neither was read.
5. **The thinning.** The same stroke answers on several layers. At every place the layer that answers most within 9 voxels is found, on answers smoothed along the sheet. This is meant to keep a stroke on one face; it is [not shown to do so](README.md#what-it-can-and-cannot-do-so-far). That layer's answer is kept on it and its nearest neighbours: see "Step 5, the thinning" below.
6. **Back to 3D.** The answers are put back where the layers came from.

**Blending.** Crops lie on a fixed grid with steps of 88 voxels from the corner of the volume. The result at a voxel is the mean of all crops that hold it, weighted by a triangle in z, y and x. A crop with under 5% known voxels, or with no layer of at least 4,000 known places, gives no answer and no weight. Nothing else passes from one crop to another. A voxel whose summed weight is under 1/1,024 of a crop centre's weight stays 0.

**The same for every scroll.** No step looks at the scroll's energy or position. The folder's name is read only for the voxel size. The voxel size never changes an answer: it is used to refuse crops over 2.5 mm, to warn outside 7.5 to 10 um, and to label the output. **What fits:** about 7.5 to 9.47 um a voxel; above that a crop would be over 2.5 mm.

**Repeatable.** Nothing is random. Blending adds whole numbers, so the order of the crops does not matter. On another card or another version of the libraries a few voxels may differ, perhaps by more than the last digits: see "Near ties" below.

**A known fault, not repaired.** Zeros upset the scaling of the contrast before the reader: those of empty parts of a crop, and those where the flat square reaches outside the crop (step 2), so a completely full crop is affected too. On made-up full crops the contrast was shifted on every layer. The scaling failed altogether on none of the layers of a level sheet, on 23% at a tilt of 15 degrees, on 36% at 30 and on 40 to 42% at 45. How often it fails on real full crops is not known: the count that follows does not separate the two kinds of zeros. In 28 crops of PHerc0306B the scaling failed altogether on 671 of the 1,444 layers checked, nearly half, and it was shifted on others as well. We tested a repair with an earlier filter, on PHerc0306B. It found 4.48 points more ink over all four positions and lost 10.54 points at one of them. The rule written beforehand allowed a loss of 3 points at any position, so it was not adopted.

## What we know about it

**These figures are internal.** The labels, the lists of points and the scoring scripts are not in this package, so none of the accuracy figures on this page can be checked from it. Our AUC figures for PHerc0841 on the front page can be: see "Check our accuracy table" in [README.md](README.md).

Development figures on regions that were open to us; none of them is an independent test. The figures that compare filters are in "Step 5" below.

**The written side.**
- It agrees with the reference side on 96% of the area, the mean over the five scrolls the rule was chosen on; 91% on the worst. The reference is not proven everywhere: on PHerc0139 the side is known by convention, not shown by ink. PHerc0846B is not among the five; see the next point.
- **PHerc0846B, shown apart:** the side from the fibres agrees with the side of a mesh there on only 21% of the area. Which side is true there is not settled, so it is not counted either way. We took this scroll out after we had seen the rule fail there; the doubt about its true side is older.
- **Against the organisers' published centres,** on scrolls that the present rule had not seen: PHerc0125 99.5%, PHerc0813 98.3%. On PHerc0358, in the last check (below): **96.4%.** All at 113 keV. An earlier fibre rule had been tuned on PHerc0125 and tried on PHerc0358; it failed and was dropped the day before the present rule was made, and we knew that when we made it.
- **At 116 keV the rule rests on two development scrolls, PHerc0306B and PHerc1447.** Four of the 13 judged volumes are 116 keV scans. No fresh 116 keV scroll with a known side was left to test it.

**The last check, PHerc0358 and PHerc0846A,** spent on 20 December 2026 with the same thinning as the package. Their blocks: PHerc0358 z 3,840 to 4,352, PHerc0846A z 6,912 to 7,424 (full boxes in [TRAINING_DATA.md](TRAINING_DATA.md), section 3). Neither block has ink labels.
- **PHerc0358 passed:** the sheet shape (+34 points over flat, +15 needed) and the written side (96.4%, 90% needed).
- **PHerc0846A failed on the shape of the sheets:** +6 points, +15 needed. The cause is not known and was not looked into on that block.
- **The ink was rendered there and looked at,** as pictures of the face. No labels exist, and no verdict was given. Nothing in them was written down as letters.

**Blind readings of a known title (PHerc0139).** The first two tests used the same thinning as the package; the third was given a surface and so did not test the package. The title's wording is public, so these test whether an image shows the same letters as the organisers' map, not a new reading. **The readers were AI sessions.** For one of the two reviewers of the first test, and for the readers of the second, this is very likely but not recorded for certain.
- First test: two reviewers, one of them the session that coordinated the work, marked letter-like shapes in a row on our image, and none jointly on the control. Whether the marks lay on letters more often than chance could not be shown.
- Second test: four readers, two on our image, one on the organisers' map, one on a control. Pass needed three letters in a row, read alike at the same places. **One letter was read alike by all three at the same place. Fail.**
- Third test: two ways to filter the answers by depth, both on a surface that was given to them. Seven readers: for each way two on its image and one on its control, and one on the organisers' map. Three letters in a row were needed again. **With each way, one letter was read alike by all three. Fail.**
- **The second and third tests could hardly have been passed.** The reader of the organisers' own map named only one letter in the second test, and at most two in a row in the third. Our image also fell short on its own in the second test: its two readers agreed on only one letter. So these tests say little about our image either way.

**No readable text so far.** No region has shown letters that can be read in a row.

## Step 5, the thinning

The package has one filter, the thinning in `inkroute/route.py`, function `thin`, chosen by `"thin": "wide"` in `settings.json`. It gives the same numbers as the route we measured, to the last bit. The strongest layer keeps its answer, and it is copied to the layers beside it: in full at about 3 voxels, times .8 at about 6 and .3 at about 9, nothing from about 12. Where two copies meet, the larger one counts. **At the rim of what was read** a layer that has ended can still win over its neighbour for about 25 voxels, and more weakly up to 42, because its smoothed answer runs on beyond its end; the place is then 0 and ink there can be lost. Seen on made-up layers, not measured on a scan.

**How the figures are made.** "Marked ink found at 5% false alarms" needs a cutoff that lets through 5% of the marked background. That cutoff comes from the ink labels of the same scan. **Without labels these percentages cannot be reached.** With one cutoff fixed on PHerc0306B and carried over, the thinning finds 19.3% of the marked ink on PHerc1447 and 30.3% on PHerc0841. That is 23.8 and 26.7 points less than with their own cutoffs. The false alarms fall as well, to 0.90% and 1.07%, so the carried cutoff is much stricter there. **Carried the other way, the cutoff is not on the safe side:** fixed on PHerc0841, it called 25.21% of the marked background on PHerc0306B, where we had asked for under 10%, and found 89.15% of the marked ink; on PHerc1447, where the background is only what was left unmarked, it called 3.86% and found 38.91%. So a cutoff from one scan says little about another.

**Names used below:** w and a number is a winding of the scroll, ag and a number a labelled sheet, as in the organisers' data.

**A softer filter was tried and not adopted.** The "fade" let every layer keep its own answer, weighted by its distance to the strongest layer. A rule written beforehand (21 December 2026) kept it only if, by the mean over ±4 voxels, it found at most 1 point less ink than the thinning on both PHerc1447 and PHerc0841. It did not:

| Mean over ±4 voxels, marked ink found at 5% false alarms | Thinning | Fade | Fade minus thinning, 95% interval |
|---|---:|---:|---|
| **PHerc1447,** w058 and w060, 135,421 points in 222 blocks | **43.2%** | 41.1% | −2.08 points, −3.87 to −0.80 |
| PHerc0841, three sheets, 60,213 points | 57.0% | 56.5% | −0.52 points, −2.98 to +2.46 |

The 57.0% is from an older run, as a mean over 4 voxels to each side. The 56.5% for our program in [SPEED.md](../SPEED.md#three-readings-a-range-and-blank-papyrus) is from a newer run, as a mean over 3; it is not the 56.5% of the fade in this table.

**What speaks against reading much into it:**
- **The sensitivity version of the PHerc1447 test went the other way:** +0.86 points for the fade, −1.33 to +3.08, on 57,860 points. It asked for less of each crop to be stored (75% instead of 90%) and more crop weight at each point (95% instead of 50%). So this scroll alone does not settle the direction.
- **On the 38,950 points that both PHerc1447 samples share, the fade would have stayed:** it trailed by 0.93 points with the primary crops and 0.57 with the sensitivity crops, both within the 1-point limit. The rule written beforehand uses the whole primary sample. Leaving out any one of the 222 primary blocks kept the thinning; with larger 3 mm blocks, 886 of 1,000 resamples kept it.
- **By other summaries the order changes.** On PHerc1447 the greatest value within ±4 voxels favours the fade (42.9% against 41.1%), and the value at the face favours the thinning (43.2% against 38.1%).
- **The filter costs ink on PHerc1447.** No filter at all found more: 45.6% against 43.2%, by the mean over nine planes. The AUC falls from .830 without a filter to .785 with the thinning. On the second sample, that of the sensitivity version, the share found is the same, 46.3% for both, but the AUC still falls, from .832 to .813. We keep a filter all the same, because without one the same stroke answers on several depths, and a slab then shows it there as well; whether such an answer belongs to a neighbouring sheet is not proven.
- **On PHerc1447 it is not shown that the output follows letters** rather than denser parts of the line. We moved the labels along the sheet as a check. The check held in only 514 of 1,000 random draws of blocks, about a coin toss. PHerc0841 passed it clearly.
- **Only 12 of the 1,472 crops were fully stored on our disk;** the rest were read with missing parts left black. So this is not the route's figure on a full scan.
- **The labels are development labels,** possibly made with a model's help, and PHerc1447 has been used before.
- **A separate recount from the stored scores confirmed the choice:** all 800 figures equal to the first scoring. The recounter, an AI agent, had seen the 43.2% and 45.6% for PHerc1447 beforehand and did not recount the AUC. The bootstrap intervals differ slightly, because the random numbers were drawn in another order: −3.86 to −0.73 for PHerc1447, −3.07 to +2.44 for PHerc0841. The recount, too, leaves the direction on PHerc1447 uncertain, since the sensitivity version points the other way.

**PHerc0306B, one line of writing on winding w074, the same points for both:** 4,885 marked ink cells, 11,867 background cells, 593 false calls for each. Its labels were drawn with Reader V3 in view.

| Ink found, at the same false calls | Thinning | Fade |
|---|---:|---:|
| At the face | **2,836 (58.1%)** | 2,550 (52.2%) |
| Mean over ±4 voxels | **2,855 (58.4%)** | 2,679 (54.8%) |
| Greatest within ±4 voxels | 2,902 (59.4%) | **2,954 (60.5%)** |

At +12 voxels off the sheet, on marked ink, the thinning made 75 calls and the fade 14 (nine-plane means at the forward cutoffs); at −12 both made none.

**A supplied surface reads better there.** On the same cells, at the same 593 false calls, Reader V3 finds 3,735 to 3,852 of the marked cells (76.5 to 78.9%) on a surface that is given to it, in the two ways of reading the whole surface. The package finds its own surfaces and gets 2,855 (58.4%). It is also uneven: at the weakest of the four positions it finds 204 of 1,273 cells, 16%.

**PHerc0841, six tiles on three sheets,** 60,213 points, steps of 88:

| AUC | Thinning | Fade |
|---|---:|---:|
| Mean, greatest within ±4 voxels | .8437 | .8524 |
| Mean, at the face | **.8521** | .8447 |
| w00, ag896, ag405, greatest within ±4 | .8648, .8613, .8050 | .8708, .8624, .8240 |

The [test in full](../SPEED.md) gives .8400 for the first row, on the same points, and not .8437. The run behind this table took the answer of each crop at the points before blending, and it lacked blocks of the scan at the rims. The newer run took the finished 8-bit volume, with all blocks there. We did not find out which part makes the difference.

**Ink and papyrus by distance from the face,** PHerc0841, each as a share of its own ink peak:

| Distance, voxels | 0 | 2 to 4 | 6 to 8 | 10 to 14 | 16 to 20 | 22 to 28 |
|---|---|---|---|---|---|---|
| Thinning: over ink | 1 | .94 | .72 | .45 | .35 | .37 |
| Thinning: over bare papyrus | .41 | .42 | .43 | .46 | .46 | .44 |
| Fade: over ink | 1 | .88 | .57 | .34 | .30 | .32 |
| Fade: over bare papyrus | .36 | .36 | .38 | .40 | .40 | .38 |

In each band from 10 to 14 voxels on, the mean over ink is no higher than over bare papyrus, with either filter. Single distances can differ: at exactly 10 voxels ink still answers more with the thinning, .55 against .46 on one side and .51 against .43 on the other. A softer filter lowers these levels by itself; that alone does not show ink kept in the right place.

**A weaker mark close to a stronger one is mostly hidden** (generated data). The thinning keeps 0 to 22% of it at 6 voxels and 0 to 2% at 9; the fade kept 41% and 14%. At 12 voxels both keep it, except one blurred in depth and half as strong. At 15 both keep it.

**Near ties between layers.** Where two layers answer almost alike, the last digits of a floating-point sum decide which is strongest, so a different layer may then win. Changing only the convolution algorithms (cuDNN's "deterministic" switch) changed 0.00344% of the pooled voxels of the 24 crops by more than half a step, by up to 127 of 255. Only these scores were measured; whether a stroke shifted was not. The tested card may use reduced precision (TF32) in its convolutions; cards before the Ampere generation do not have it. The effect of that is not measured. The package sets TF32 explicitly as torch's default (on for convolutions, off for matrix products) and records it, with the cuDNN and driver versions, in `run.json`. In the runs we tested, on the same card and libraries, the answers were the same from run to run. Another card, driver or library version may change a few voxels. The package keeps the switch as it was when the method was measured, and records it with every run.

**Limits of these figures.** Every ink figure from a scan comes from regions that also shaped the method or were looked at before. PHerc0841 gives no letter positions; its figures measure telling ink from papyrus, not reading.

## Export check

On a PHerc0813 development box, from a clean copy, all 24 crops equal the reference route to the last bit, and the written volume equals the route's crop answers, blended in the runner's whole numbers, at all 150,994,944 voxels of the box. Only 87,228,416 of these lie inside the crops; the rest are zero by construction, so the crops are the real test. The container writes the same 128 blocks; both runs used three streams. That one and three crops at a time give the same blocks was shown on this box with earlier versions, and later on PHerc0841 ([SPEED.md](../SPEED.md)). No label was used. The comparison with the reference route was made with the version before the last repairs and not repeated; the comparison with the container was repeated with this version, with the same result. The files that work inside a crop (`route.py`, `sheets.py`, `network.py`) and `settings.json` are the same bytes in both versions; `volume.py`, `blend.py` and `__main__.py`, which read the scan, join the crops and write the output, are not. This shows that the package, as it was then, ran the method we measured. It says nothing about how well the method reads.

## What is ours and what is not

Reader V3's weights and network are public work of others ([THIRD_PARTY.md](THIRD_PARTY.md)). No network trained by us is in this package; those we trained in development are in [TRAINING_DATA.md](TRAINING_DATA.md#4-networks-we-trained-that-are-not-in-this-package). The sheet finder, the written side from fibres, the thinning and the runner are ours.

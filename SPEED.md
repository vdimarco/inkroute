# The speed and accuracy test in full, and its limits

The [front page](README.md) gives the result in short. This page holds the rest: what stood on the front page before it was made shorter, the figures and the limits. Further limits are on other pages, among them [METHOD.md](entry/METHOD.md), [CHECKLIST.md](entry/CHECKLIST.md) and the [instructions](entry/README.md). What was corrected or added is in [a list of its own](CHANGES.md).

[Evidence](#evidence) · [other programs](#other-public-programs) · [the second scroll](#the-second-scroll-pherc1447) · [three readings and blank papyrus](#three-readings-a-range-and-blank-papyrus) · [how the test rules changed](#how-the-test-rules-changed) · [every run](#every-run-and-how-to-repeat-the-test) · [limits](#limits) · [details](#details-of-the-speed-test)

In short:

- Speed at the steady rate, against vesuvius-ink3d at its default settings, the one program we ran: .29 to .47 of its time in the three pairs that decide, on one box of PHerc0841 (whole runs 610 to 997 seconds against 1,654 to 1,748), while on sheet ag896 our AUC is .0175 lower and one box took .54 of its time. On PHerc1447 it was .36 to .46 on four of six small boxes (1,361 against 2,817 seconds); the other two, w058_1 and w060_2, were disturbed twice and have no time.
- We loosened a rule of that test when we knew earlier run times. Without that, none of the three pairs that decide would count.
- Accuracy against vesuvius-ink3d: no order shown on either scroll. Our higher mean on PHerc0841 comes from one sheet of three. Two other programs publish higher scores than ours.
- At the cutoff that finds 80% of the marked ink, inkroute marks 23.8% to 32.7% of the blank papyrus, over both scrolls and three readings: more than vesuvius-ink3d in five of six comparisons.
- Not shown: letters, a whole region, or an independent test. The labels of both scrolls had shaped our settings.

What the program offers:

- **Ink scores without a finished segmentation.** It reads the raw CT in small crops, finds the sheets inside each crop by itself, and writes one volume of ink scores in the shape of the scan, in which a 0 can also mean not read. It needs no mesh and no centre line. With a surface, `look.py` shows the scores on it.
- **The same settings for every scroll.**
- **You can stop it and go on.** The result was the same, byte for byte, on the same card: in small tests of this version on made-up volumes, in one test of it on a box of PHerc0841 (420 crops, all read, three streams, stopped twice), and in two larger tests of an earlier version with another filter. The largest run on a complete copy of its box had 880 crops, all read. The other test visited 10,360 crops and read 2,375. **It used a partial copy, with 336 of the 5,148 blocks of its box (6.5%), and tests stopping and going on, not reading.** On the same card the result had the same bytes on 880 crops of a real scan with an earlier filter. What this version does after a disk fault was tested on made-up volumes only, and a power cut on a real scan not at all.
- **It can split a job over several cards,** all writing into one output folder. We have tested the parts on one card only.

The ink reader is **Reader V3, by Domenico Russo**. That is his work and not ours. No network trained by us is in this package. In development we trained some that are not used, also on two judged volumes, PHerc1447 and PHerc0211, below their reserved thirds ([where](entry/TRAINING_DATA.md#4-networks-we-trained-that-are-not-in-this-package)). The sheet finder, the choice of the written side, the filter and the runner are ours.

## Evidence

Reading ink without a mesh is not new. [HerculeX](https://github.com/adambetka2/HerculeX), by Adam Betka, starts from the raw scan and the scroll's centre line, by default with the same reader. It lays out whole scrolls as flat ink maps; inkroute gives a score volume. We have not run it. Several public programs now score ink in 3D from the raw scan; [below](#other-public-programs) we list those we know. We compared ours with one of them, [vesuvius-ink3d](https://github.com/yuichi916/vesuvius-ink3d) by ViewsEngineer (GitHub account yuichi916, MIT). It uses the same reader, needs no mesh or centre line, and can also resume and split a job. We ran it as released (commit 770107e) beside ours on one RTX 4090, with the same weights and each program at its defaults. **We compared the two on two scrolls: PHerc0841, and six small boxes of PHerc1447.** Unless PHerc1447 is named, the figures below are for PHerc0841. We have not run the others, so we do not say that ours is faster or better than they are.

**A check on our use of their program:** their own scorer, on the output we made with it, gives .8343, as they publish. This checks the scores and not the speed. This was on PHerc0841. For PHerc1447 they publish no figure on our points, so that check does not exist there.

**Their speed switch was off.** vesuvius-ink3d has an experimental faster form of its widest blur, `TANREAD_WIDE=1`. It is off by default. We timed the default and do not know what the switch saves.

### Accuracy on PHerc0841

**No order shown.** The 95% range of the difference in the mean is −.0451 to +.0749 ([how it was found](#three-readings-a-range-and-blank-papyrus)). We do not say that ours finds more ink. The table gives the AUC (1 is perfect, .5 is chance) on 60,213 labelled points, the ones that vesuvius-ink3d uses as its benchmark. Its author took the six tiles and three sheets from [villa pull request 2877](https://github.com/ScrollPrize/villa/pull/2877) by DeepakEz, and the meshes and ink labels from the public PHerc0841 data of the Vesuvius Challenge. Sheet names are the organisers'. The first four rows are means over 3 voxels to each side of the sheet. Theirs leaves out missing voxels there, as its author advises.

| | Ours | vesuvius-ink3d |
|---|---:|---:|
| Sheet w00 | .8690 | .8777 |
| Sheet ag896 | .8540 | .8715 |
| Sheet ag405 | .8373 | .7538 |
| **Mean of the three** | .8534 | .8343 |
| Same, plain mean over 4 voxels to each side | .8543 | .8336 |
| Same, greatest within 4 voxels | .8400 | .8255 |

No script in this package makes the column of vesuvius-ink3d.

**The higher mean rests on one sheet, ag405.** There ours is .0835 higher. On w00 it is .0087 lower and on ag896 .0175 lower. By tile, theirs is higher on four of the six.

**The size of the gap depends on the weights.** Each sheet counts a third, as in their benchmark. But ag405 is one tile of the six and 10,558 of the 60,213 points. Weighted by points, the gap would be smaller.

**Why [METHOD.md](entry/METHOD.md) gives .8437 and this page .8400** for "greatest within 4 voxels": the older run took the answer of each crop at the points before blending, and it lacked blocks of the scan at the rims; the newer one took the finished 8-bit volume, with all blocks there. We did not find out which part makes the difference.

**With other settings theirs scores higher on these points.** Its [results page](https://github.com/yuichi916/vesuvius-ink3d/blob/770107e72c785aa202f92a31e0ed4d9a7c7f85fc/RESULTS.md) gives, with the same mean over 3 voxels, .8380 with Reader V4 and .8400 with an earlier sheet tracker, both in patches of 224 pixels, against .8343 for its default. Its author kept the default because it did better on PHerc1447. Against .8400 our .8534 is .0134 higher and not .0191. We ran the default only. Our program takes Reader V3 only, not the newer V4 and V5.

### Other public programs

These public programs also score ink in 3D from the raw scan without a mesh: [vesuvius-ink3d](https://github.com/yuichi916/vesuvius-ink3d) (yuichi916, the same author as ViewsEngineer), incrop-3d-ink (Grudgeboy), [vesuvius-3d-recto-stos](https://github.com/ericnyt/vesuvius-3d-recto-stos) (ericnyt), vesuvius-local-3d-ink (AmfixXx), vesuvius-3d-ink (greenbrettmichael), RectoInk 16 (ozisautonomoussystems), [ink3d](https://github.com/ToukoUrsin/ink3d) (ToukoUrsin) and [vesuvius-3d-ink](https://github.com/yupengtang/vesuvius-3d-ink) (yupengtang). Some need the scroll's centre line. We have run only vesuvius-ink3d and know the others from their pages, read between 20 and 24 December 2026. We know of others from our notes of 20 December 2026: flywheel (VividhDesign), toskaman, fenix, axiom-archivist and a stos version by AndreBurnt; we have not looked again whether they are still public. Some of the listed programs publish higher scores than ours:

**Other programs that read the raw scan, on the same points.** AUC, mean of the three sheets. Compare within a column only:

| Program | Reader | At the point | Mean over 3 voxels to each side | Greatest within 4 voxels | Whose figures |
|---|---|---:|---:|---:|---|
| **inkroute** | Reader V3 | .8516 | .8534 | .8400 | ours |
| vesuvius-ink3d, default | Reader V3 | .8315 | .8343 | .8255 | ours, from our run of it |
| [yupengtang](https://raw.githubusercontent.com/yupengtang/vesuvius-3d-ink/main/benchmark/results_0841.json) | Reader V3 | .8536 | .8584 | .8584 | by its author |
| the same, its released half-size file | Argus V3 | .8764 | .8799 | .8778 | by its author; the same when we read the file |
| [ToukoUrsin](https://raw.githubusercontent.com/ToukoUrsin/ink3d/HEAD/docs/metrics_2877.json) | Reader V3 | .7907 | .7965 | .8498 | by its author |
| [ericnyt](https://raw.githubusercontent.com/ericnyt/vesuvius-3d-recto-stos/HEAD/eval/pr2877_pherc0841_exact.json) | Argus V3 | .7503 | not given | .8117 | by its author |

We read the figures of the last four rows on 23 December 2026. We have checked those of the released half-size file, as said below, and none of the others. Their links follow a moving branch, so the figures behind them can change. **yupengtang gives higher means than ours in all three readings, also with our reader.** ToukoUrsin is higher than ours by the greatest within 4 voxels and lower in the other two readings. With our reader and the mean over 3 voxels, yupengtang gives .9099, .8774 and .7880 on w00, ag896 and ag405, against our .8690, .8540 and .8373. So, like vesuvius-ink3d, that row is ahead of ours on w00 and ag896 and behind on ag405. We do not know why. The released half-size file, with Argus V3, gives .9193, .8830 and .8374: ahead of ours on w00 and ag896, and level on ag405 (.0001 apart).

On the 60,213 public PHerc0841 points, the half-size file [PHerc0841.zarr/1](https://huggingface.co/datasets/yupengtang/vesuvius-3d-ink/tree/3f5cbbe95ad7e97b97a36bf80d50f8ff85d88466) that yupengtang released has a mean AUC over three sheets of .880, against our .853 (mean over 3 voxels to each side). We read the parts of that file under these points ourselves and got the figures its author published. The file was made with another reader (Argus V3; ours uses Reader V3), and we have worked out no range for the gap. Settings of both programs were chosen with labels of this scroll in view, so this is not an independent test of either. In the other two readings the file has .876 against .852 at the point, and .878 against .840 by the greatest within 4.

The rows are not quite alike. yupengtang needs the scroll's centre file and reads each tile twice. The Reader V3 row was scored before rounding to 8 bits. The Argus V3 row is the finished 8-bit file at half size, in which each voxel is the mean of eight. Ours is the finished 8-bit volume at full size and needs no centre file. We have no range for the difference between ours and any of the last four rows, so no order is shown there either; with our reader, yupengtang is ahead by .0050 in the mean over 3 voxels. None of this is an independent test: we, yupengtang and ToukoUrsin all chose settings with these labels in view. Four of the listed programs have no row. For RectoInk 16 our notes hold figures on nearly the same points, 60,200 on PHerc0841: .740 at the point and .820 by the greatest within 4, by its author, not checked by us; by the same notes three of its readers knew this scroll. For the programs of greenbrettmichael, AmfixXx and Grudgeboy our notes hold no figure on these points.

**Others on the same points.** These figures are from [villa pull request 2877](https://github.com/ScrollPrize/villa/pull/2877), measured by its author and not by us:

| | AUC, mean of the three sheets |
|---|---:|
| stos, a 3D ink model, on the same scan of 9.366 um, greatest within 4 voxels | .546 |
| stos on the finer scan of 2.403 um, greatest within 16 voxels, its best figure | .610 |
| Reader V3 on the published mesh, a flat map, at the point | .875 |

Read them with care. The pull request was still open on 22 December 2026. An automatic reviewer checked the mapping of the points and a run on 16 of them, but not the full table, because it could not get the exact Reader V3 maps. For the greatest within 4 voxels, vesuvius-ink3d publishes .8257 for itself; we measured .8255. stos had not been trained on this scroll, and our settings had seen these labels. The last row needs a finished surface and is no "greatest within 4 voxels", so it is no like-for-like comparison with ours.

### Speed on PHerc0841

![Times and AUC of both programs on PHerc0841](results.svg)

The picture shows PHerc0841 only. The second scroll is [below](#the-second-scroll-pherc1447). Runs 1 to 3 are the three pairs of the second set. Without the [second change of the rules](#how-the-test-rules-changed) none of them would count. The first set, partly beside a computer game, is not in the picture: ours took up to 1,177 seconds there, theirs up to 2,252.

**Speed on PHerc0841.** At the steady rate, our program needed .30 of the time of vesuvius-ink3d for the same volume (second set, median of three pairs; the ratio of the two medians is .29; the single pairs gave .47 on slow processor cores only, and .29 and .30 with some fast cores), while whole runs on the small test box, from start to exit, took 997, 615 and 610 seconds with ours and 1,732, 1,748 and 1,654 with theirs, and on sheet ag896 our AUC is .0175 lower than theirs.

The same, pair by pair, with every ratio rounded up. All of these runs read the same box on sheet w00. **On PHerc0841 it is also the place where our scores are weakest:** AUC .7827 against .8333 for theirs. The lower AUC on ag896 stands beside every line too. "Cores" are the eight processor cores that a pair could use. The box has 617 x 478 x 581 voxels (z, y, x) of 9.366 um, or 5.8 x 4.5 x 5.4 mm:

| Pair | Cores | Steady rate, ours over theirs | Whole run, ours | Whole run, theirs |
|---|---|---:|---:|---:|
| Second set, pair 1 (repeat) | slow only | .47 | 997 s | 1,732 s |
| Second set, pair 2 | 3 fast, 5 slow | .29 | 615 s | 1,748 s |
| Second set, pair 3 | 3 fast, 5 slow | .30 | 610 s | 1,654 s |
| First set, pair 1 (repeat) | 3 fast, 5 slow | .32 | 639 s | 1,649 s |
| First set, pair 2, beside a game | slow only | .43 | 1,177 s | 2,252 s |
| First set, pair 3, beside a game | slow only | .47 | 1,135 s | 1,969 s |

**The speed depends on the processor.** In the second set pair 1 had only slow cores, pairs 2 and 3 had three fast ones among their eight. Against the mean of those two, slow cores cost our program about 63% more time and theirs about 2%, which is within their own spread. So on PHerc0841 it was about .3 with some fast cores and just under .5 on slow cores only, with one stream on this card, and on ag896 our AUC is .0175 lower. On PHerc1447, on slow cores only, it was .36 to .46. That the cores cause this is the best explanation in the logs and no experiment. Our queue chose the cores; both programs of a pair had the same ones.

**With three streams.** The runs above used one stream. On 22 December 2026 we timed `--streams 3` against theirs on the same box, in three rounds, on slow processor cores only, and on ag896 our AUC is .0175 lower. Ratios are rounded up:

| Round | Steady rate, ours over theirs | Whole run, ours | Whole run, theirs |
|---|---:|---:|---:|
| 1 (repeat) | .38 | 746 s | 1,640 s |
| 2 (repeat) | .32 | 672 s | 1,728 s |
| 3 (repeat) | .33 | 693 s | 1,714 s |

All three first tries were void, because our queue had paused them for heat; in the first two our watcher of the card was also blind for up to a minute. The first two, unlike the rounds in the table, also had one fast core among their eight. The first tries took 733, 743 and 638 seconds with ours and 1,698, 1,672 and 1,549 with theirs. There was no run with one stream beside these, so they do not show that three streams are faster than one. The output was the same, byte for byte, as with one stream. Our watcher of the card is known to miss short visits of other programs; it wrote down one in round 2 and one in round 3. All twelve runs are in `speed-test/streams3.tsv`; they change no verdict.

**By whole runs** instead of the steady rate, ours over theirs is .37 (median of pairs) and .36 (ratio of medians) in the second set, and .53 and .58 in the first. On slow cores only, the second set gave .58 (its pair 1), and on ag896 our AUC is .0175 lower. The one box on ag896 that took .54 at the steady rate took .63 by whole runs; the four boxes of PHerc1447 that count took .44 to .54. Under our older rule, which also asked for at most one half by whole runs, the second set would have passed and the first would have failed.

### The second scroll, PHerc1447

On a second scroll, PHerc1447, the mean AUC is .8497 with inkroute and .8472 with vesuvius-ink3d: no range, so no order. As to speed, inkroute needs less time at the steady rate on every box that counts: .45 of theirs (median; .36 to .46), and 1,361 against 2,817 seconds from start to exit on 4 of 6 boxes. The test used six small boxes at one place, which is close to one sample. They were timed on slow processor cores only, and 2 of them had to be timed again because other programs came onto the card or left it; 2, w058_1 and w060_2, were disturbed twice and have no time. Both sheets, w058 and w060, had shaped our settings before, and the choice of reader in vesuvius-ink3d too: this is no independent test.

| Box | First to run | Cores | Counts | Steady rate, ours over theirs | Whole run, ours | Whole run, theirs | AUC ours | AUC theirs |
|---|---|---|---|---:|---:|---:|---:|---:|
| w058_0 | ours | slow only | yes | .46 | 351 s | 655 s | .8608 | .8521 |
| w060_0 | theirs | slow only | yes | .45 | 340 s | 646 s | .9388 | .9314 |
| w060_1 | ours | slow only | yes | .44 | 289 s | 649 s | .7644 | .8233 |
| w058_1 (repeat) | theirs | slow only | no: four short visits | .35 | 266 s | 694 s | - | - |
| w058_1, first try | theirs | slow only | no: a desktop program came onto the card | .45 | 256 s | 521 s | .8701 | .9413 |
| w058_2 | ours | slow only | yes | .36 | 381 s | 868 s | .9575 | .9532 |
| w060_2 (repeat) | theirs | slow only | no: a desktop program came onto the card, and four short visits | .38 | 380 s | 865 s | - | - |
| w060_2, first try | theirs | slow only | no: a desktop program left the card, and 13 short visits | .34 | 370 s | 928 s | .6100 | .4011 |
| Sheet w058 | | | | | | | .8897 | .8894 |
| Sheet w060 | | | | | | | .8097 | .8050 |
| **Mean of the two sheets** | | | | | | | .8497 | .8472 |

This scroll had no verdict of its own: the rule was fixed for PHerc0841. The limit of that rule, one half at the steady rate, was exceeded on 0 of the 4 boxes here. The queue gave the first job slow cores only; on PHerc0841 slow cores cost our program about 63% more time and theirs about 2%. We did not start again on fast cores. All six boxes lie together, within 7 mm of one place, and the boxes of the two sheets overlap, so this is close to one sample. They were chosen by how few blocks of the scan were missing on our disk, not at random; the missing blocks were then downloaded, before any run. Our filter was chosen on these two sheets, and we had compared ways of viewing the output on them; vesuvius-ink3d had chosen its reader on them. Which program gains more from that is not known. Before the repeats we waited for a quiet card, 45 minutes at most; that was decided before any score.

A desktop program stayed on the card all through the pair of w058_2; by our rule that does not make a pair void. **But that pair is tilted in our favour:** theirs spent 860 seconds in its crop loop there, against 638 to 645 on the other three boxes that count, each time for 75 crops (33 to 35% longer), while ours took 3 to 10% longer for each crop. The .36 is from this pair. Without it the ratios are .44 to .46, the median stays .45, and the whole runs are 980 against 1,950 seconds, just over one half. In the first try of w058_1 the same program came only in the last second; that pair is void and gave .45. The pair of w060_1 had one visit of 10 seconds.

**What the AUC here is:** as in the first four rows of the PHerc0841 table, the mean over 3 voxels to each side, on 60,773 labelled points: 29,086 on w058 and 31,687 on w060. The ink labels are by YoussefMoNader (CC BY-NC 4.0) and may have been made with a model's help. The AUC of a box is that of its first run, also where the time does not count, because a visitor on the card changes the time and not the output. The two means differ by .0025, and we draw no order of the two programs from that. On two boxes ours is clearly lower: w058_1 (.8701 against .9413) and w060_1 (.7644 against .8233). On w060_2 neither is good: ours has .61, and theirs, .40, is below chance. **By the plain mean of the boxes our higher mean rests on that one:** it is .8336 with ours and .8171 with theirs, but .8783 and .9003 without w060_2. Then theirs is ahead. We did not work out the sheets without that box. All 16 runs are in `speed-test/runs1447.tsv`.

### Pictures

**No pictures here.** We made side-by-side pictures of the scan, our output and theirs on all three sheets. They show ink of PHerc0841, so we publish them only if the Vesuvius Challenge team agrees. We can send them to the team.

### Three readings, a range, and blank papyrus

On 23 December 2026 we scored the stored outputs of both programs once more, on the same points. No scan was read again. A point can be read in three ways: the score at the point; the mean over 3 voxels to each side of the sheet; or the greatest score within 4 voxels. Before the count we knew the AUCs of both programs in the mean over 3 voxels and by the greatest within 4, ours at the point, and that our higher mean comes from ag405 alone. We then fixed two things. Every figure goes on this page, good or bad. (We did not keep this in full: the cutoffs, most of the counts of points, and most AUCs with a missing voxel counted as 0 stand only in [`readings.tsv`](speed-test/readings.tsv).) And if the 95% range of the difference in the mean over 3 voxels holds 0, this page says "no order shown". All 79 AUCs that we had stored came back the same.

**PHerc0841: no order shown.** In the mean over 3 voxels, our mean AUC less theirs is +.0191, with a 95% range of −.0451 to +.0749.

| Reading | Program | w00 | ag896 | ag405 | Mean | 95% range of the mean | Ours less theirs | 95% range of the difference |
|---|---|---:|---:|---:|---:|---|---:|---|
| At the point | inkroute | .8642 | .8529 | .8377 | .8516 | .8009 to .8906 | +.0202 | −.0415 to +.0750 |
| | vesuvius-ink3d | .8741 | .8690 | .7513 | .8315 | .7746 to .8821 | | |
| Mean over 3 | inkroute | .8690 | .8540 | .8373 | .8534 | .8027 to .8918 | +.0191 | −.0451 to +.0749 |
| | vesuvius-ink3d | .8777 | .8715 | .7538 | .8343 | .7763 to .8850 | | |
| Greatest within 4 | inkroute | .8626 | .8540 | .8035 | .8400 | .7869 to .8846 | +.0145 | −.0411 to +.0626 |
| | vesuvius-ink3d | .8610 | .8665 | .7491 | .8255 | .7667 to .8773 | | |

- **Our higher mean comes from ag405 alone.** At the point and in the mean over 3 voxels, vesuvius-ink3d is ahead on the other two sheets. By the greatest within 4 voxels it is ahead on ag896, and ours is ahead on w00 by .0016.
- **"No order shown" does not mean equal.** A range this wide can hide a real difference in either direction.
- **What the range covers.** It comes from 2,000 draws of blocks of points, the same blocks for both programs. It holds for these three sheets only. It is probably too narrow, because neighbouring blocks are not independent: with two equally good made-up programs the rule named a winner in 7.8% to 18.5% of the tries, where 5% were promised. A wider range would hold 0 too.
- **Missing voxels.** By the greatest within 4 voxels, a partly known place counts for vesuvius-ink3d with its known share only, as in its own scorer. This can lower its score, at no more than 142 points here and 600 on PHerc1447.

**Ink found at 5% false calls, PHerc0841.** On the 60,213 labelled points of six tiles, with each program allowed the same 2,208 false calls, inkroute finds 56.5% of the marked ink and vesuvius-ink3d 49.5%. The difference is 7.1 points (56.54 less 49.49), with a 95% range of +0.2 to +15.5. **We do not claim that ours finds more ink.** The range is probably too narrow, and one only about 1.03 times as wide would contain 0. The difference is not shown without tile 2_0 (+2.6 points, −2.8 to +9.1), nor on the three tiles 0_1, 0_2 and 1_0 (+1.2 points, −5.9 to +9.5), the only ones on which we had no exact comparison of the two ink counts before (we had seen their AUC, our own count and a rough estimate of the other for the three together), nor at 1% or 10% false calls. By AUC, vesuvius-ink3d is ahead on two of the three sheets, and no order is shown. This was not a blind test: we knew the six-tile totals before we fixed the rule, and the labels of this scroll helped to choose our settings. Our rule, fixed before this count, calls the result a weak lead for inkroute. False calls are counted on the sheet only. On the tiles 0_0, 1_1 and 2_0, the three where we counted both programs 12 voxels above it, inkroute makes more calls, 3,216 against 2,242 of 30,680 places. Below it they are about level, 4,276 against 4,205. All figures are means over 3 voxels to each side, except these off-sheet counts, whose cutoffs come from the mean over 4. The 57.0% in METHOD.md is from an older run, as a mean over 4 voxels. The cutoffs come from the labels of the same tiles, so nobody reaches these shares on a scroll without labels.

**Blank papyrus.** The table gives the share of the points labelled blank that a program marks, at the highest cutoff that still finds 80% of the points labelled ink, all sheets together. Each program has its own cutoff. Lower is better:

| Reading | PHerc0841, inkroute | PHerc0841, vesuvius-ink3d | PHerc0841, ToukoUrsin, by its author | PHerc1447, inkroute | PHerc1447, vesuvius-ink3d |
|---|---:|---:|---:|---:|---:|
| At the point | 24.4% | 24.1% | 35.3% | 32.7% | 28.2% |
| Mean over 3 | 23.8% | 23.3% | no figure known | 32.4% | 27.1% |
| Greatest within 4 | 23.8% | 25.4% | 22.1% | 29.7% | 26.8% |

- **By the greatest within 4 voxels, inkroute marks 23.8% of the blank points on PHerc0841, above the 22.1% of ToukoUrsin (by its author).** At the point it marks 24.4%, not above the 35.3% of ToukoUrsin (by its author). We read [those figures](https://raw.githubusercontent.com/ToukoUrsin/ink3d/HEAD/docs/negative_control.json) on 23 December 2026 and have not checked them.
- **inkroute marks more blank papyrus than vesuvius-ink3d in five of the six comparisons.** The exception is the greatest within 4 voxels on PHerc0841.
- **On PHerc1447 the shares are higher:** over the three readings inkroute marks 29.7% to 32.7% and vesuvius-ink3d 26.8% to 28.2%.
- **On PHerc0841 it is uneven.** In the mean over 3 voxels, at the same cutoff, inkroute marks 40.8% of the blank points on ag896, 16.0% on w00 and 19.7% on ag405. Nearly half of its wrong marks (5,159 of 10,498) lie on ag896. The counts by sheet are not in `readings.tsv`.
- These shares have no range, so they show no order either.

**PHerc1447 in the same three readings,** without a range and without a verdict, because the six boxes lie within 7 mm:

| Reading | Program | w058 | w060 | Mean |
|---|---|---:|---:|---:|
| At the point | inkroute | .8886 | .8130 | .8508 |
| | vesuvius-ink3d | .8863 | .8038 | .8450 |
| Mean over 3 | inkroute | .8897 | .8097 | .8497 |
| | vesuvius-ink3d | .8894 | .8050 | .8472 |
| Greatest within 4 | inkroute | .9073 | .7931 | .8502 |
| | vesuvius-ink3d | .8974 | .7934 | .8454 |

**Points with a score of exactly 0,** as a share of all points:

| Reading | PHerc0841, inkroute | PHerc0841, vesuvius-ink3d | PHerc1447, inkroute | PHerc1447, vesuvius-ink3d |
|---|---:|---:|---:|---:|
| At the point | .246% | .005% | .074% | .091% |
| Mean over 3 | .051% | .000% | .028% | .031% |
| Greatest within 4 | .038% | .000% | .003% | .023% |

Every 0 of vesuvius-ink3d here is a point where it gives no answer. inkroute does not mark such points, so its 0 can also be a place that the filter set aside.

**How many of the points at 0 are labelled ink.** For each program and reading, out of all its points at 0:

| Reading | PHerc0841, inkroute | PHerc0841, vesuvius-ink3d | PHerc1447, inkroute | PHerc1447, vesuvius-ink3d |
|---|---:|---:|---:|---:|
| At the point | 0 of 148 | 1 of 3 | 44 of 45 | 33 of 55 |
| Mean over 3 | 0 of 31 | none | 17 of 17 | 16 of 19 |
| Greatest within 4 | 0 of 23 | none | 2 of 2 | 13 of 14 |

On PHerc1447 a 0 of inkroute is nearly always a place labelled ink. These are few points, of more than 60,000 on each scroll, but a 0 there does not mean "no ink".

The AUCs, the ranges, the cutoffs and the counts of points of both programs are in `speed-test/readings.tsv`. The program that made these tables is not in the package. `score_points.py`, which is in it, gives our own AUCs on PHerc0841 in the mean over 3 and by the greatest within 4 voxels ([how](entry/README.md#check-our-accuracy-table)). Both scrolls had shaped our settings before, so this is no independent test.

### How the test rules changed

Two of our changes to the rules made the test easier to pass. **First,** before any timed run, we took whole-run times out of the rule; the row "The rule" [below](#details-of-the-speed-test) says why, and what the old rule would have given. **Second,** we allowed up to three short visits of other programs to the card in a pair of runs. How that came about:

**Why there are two sets of runs.** Each set has three pairs, one run of each program in a pair. During the first pair of the first set a computer game was started on the same card, and it ran on beside the other two pairs. That pair was tilted in our favour. So we made the rule for void pairs stricter and fixed that a second set, without the game, decides, whatever the first one says. We had seen no score of these runs by then, but we did know the run times of five of the six runs and an estimate of the steady rates of two pairs. That estimate, not checked, put both pairs on the passing side of our rule. The stricter rule at first voided a pair for any other program with 1,000 MiB or more of the card that came or went during it. Then we saw short visits of that kind during other runs. Before the second set and before any score we loosened the rule: it now allows up to three visits under 60 seconds in a pair. By then all run times of the first set stood in our log, except those of its repeated pair 1, which ran later. **Without that change, pairs 2 and 3 of the second set and the repeat of its pair 1 would be void as well, and the set that decides would have no valid pair.** The first set, with its first pair repeated, gave .43 (median of three pairs) and .47 (ratio of the medians) at the steady rate, with whole runs of 639, 1,177 and 1,135 seconds for ours and 1,649, 2,252 and 1,969 for theirs, and with the same lower AUC on ag896. By itself it would have met the speed part of the rule. Void pairs, short visits of other programs and the steady rate are explained in the [details of the speed test](#details-of-the-speed-test).

### Every run, and how to repeat the test

In the folder [speed-test](speed-test):

- **`runs.tsv`:** all 29 runs timed before 16:00 on 22 December 2026, also the void ones, the warm-up and the other boxes. One run that we stopped after about two minutes is not in it (see "Order" below).
- **`streams3.tsv`:** the test with three streams: twelve runs, six of each program, six void; their logs are not here. **`auc.tsv`:** the AUC by sheet and by box, for PHerc0841 only.
- **`runs1447.tsv`:** the 16 runs on the six boxes of PHerc1447, 23 December 2026, with the first tries and the bounds of each box; eight of them count. Two short warm-up runs are not in it, and the logs are not here.
- **`readings.tsv`:** the AUCs, ranges, cutoffs and counts of points of [three readings, a range, and blank papyrus](#three-readings-a-range-and-blank-papyrus), for both scrolls.
- **`logs.txt`:** what both programs printed in the runs of `runs.tsv`, theirs with its settings. Only folder names are replaced. Our card log and watcher log are not here.
- **`times.py`** works out the ratios of both sets: `python times.py`; with three streams: `python times.py streams3.tsv`; on PHerc1447: `python times.py runs1447.tsv`. It also adds up the seconds of the pairs that count. It leaves out void runs and the other boxes.
- **`pair.sh`** runs one pair of your own with the same two command lines. It is not the script we ran: what only served our computer is left out, and it was tried with stand-ins for both programs only.

## Limits

The package holds no labels. Our own mean AUCs for PHerc0841, over 3 voxels and by the greatest within 4, and those by sheet can be checked with public labels, a card and six runs: [how](entry/README.md#check-our-accuracy-table). The 95% ranges, the ink found at 5% false calls, the shares of blank papyrus, the figures at the point, every AUC of PHerc1447 and the percentages below are our own and cannot be checked from the package.

- **No letters read.** No region has shown us letters that can be read in a row.
- **Two scrolls, and the labels of both are not fresh.** We used them while we built the program. This is no independent test, and it says nothing about speed or accuracy on a third scroll. On PHerc1447 six small boxes at one place were read, on slow processor cores only.
- **One card and one processor.** Speed was measured on one RTX 4090 in one computer, and it changed with the processor cores we got.
- **The sheet finder failed on one of two check scrolls.** Our rule asked for sheet shapes at least 15 points better than flat layers. PHerc0358 passed with 34 points. PHerc0846A failed with 6, and we do not know why. Neither block had ink labels, so this check measured no ink. PHerc0358 was not a fresh scroll: we had used another part of it before ([TRAINING_DATA.md](entry/TRAINING_DATA.md), section 3).
- **The written side can be wrong.** On PHerc0846B it agrees with a mesh on only 21% of the area; which of the two is right is not settled. The program chooses the side from the fibres in one crop. vesuvius-ink3d and HerculeX use the fibres too; vesuvius-ink3d keeps both sides where the sign is weak.
- **How often the written side was right:** we compared it with the organisers' published scroll centres. This is agreement with a centre and no proof of the true side. We counted points on traced sheets, and only where the centre lies less than 60 degrees off the sheet's normal. On all four scrolls the places were chosen where many sheets could be traced, so they are easier than most and say nothing about crushed parts. All four scans are at 113 keV. At 116 keV no such check was possible.

  | Scroll | Agreement | Was the scroll new to the rule? |
  |---|---:|---|
  | PHerc0125 | 99.5% | yes |
  | PHerc0813 | 98.3% | yes |
  | PHerc0211 | 97.5% | no, partly used to choose the rule's window |
  | PHerc0358 | 96.4% | yes |

  "Yes" means new to the present rule. An earlier fibre rule had been tuned on PHerc0125 and tried on PHerc0358. It failed and was dropped, and we knew that when we made the present one.

- **A side is always taken.** Where a crop gives no sign of the written side, the program takes one by default and does not say so. On sheets whose normal lies less than 30° from the z axis (sheets lying across it, or nearly) it looks for no sign, so a crop that holds only such sheets always gets the default.
- **The middle of a roll is fitted poorly.** On made-up round sheets the fit was poor when the middle of the roll lay in the crop, and good once it lay 150 voxels or more from the middle of the crop. We have not measured this on a scan.
- **Only scans of about 7.5 to 9.47 um a voxel fit.** Coarser ones are refused, because a crop would be over 2.5 mm. Finer ones are read with only a warning, although the method was made for 8 to 9 um. All our figures come from scans of 8.64 to 9.366 um.
- **Zeros upset the reader's contrast, also in a completely full crop.** The zeros are those of empty parts, and those where the flat square that the reader gets reaches outside the crop; on tilted sheets that can be most of the square. This is a known fault, not repaired. In 28 crops of PHerc0306B the scaling of the contrast failed altogether on 671 of the 1,444 layers checked, and it was shifted on others. A repair that we tested there with an earlier filter found, at the same number of false calls, 4.48 points more ink over all four positions and lost 10.54 points at one, where our rule allowed 3, so it was not adopted ([METHOD.md](entry/METHOD.md)).
- **The driver must be recent:** `nvidia-smi` must show CUDA 13.0 or higher.
- **On PHerc1447 it is not shown that the output follows letters** rather than denser parts of the line. As a check we moved the labels along the sheet: the agreement with the scores should then fall to half or less. On the whole sample it just did at the four short shifts that our rule counted, 1 and 1.5 mm to each side, but all four did so in only 514 of 1,000 random draws of its blocks. At 7 of 30 longer shifts, which the rule did not count because too few points were left, more than half remained. PHerc0841 passed clearly. The PHerc1447 sample was an earlier one, in which nearly all crops had missing parts, and not the six boxes of the comparison ([METHOD.md](entry/METHOD.md)).
- **Our filter loses ink on PHerc1447.** At 5% false alarms it found 43.2% of the marked ink; without it we found 45.6%. In a second sample both found 46.3%. The AUC fell in both samples: .785 with the filter against .830 without, and .813 against .832. Most of those crops had missing parts.
- **Ink is not shown to stay on one sheet.** With a cutoff fixed on PHerc0841, readings moved 6 voxels off the labelled sheet of PHerc0306B still call 30.6% of the marked ink sites on one side and 68.7% on the other; we had asked for under 10%. The reading at the sheet is higher than both on 73.4% of these sites, and on PHerc1447 on only 43.7%, where we had asked for more than half. Each reading is a mean over 4 voxels to each side of its own place, so a moved one shares three of its nine depths with the one at the sheet. Our filter itself copies an answer, at .8 of its strength, to about 6 voxels on each side; without the filter the last figure was 46.8%. The labels of PHerc0306B were drawn with Reader V3's output in view.
- **A cutoff from one scroll can fail on another.** Fixed on PHerc0841, it called ink on 25.21% of the marked background of PHerc0306B, where we had asked for under 10%; on PHerc1447 it called 3.86% ([METHOD.md](entry/METHOD.md), step 5).
- **A supplied surface does better.** On one line of PHerc0306B, at the same false alarms, the same reader found 76.5% to 78.9% of the marked ink on a supplied surface at its best settings. Our route found 58.4%.
- **The program was repaired after all timed runs** ([what changed](entry/README.md#what-changed-since-the-last-public-version)). Every time and every AUC here is of the program before the repairs. On one box of PHerc0841, 420 crops, with three streams on one card, the program before and after them wrote the same 160 blocks of scores. The speed test was not repeated.
- **No whole region has been run.** The largest run on a complete copy had 880 crops, all read; the larger one, on a partial copy, is at the top of this page. The largest 3D ink prize region would take 57 to 168 hours on one card ([calculated](entry/README.md#what-it-needs)).
- **Where theirs fits better:** it can read a scan from a public web address, and its output tells "no answer" from "no ink". Ours needs a local copy, and 0 can mean no ink, not read, no answer at a place in a crop that was read, or set aside by the filter. Theirs also has the public benchmark that we used here, a test on a 12 GB card, and results on more scrolls than these two, among them a picture of one line of PHerc0172. Its viewer takes points and normals and knows which scores are missing. Our `look.py` takes a tifxyz segment, and inside a block with scores it cannot tell a missing score from a 0. Two programs beside ours narrow this: `read_box.py` copies a box from its web address before reading it, and `was_read.py` writes a second volume that tells "not read" from "read", but not "no ink" from "set aside by the filter" or from "no answer" inside a crop that was read.
- **What ours has and theirs has not:** one output volume in the shape of the scan, with its voxel size, written by all parts of a job together; every package fixed by hash; and a run that goes on with the next tower when one crop fails. We read this in both programs' code and papers and did not test theirs for it.

**Thanks** to Domenico Russo, to ViewsEngineer (GitHub account yuichi916), to DeepakEz for the choice of the benchmark tiles, and to the Vesuvius Challenge team for the scans, meshes, labels and the villa code. These keep their own terms.

## Details of the speed test

| | |
|---|---|
| **Steady rate** | The time in the crop loop for each crop read, divided by the volume that one step adds. It leaves out the start and the rim of the box. Ours is multiplied by 1.174, because on a wide scroll it reads some crops twice |
| **The rule** | At most one half, for the median of the three pairs and for the ratio of the medians. The limit was set before any timed run. Also before any timed run we took whole-run times out of the rule, because an audit showed that small boxes cost our program more and that the old rule was hard to meet. That change makes the rule easier for us: by the old one the first set would have failed, with .53 and .58 by whole runs. For accuracy, our mean AUC may be at most .01 below theirs. We knew both accuracies on these points roughly before we set that limit, so this part is a check and no blind test |
| **When a pair is void** | The queue paused a run, or another of our queued jobs held the card. Or another program with 1,000 MiB or more of the card came or went during the pair and stayed 60 seconds or longer. Or there were more than three shorter visits. The part on other programs was added after the game, and at first it voided a pair for any such visit. Then we loosened it; when, why, and what would be void without that stands [above](#how-the-test-rules-changed). A void pair is repeated once; if the repeat is void too, there is no verdict |
| **Void pairs** | First set, pair 1: the game started during it. Second set, pair 1: four short visits, one more than the rule allows. Each was repeated once, and the repeat counts. No other pair was void |
| **Order** | The second set ran before the last of the other boxes, by our own choice while the test was going on. For this we stopped one run of our own program on the last box after about two minutes, set its output aside and ran it again from the start. The repeat of pair 1 of the first set came after the second set and its repeat. The rule did not change with the order |
| **Other programs on the card** | [A list by time](speed-test/other-programs.md), with a note on a service that we paused. During nearly all of the first set nobody watched for them |
| **All six boxes, one run each** | 5,317 seconds with ours and 10,245 with theirs. The first box counts with the void pair 1 of the first set, and a game ran during that pair and some of the other runs, so we draw nothing from these times. All runs here had slow processor cores only. At the steady rate four of the five other boxes gave .44 to .47, and **one, on ag896, gave .54, above our limit of one half;** a game ran beside 67% of our run there and none of theirs. The accuracy table uses the outputs of these runs and not their times |
| **Streams** | One, our default. **Our commands for real scans use three.** Beside these two sets that was timed once (later runs: "With three streams" [above](#evidence)): 671 seconds on the same small box, on slow cores only, where one stream took 997 and 1,009 (the second in the void pair 1 of the first set). That is no faster than our quicker runs with one stream and some fast cores (610, 615 and 639 seconds). It added about 17,000 MiB to what the card already held (about 21,900 in all). **Which to use:** `--streams 3` on a card with 24 GB, `--streams 1` where card memory is short. The output was the same bytes in all our tests |
| **Card memory** | 6,415 MiB with ours and 15,377 with theirs: the highest sample of the whole card less the level before the run, over the second set. **This does not show that theirs needs more.** Another program came onto the card during each of their three runs and during none of ours, and their highest samples in pairs 1 and 3, the 15,377 among them, fell within such a visit. In the repeat of pair 1 of the first set, where the watcher saw no visit, it was 6,031 with ours and 12,528 with theirs. In the first set, before any repeat, the highest single samples of ours were 17,474, 17,188 and 16,493. Each was one sample of a card log that takes one every 2 seconds, and they look like short visits of other programs. With three streams ours stayed near 17,000 for almost the whole run, 17,050 at most; that is more than theirs took in the run without a visit |
| **Recount** | A second program of ours, written separately and sharing no code with the first, gave the same verdict, the same void pairs, the same run times and the same steady rates. The figures of one row that decides nothing, "greatest within 4 voxels", differ by less than .000001. That is over its own strict limit, so by that limit it still counts as failed |

What changed on this page is in [CHANGES.md](CHANGES.md).

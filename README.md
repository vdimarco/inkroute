# inkroute: ink scores in 3D from the raw scan of a scroll

By Vaughn DiMarco. MIT licence for our own code.

inkroute is for people who have a scan and no segmentation yet. It reads the raw CT in small crops, at most 2.5 mm a side, and writes an ink score for every voxel. It looks for the sheets inside each crop by itself; on one of two check scrolls that failed (see Limits). It needs no mesh and no centre line. When you have a surface later, you look up the scores on it and do not run the model again.

We ran it beside the closest public program, [vesuvius-ink3d](https://github.com/yuichi916/vesuvius-ink3d), on one card and one scroll, PHerc0841:

- **Speed:** without the start and the rim of the box (the "steady rate") ours needed .29 and .30 of their time for the same volume in two pairs of runs that had some fast processor cores, and .47 in a third that had slow cores only (median .30); whole runs on this small box took 615, 610 and 997 seconds with ours and 1,748, 1,654 and 1,732 with theirs, and on one sheet of three, ag896, our scores tell ink from no ink less well than theirs (AUC .8540 against .8715; 1 is perfect, .5 is chance).
- **Accuracy:** level at best. Our mean over the three sheets is higher, .8534 against .8343, but that rests on one sheet, ag405. On the other two ours is lower. We do not claim to find more ink.
- **Not shown:** anything about another scroll, or letters that can be read in a row.

What the program offers:

- **The same settings for every scroll.**
- **You can stop it and go on.** The result was the same, byte for byte, on the same card: in small tests of this version, and in two larger tests of an earlier version with another filter. The largest visited 10,360 crops and read 2,375; the others were nearly empty and were skipped.
- **It can split a job over several cards,** all writing into one output folder. We have tested the parts on one card only.

The ink reader is **Reader V3, by Domenico Russo**. That is his work and not ours, and we trained no network. The sheet finder, the choice of the written side, the filter and the runner are ours.

## How to run it

You need Linux, Python 3.12 and an NVIDIA card. We tested one, an RTX 4090 with 24 GB. In the folder `entry/`:

```
python3.12 -m venv venv && . venv/bin/activate
pip install --require-hashes --no-deps -r requirements.lock
curl -L -o reader-v3.pth https://huggingface.co/domenicor046/reader-v3/resolve/aee1d64bced4eb35546348f3d276b9e2a0b99c46/reader-v3.pth
python example.py example-8.640um.zarr                      # a made-up volume, to see that it runs
python -m inkroute example-8.640um.zarr example-ink.zarr --weights reader-v3.pth
python -m inkroute SCAN.zarr INK.zarr --weights reader-v3.pth --z0 Z0 --z1 Z1 --streams 3
```

After a stop, run the same command again. For four cards, start `--part 1/4` alone and wait until it has written `run.json` in the output folder; started all at once, a part can stop. Then start `--part 2/4` to `--part 4/4`, and when all have ended run once without `--part`. More: [instructions](entry/README.md), [method](entry/METHOD.md).

## Evidence

Reading ink from crops without a mesh is not new. The closest public program is [vesuvius-ink3d](https://github.com/yuichi916/vesuvius-ink3d) by ViewsEngineer (GitHub account yuichi916, MIT). It uses the same reader, needs no mesh or centre line, and can also resume and split a job. We ran it as released (commit 770107e) beside ours on one RTX 4090, with the same weights and each program at its defaults. **We compared the two on one scroll only, PHerc0841.**

**Accuracy: level at best.** We do not say that ours finds more ink. The table gives the AUC (1 is perfect, .5 is chance) on 60,213 labelled points, the ones that vesuvius-ink3d uses as its benchmark. Its author took the six tiles and three sheets from [villa pull request 2877](https://github.com/ScrollPrize/villa/pull/2877) by DeepakEz, and the meshes and ink labels from the public PHerc0841 data of the Vesuvius Challenge. The first four rows are means over 3 voxels to each side of the sheet. Theirs leaves out missing voxels there, as its author advises.

| | Ours | vesuvius-ink3d |
|---|---:|---:|
| Sheet w00 | .8690 | .8777 |
| Sheet ag896 | .8540 | .8715 |
| Sheet ag405 | .8373 | .7538 |
| **Mean of the three** | .8534 | .8343 |
| Same, plain mean over 4 voxels to each side | .8543 | .8336 |
| Same, greatest within 4 voxels | .8400 | .8255 |

**The higher mean rests on one sheet, ag405.** There ours is .0835 higher. On w00 it is .0087 lower and on ag896 .0175 lower. By tile, theirs is higher on four of the six.

**Speed.** At the steady rate, our program needed .30 of the time of vesuvius-ink3d for the same volume (second set, median of three pairs; the ratio of the two medians is .29; the single pairs gave .47 on slow processor cores only, and .29 and .30 with some fast cores), while whole runs on the small test box, from start to exit, took 997, 615 and 610 seconds with ours and 1,732, 1,748 and 1,654 with theirs, and on sheet ag896 our AUC is .0175 lower than theirs.

The same, pair by pair, with every ratio rounded up. All of these runs read the same box on sheet w00. **It is also the place where our scores are weakest:** AUC .7827 against .8333 for theirs. The lower AUC on ag896 stands beside every line too. "Cores" are the eight processor cores that a pair could use:

| Pair | Cores | Steady rate, ours over theirs | Whole run, ours | Whole run, theirs |
|---|---|---:|---:|---:|
| Second set, pair 1 (repeat) | slow only | .47 | 997 s | 1,732 s |
| Second set, pair 2 | 3 fast, 5 slow | .29 | 615 s | 1,748 s |
| Second set, pair 3 | 3 fast, 5 slow | .30 | 610 s | 1,654 s |
| First set, pair 1 (repeat) | 3 fast, 5 slow | .32 | 639 s | 1,649 s |
| First set, pair 2, beside a game | slow only | .43 | 1,177 s | 2,252 s |
| First set, pair 3, beside a game | slow only | .47 | 1,135 s | 1,969 s |

**The speed depends on the processor.** In the second set our own whole runs spread from 610 to 997 seconds. The logs point to the processor: the slow pair had only slow cores, the other two had three fast ones among their eight. Slow cores cost our program about 62% more time and theirs about 5%. So expect about .3 with fast cores and just under .5 on slow cores only, with one stream on this card, and on ag896 our AUC is .0175 lower. This is the best explanation in the logs and no experiment. Our queue chose the cores; both programs of a pair had the same ones.

**By whole runs** instead of the steady rate, ours over theirs is .37 (median of pairs) and .36 (ratio of medians) in the second set, and .53 and .58 in the first. On slow cores only, the second set gave .58 (its pair 1), and on ag896 our AUC is .0175 lower. Under our older rule, which also asked for at most one half by whole runs, the second set would have passed and the first would have failed.

**Why there are two sets of runs.** Each set has three pairs, one run of each program in a pair. During the first pair of the first set a computer game was started on the same card, and it ran on beside the other two pairs. That pair was tilted in our favour. So we made the rule for void pairs stricter and fixed that a second set, without the game, decides, whatever the first one says. We had seen no score of these runs by then, but we did know the run times of five of the six runs and an estimate of the steady rates of two pairs. That estimate, not checked, put both pairs on the passing side of our rule. The stricter rule at first voided a pair for any other program with 1,000 MiB or more of the card that came or went during it. Then we saw short visits of that kind during other runs. Before the second set and before any score we loosened the rule: it now allows up to three visits under 60 seconds in a pair. By then all run times of the first set stood in our log, except those of its repeated pair 1, which ran later. **Without that change, pairs 2 and 3 of the second set and the repeat of its pair 1 would be void as well, and the set that decides would have no valid pair.** The first set, with its first pair repeated, gave .43 (median of three pairs) and .47 (ratio of the medians) at the steady rate, with whole runs of 639, 1,177 and 1,135 seconds for ours and 1,649, 2,252 and 1,969 for theirs, and with the same lower AUC on ag896. By itself it would have met the speed part of the rule. Void pairs, short visits of other programs and the steady rate are explained in the [last section](#details-of-the-speed-test).

**No pictures here.** We made side-by-side pictures of the scan, our output and theirs on all three sheets. They show ink of PHerc0841, so we publish them only if the Vesuvius Challenge team agrees. We can send them to the team.

## Limits

- **No letters read.** No region has shown us letters that can be read in a row.
- **One scroll, and its labels are not fresh.** We used them while we built the program. This is no independent test, and it says nothing about speed or accuracy on another scroll.
- **One card and one processor.** Speed was measured on one RTX 4090 in one computer, and it changed with the processor cores we got.
- **The sheet finder failed on one of two check scrolls.** Our rule asked for sheet shapes at least 15 points better than flat layers. PHerc0358 passed with 34 points. PHerc0846A failed with 6, and we do not know why.
- **The written side can be wrong.** On PHerc0846B it agrees with a mesh on only 21% of the area; which of the two is right is not settled.
- **Our filter loses ink on PHerc1447.** At 5% false alarms it found 43.2% of the marked ink; without it we found 45.6%. In a second sample both found 46.3%. The AUC fell in both samples: .785 with the filter against .830 without, and .813 against .832. Most of those crops had missing parts.
- **A supplied surface does better.** On one line of PHerc0306B, at the same false alarms, the same reader found 76.5% to 78.9% of the marked ink on a supplied surface at its best settings. Our route found 58.4%.
- **No whole region has been run.** The largest run is the one above: 10,360 crops visited, 2,375 read.
- **Where theirs fits better:** it can read a scan from a public web address, and its output tells "no answer" from "no ink". Ours needs a local copy, and 0 can mean no ink, not read, or set aside by the filter.

**Thanks** to Domenico Russo, to ViewsEngineer (GitHub account yuichi916), to DeepakEz for the choice of the benchmark tiles, and to the Vesuvius Challenge team for the scans, meshes, labels and the villa code. These keep their own terms.

## Details of the speed test

| | |
|---|---|
| **Steady rate** | The time in the crop loop for each crop read, divided by the volume that one step adds. It leaves out the start and the rim of the box. Ours is multiplied by 1.174, because on a wide scroll it reads some crops twice |
| **The rule** | At most one half, for the median of the three pairs and for the ratio of the medians. The limit was set before any timed run. Also before any timed run we took whole-run times out of the rule, because an audit showed that small boxes cost our program more and that the old rule was hard to meet. That change makes the rule easier for us: by the old one the first set would have failed, with .53 and .58 by whole runs. For accuracy, our mean AUC may be at most .01 below theirs. We knew both accuracies on these points roughly before we set that limit, so this part is a check and no blind test |
| **When a pair is void** | The queue paused a run, or another of our queued jobs held the card. Or another program with 1,000 MiB or more of the card came or went during the pair and stayed 60 seconds or longer. Or there were more than three shorter visits. The part on other programs was added after the game, and at first it voided a pair for any such visit. After we had seen short visits, and before the second set and any score, we loosened it to allow up to three visits under 60 seconds. Without that, pairs 2 and 3 of the second set and the repeat of its pair 1 would be void as well. A void pair is repeated once; if the repeat is void too, there is no verdict |
| **Void pairs** | First set, pair 1: the game started during it. Second set, pair 1: four short visits, one more than the rule allows. Each was repeated once, and the repeat counts. No other pair was void |
| **Order** | The second set ran before the last of the other boxes, by our own choice while the test was going on. For this we stopped one run of our own program on the last box after about two minutes, set its output aside and ran it again from the start. The repeat of pair 1 of the first set came after the second set and its repeat. The rule did not change with the order |
| **A paused service** | A local language-model server caused two of the four visits in pair 1 of the second set. When we paused the service that called it, that pair had three short visits and a fourth would have made it void. A fourth came all the same, from another program |
| **Whole runs, first set** | 639, 1,177 and 1,135 seconds with ours and 1,649, 2,252 and 1,969 with theirs |
| **All six boxes, one run each** | 5,317 seconds with ours and 10,245 with theirs. The first box counts with the void pair 1 of the first set, and a game ran during that pair and some of the other runs, so we draw nothing from these times. All runs here had slow processor cores only. At the steady rate four of the five other boxes gave .44 to .47, and **one, on ag896, gave .54, above our limit of one half;** a game ran beside 67% of our run there and none of theirs. The accuracy table uses the outputs of these runs and not their times |
| **Streams** | One, our default. **Our commands for real scans use three, and that was timed only once:** 671 seconds on the same small box, on slow cores only, where one stream took 997 and 1,009 (the second in the void pair 1 of the first set). That is no faster than our quicker runs with one stream and some fast cores (610, 615 and 639 seconds). It held about 17,000 MiB of the card |
| **Card memory** | 6,415 MiB with ours and 15,377 with theirs: the highest sample of the whole card less the level before the run, over the second set. **This does not show that theirs needs more.** Another program came onto the card during each of their three runs and during none of ours, and their highest samples in pairs 1 and 3, the 15,377 among them, fell within such a visit. In the repeat of pair 1 of the first set, where the watcher saw no visit, it was 6,031 with ours and 12,528 with theirs. In the first set, before any repeat, the highest single samples of ours were 17,474, 17,188 and 16,493. Each was one sample of a card log that takes one every 2 seconds, and they look like short visits of other programs. With three streams ours stayed near 17,000 for almost the whole run, 17,050 at most; that is more than theirs took in the run without a visit |
| **Recount** | A second program of ours, written separately and sharing no code with the first, gave the same verdict, the same void pairs, the same run times and the same steady rates, but by its own strict limit it still counts as failed, because the figures of the row "greatest within 4 voxels", which decides nothing, differ by less than .000001 |

**Other programs on the card.** A watcher looked every 5 seconds for programs that held 1,000 MiB or more, so a shorter visit can be missing. **The watcher started at 08:45.** Before that, during nearly all of the first set, nobody watched for other programs; the start of the game was entered by hand afterwards. The card log shows short jumps in memory during our own runs of the first set, three in pair 1, one in pair 2 and two in pair 3, which look like such visits. There may have been more. Local time, 22 December 2026.

| Time | Length | Program | During |
|---|---:|---|---|
| 06:44:45 to 09:01:34 | 2 h 17 min | a computer game | first set, pairs 1 to 3; other boxes |
| 08:49:05 | 5 s | not recorded | other boxes |
| 09:05:05 | 5 s | not recorded | other boxes |
| 09:26:47 | 5 s | not recorded | other boxes |
| 09:44:33 | 10 s | another project on this machine | other boxes |
| 10:41:56 to 11:13:41 | 32 min | a computer game | other boxes |
| 10:50:58 | 5 s | language-model server | other boxes |
| 10:57:08 | 5 s | language-model server | other boxes |
| 11:09:28 | 10 s | another project on this machine | other boxes |
| 11:24:34 | 5 s | a desktop program | other boxes |
| 11:42:28 | 5 s | language-model server | other boxes |
| 11:46:06 | 10 s | another project on this machine | other boxes |
| 12:09:28 | 5 s | language-model server | second set, pair 1 |
| 12:19:51 | 5 s | language-model server | second set, pair 1 |
| 12:35:02 | 5 s | a desktop program | second set, pair 1 |
| 12:46:45 | 5 s | another project on this machine | second set, pair 1 |
| 12:55:16 | 5 s | a desktop program | second set, pair 2 |
| 13:47:32 | 10 s | another project on this machine | second set, pair 3 |
| 14:48:38 | 15 s | another project on this machine | second set, pair 1 (repeat) |

The last timed run ended at 15:57:33. The watcher saw seven more programs between then and about 16:08, when it stopped. None of them touched a timed run.

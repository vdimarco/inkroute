# inkroute: ink in 3D from a scroll scan, one small crop at a time

The program reads an OME-Zarr volume in crops of 264 x 264 x 264 voxels (2.28 mm at 8.64 um, 2.47 mm at 9.37 um) and writes an ink score volume of the same shape, voxel for voxel with the level it read. Each crop is read from its own voxels alone. Overlapping answers are blended by a weighted mean. The same weights and settings are used on every scroll. How it works: [METHOD.md](METHOD.md).

No network trained by us is in this package; in development we trained some that are not used, also on one judged volume, PHerc1447, below its reserved third. We also ran detectors with fixed weights in the reserved thirds of PHerc0191 and PHerc0125, which the prize rules allow ([what ran there](TRAINING_DATA.md#what-ran-in-the-reserved-thirds)). The one trained part, Reader V3, is public work of others. What it was trained on, which regions we used and where we trained is in [TRAINING_DATA.md](TRAINING_DATA.md). The package was made for the rules of the Vesuvius Challenge's [3D Ink Detection Prize](https://scrollprize.org/prizes#3d-ink-detection-prize), which names 13 volumes, "the 13 prize volumes" below; [CHECKLIST.md](CHECKLIST.md) goes through these rules.

**The short way:** [one box of a real scan](#from-a-web-address-in-one-command), [where to look first](#where-to-look-first), [your segment](#look-at-the-ink-on-a-segment).

## What it can and cannot do so far

- **No readable text was found.** No region has shown letters that can be read in a row.
- **Ink against papyrus** was measured on labelled regions of three scrolls: PHerc1447, PHerc0841 and PHerc0306B. At 5% false alarms the package's method finds 43%, 57% and 58% of the marked ink. These are development regions, not an independent test. On PHerc1447 nearly all crops were read with missing parts left black, and it is not shown that the output follows letters there; the PHerc0306B labels were drawn with the same reader's output in view. The percentages need ink labels to set the cutoff; with a cutoff carried over from another scan it finds far less (`METHOD.md`, step 5).
- **The sheet finder failed on one of two check scrolls,** PHerc0846A. It passed on PHerc0358. The cause of the failure is not known.
- **A supplied surface still reads better.** On the same marks of PHerc0306B, at the same false alarms, the same reader finds 76 to 79% of the ink on a surface that is given to it.
- **Only scans of about 7.5 to 9.47 um a voxel fit.** Coarser ones are refused, because a crop would be over 2.5 mm. Finer ones are read with only a warning, although the method was made for 8 to 9 um. All our figures come from scans of 8.64 to 9.366 um.
- **The middle of a roll is fitted poorly,** by tests on made-up sheets. Where a crop gives no sign of the written side, one side is taken by default without a warning (`METHOD.md`, steps 1 and 3).

These figures are our own. Their labels, point lists and scoring scripts are not in this package, so they cannot be checked from it. Our own AUC figures on the front page can be, with public labels, a card and six runs: see [Check our accuracy table](#check-our-accuracy-table).

## Install

**Run every command below in the folder that holds this README.** Only the container build may be done in a second copy, see there.

1. **What it needs:** Linux on x86_64 with glibc 2.28 or newer; **Python 3.12 exactly**; an NVIDIA card of the Turing generation (2018) or later, with a driver for which `nvidia-smi` shows CUDA 13.0 or higher. We tested a 24 GB card.
2. **With pip,** in a virtual environment (about 3 GB of downloads, 6 GB installed). Python 3.12 and its `venv` module must be there first. On Ubuntu 24.04 that is the package `python3.12-venv`, on Fedora `python3.12` (not tested). Elsewhere, [uv](https://docs.astral.sh/uv/) can supply it: `uv python install 3.12`, then `"$(uv python find --managed-python 3.12)" -m venv venv` in place of `python3.12 -m venv venv` (not run as printed here). Or use the container.

```
python3.12 -m venv venv && . venv/bin/activate
pip install --require-hashes --no-deps -r requirements.lock
```

   `requirements.lock` is the file to install; `requirements.txt` only names the main versions.

   **Or the container:** `podman build -t inkroute .` (or `docker build`). Build before you put weights or scans in this folder, or in a clean copy: the build takes in everything. The container needs the NVIDIA Container Toolkit. The weights are not in the image; mount them read-only.

   - **podman** (4.1 or later; tested with 6.2.1): run `sudo nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml`, and again after every driver update.
   - **docker was not tested.** Run once `sudo nvidia-ctk runtime configure --runtime=docker`, restart docker, and use `--gpus all` where the commands here have `--device nvidia.com/gpu=all`.

3. **The reader's weights** (138 MB), and their check:

```
curl -L -o reader-v3.pth https://huggingface.co/domenicor046/reader-v3/resolve/aee1d64bced4eb35546348f3d276b9e2a0b99c46/reader-v3.pth
echo "ea405417450abd8ace1b8ff79ebce3adb646c5e48ab95da46844d77efe984d8a  reader-v3.pth" | sha256sum -c
```

The program checks the same hash itself and stops if it differs.

## What the input must be

| | |
|---|---|
| **Type** | unsigned 8 bits (`uint8`), one value a voxel. Any other type stops the run at once: "STOP: expected a volume of 8 bits with three axes, found uint16 ..." |
| **Axes** | three, in the order z, y, x; z is the slice number |
| **Store** | a local folder in Zarr format, version 2 or 3, holding an array per level, `VOLUME/0` for full resolution. Tested: Zarr 2, uncompressed blocks of 128, as the organisers store their volumes. Blocks compressed with a codec that zarr 3.4.2 and numcodecs 0.17.1 read are expected to work but are not tested. `--level` reads another level, but only if the description gives that level's scale with a length unit, or if the volume has no description at all and `--voxel-um` gives the size; the organisers' volumes have a description without units, so on them only level 0 can be read |
| **Left-out blocks** | **The organisers' volumes do not store empty blocks:** in 11 of the 13 prize volumes we counted level 1 below the highest third, and only 21 to 36% of the possible blocks exist there. The highest thirds were not counted. The program takes a block that is not there as the store's fill value (`--missing fill`, the default; 0 in the organisers' volumes) and counts it; on their volumes a high count is normal. `--missing error` is only for a complete copy that stores every block: a tower ends at its first block that is not there, the program names the block, goes on with the next tower and ends with code 4. Tested layout: one file a stored block, keys with `/`, fill 0, no other key names; on other layouts the count and the finding of missing blocks can be wrong. When a block that is not already in memory is missing, the program also checks that the level's own description is still there, and stops if it is gone (an unmounted disk) |
| **Voxel size** | from the OME description at the level read (`multiscales`, also under `ome` as in Zarr 3; axes z, y, x; a scale with a length unit), from the folder's name (`...-8.640um-...`, level 0 only), or from `--voxel-um`. All of these that exist must agree within 0.0005 um, or the run stops; `--voxel-um` never overrides a description or a name that says otherwise. A scale without a unit counts only as level 0 with factors 1, 1, 1, as in the organisers' volumes; then the name or `--voxel-um` gives the size. Unequal spacing is refused. A crop over 2.5 mm is refused. `run.json` records where the size came from |
| **What 0 means** | nothing known: outside the scan or masked. A crop with under 5% non-zero voxels is not read. A voxel of real papyrus must not be 0 |

## Try it first, without scroll data

`example.py` writes a made-up volume: 264 x 264 x 264 voxels, `uint8`, axes z, y, x, 8.64 um, Zarr 2, uncompressed blocks of 128, with rolled sheets of grey inside a cylinder and 0 around it. There is no ink in it; it shows that the program runs.

```
python example.py example-8.640um.zarr
python -m inkroute example-8.640um.zarr example-ink.zarr --weights reader-v3.pth
```

The first line prints `example-8.640um.zarr shape (264, 264, 264) uint8 8.64 um non-zero 64.9%`. The second ends with a line that begins `DONE {"part": "1/1", "streams": 1, "went_on": false, ... "crops": 27, "read": 22, "blocks": 27, ...}`. It took 14 to 34 seconds in nine runs on our card, some with slightly earlier versions.

**Is the output right?** On our card the lines under "To open it" print `(264, 264, 264) uint8 143`: 143 is the largest value of slice 132. A run on the host and a run in the container wrote the same bytes there. How far the output differs with another card, driver or library version has not been measured, so a small difference is no proof of a fault.

It writes:

| | |
|---|---|
| `example-ink.zarr/0/...` | the ink, Zarr 2, `uint8`, the same shape as the input, blocks of 88: 27 block files here |
| `example-ink.zarr/.zgroup`, `.zattrs` | the OME description, with the voxel size |
| `example-ink.zarr/run.json` | settings, hashes, versions, and where the voxel size came from |
| `example-ink.zarr/progress/` | one file a tower, holding the last finished layer of blocks; for going on after a stop |
| `example-ink.zarr/finished.jsonl` | the `DONE` line of each finished run, one a part |

The same command run again finds nothing left to do: `DONE {... "went_on": true, ... "crops": 0 ...}`.

**In the container.** The weights from step 3 of "Install" must already be in this folder. The first line printed begins with `/out/example-8.640um.zarr` here, and the output is in `out/example-ink.zarr`:

```
mkdir -p out
podman run --rm --security-opt label=disable --entrypoint python \
    -v "$PWD/example.py:/app/example.py:ro" -v "$PWD/out:/out" inkroute example.py /out/example-8.640um.zarr
podman run --rm --device nvidia.com/gpu=all --security-opt label=disable \
    -v "$PWD/out:/out" -v "$PWD/reader-v3.pth:/weights/reader-v3.pth:ro" inkroute \
    /out/example-8.640um.zarr /out/example-ink.zarr --weights /weights/reader-v3.pth
```

`--security-opt label=disable` is for systems with SELinux enforcing, such as Fedora or RHEL, where podman otherwise refuses to read the mounts; it avoids relabelling a large scan folder. A mounted folder must exist before the command starts.

## Get a scan

The volumes are public, in the Vesuvius Challenge's open data: bucket `vesuvius-challenge-open-data` on Amazon S3, region `us-east-1`, folder `SCROLL/volumes/FOLDER`. No account is needed. These commands, for bash and [rclone](https://rclone.org), copy the blocks for the highest third of PHerc1545 and the three description files the program needs:

```
S=PHerc1545/volumes/20250821151648-9.362um-1.2m-113keV-masked.zarr
FROM=":s3,provider=AWS,region=us-east-1:vesuvius-challenge-open-data/$S"
TO="scans/${S##*/}"
RANGE=(--include={/.zattrs,/.zgroup,/0/.zarray} --include=/0/{107..163}/'**')
rclone size  "$FROM" "${RANGE[@]}"
rclone copy  "$FROM" "$TO" "${RANGE[@]}"
rclone check "$FROM" "$TO" "${RANGE[@]}"
```

- **The range:** `{107..163}` are blocks of 128 slices. Without `--inside`, crops reach up to 263 slices beyond both ends of the range, so the first block is floor((z0 − 263) / 128) and the last is floor((z1 + 262) / 128), but never more than the last block of the volume, floor((depth − 1) / 128). With `--inside` they are floor(z0 / 128) and floor((z1 − 1) / 128). A block that you leave out is read as empty, and the program cannot tell you.
- **Another volume:** take the scroll and the folder from the table under "Run", and its own range.
- **Size:** a third of a volume is large, and we have not measured one. `rclone size` prints it before you copy.
- **`rclone check`** compares the copy with the source by size and, where the store gives them, by hash, and names every file that is missing or differs. Run it before the first run: the program cannot tell a block that was lost in copying from one the organisers left out.
- **What we tested:** rclone 1.75.2 without an account, on two blocks and the three description files of PHerc0813 (4 MB). The copy arrived, the check passed, and with one block taken away the check named it. The size was asked for one layer of blocks. We have not copied a whole range this way.

## From a web address, in one command

`read_box.py` takes the web address of a public scan and a box. It copies the box, reads it, and marks what was read. This box lies on PHerc0841, at the place of our speed test: 512 voxels a side, 64 blocks, **134.2 MB**.

```
python read_box.py s3://vesuvius-challenge-open-data/PHerc0841/volumes/20250821151531-9.366um-1.2m-113keV-masked.zarr scans --box 13952 14464 3840 4352 3456 3968 --weights reader-v3.pth
```

- **This only tells you the size.** Add `--go` to download and read. `scans` then holds the copy, `...-ink.zarr` and `...-read.zarr`. After a stop, run the same command again.
- **The rim is not read:** here 37% of the box is in no crop. `--around` also copies and reads the scan around the box, and so reads all of it.
- **Your own box:** without `--around` at least 351 voxels a side, or no crop may fit inside. At most 2,000 blocks; for more, use rclone as above.
- **Only the copy:** `get_box.py` takes the same address, folder and box, without `--weights`. It needs only Python 3.12, no account and no card, and prints the inkroute command for the box.
- **Empty or lost?** Scans leave out empty blocks. Only the answer "not found" counts as empty; any other fault stops the program with a message. Every block is checked by size and MD5. Good blocks are kept after a stop, and inkroute cannot open the copy until the box is complete.
- **Finish one box before you add another to the same folder:** if the first was cut off and the second is complete, inkroute opens the copy and reads the missing part as empty. Outside the box the copy is empty.
- **Checked:** all 64 blocks equal the copy we used for the speed test, byte for byte. inkroute then read the 27 crops in 26.5 seconds from start to exit, once, with one stream on an RTX 4090. These were single steps. The whole command above, with `--go`, has run once on the real scan: 64 seconds from start to exit with the download, all 27 crops read. Stopping and going on was tested against a made-up server only. The labels here are used ones, and our scores are weakest at this place. The scans have their own terms.

## Run

**The highest third of a prize volume, on a local copy.** It starts at slice floor(2 x Z / 3), where Z is the number of slices; the upper end, Z, is not included. `scans` and `out` stand for your own folders:

```
mkdir -p out
python -m inkroute scans/20250821151648-9.362um-1.2m-113keV-masked.zarr out/20250821151648-ink.zarr \
    --weights reader-v3.pth --z0 13974 --z1 20961 --streams 3
```

**In the container:** the last command under "Try it first", with `-v "$PWD/scans:/scans:ro"` added, the scan as `/scans/...`, and the options above (docker: `--gpus all` in place of `--device nvidia.com/gpu=all`). Give it an output folder of its own: a run begun on the host cannot go on in the container, or the other way round, because the volume's path differs.

The 13 prize volumes; the folder name begins with the volume ID:

| Scroll | Folder | Voxel, um | Slices Z | `--z0` |
|---|---|---:|---:|---:|
| PHerc0125 | 20250821151825-9.362um-1.2m-113keV-masked.zarr | 9.362 | 20840 | 13893 |
| PHerc0191 | 20250821151635-9.362um-1.2m-113keV-masked.zarr | 9.362 | 18977 | 12651 |
| PHerc0211 | 20250821151803-9.362um-1.2m-113keV-masked.zarr | 9.362 | 19416 | 12944 |
| PHerc0257 | 20250821151750-9.362um-1.2m-113keV-masked.zarr | 9.362 | 18872 | 12581 |
| PHerc0268 | 20251110183117-8.640um-1.2m-116keV-masked.zarr | 8.64 | 14833 | 9888 |
| PHerc0358 | 20250821151737-9.362um-1.2m-113keV-masked.zarr | 9.362 | 14744 | 9829 |
| PHerc0800 | 20250521135224-8.640um-1.2m-116keV-masked.zarr | 8.64 | 24298 | 16198 |
| PHerc0813 | 20250821151723-9.362um-1.2m-113keV-masked.zarr | 9.362 | 16993 | 11328 |
| PHerc0826 | 20250821151701-9.362um-1.2m-113keV-masked.zarr | 9.362 | 16920 | 11280 |
| PHerc1203 | 20250820131727-9.362um-1.2m-113keV-masked.zarr | 9.362 | 18977 | 12651 |
| PHerc1218 | 20250521120456-8.640um-1.2m-116keV-masked.zarr | 8.64 | 23247 | 15498 |
| PHerc1447 | 20250521151220-8.640um-1.2m-116keV-masked.zarr | 8.64 | 24297 | 16198 |
| PHerc1545 | 20250821151648-9.362um-1.2m-113keV-masked.zarr | 9.362 | 20961 | 13974 |

- **Check the copy before the first run,** with `rclone check` as above or against another list of names, sizes and hashes from the source. With `--missing fill`, the default, a block missing from the copy reads as empty, like the blocks the organisers leave out. If the copy was incomplete, correct it and begin again in a new output folder.
- **Without `--inside`,** as above, crops at the lower end of the range also read up to 263 slices below `--z0`, as in a run over the whole volume, so the rim gets the same answer as everywhere else. A partial copy must hold all z blocks from floor((z0 − 263) / 128) on. **`--inside` uses no voxel outside the range:** use it when the slices outside may not enter the result. Then only crops wholly inside are used, the rim is read by fewer crops, and its outermost voxels may stay 0. Both ways load whole blocks of 128 slices from the disk, so with `--inside`, too, some slices just outside the range are loaded, but no crop holds them.
- **The same path every time, and the same contents.** Give the volume's path exactly as the first time, on every machine: the program compares the path, and another spelling or mount point counts as another volume. It does not notice if the files under that path change; do not change the volume while a run is under way.
- **A whole volume:** leave out `--z0` and `--z1`. A part: `--y0`, `--y1`, `--x0`, `--x1` as well.

**Several cards,** one process for each card, the same output folder (the parts were tested on one card only). Start part 1 alone and wait until it has written `run.json`; if all parts start at once on a new folder, one of them can stop with "is not empty and holds no run of this program":

```
CUDA_VISIBLE_DEVICES=0 python -m inkroute VOLUME OUT --weights reader-v3.pth --z0 Z0 --z1 Z1 --streams 3 --part 1/4 &
while [ ! -e OUT/run.json ] && kill -0 $! 2>/dev/null; do sleep 2; done
CUDA_VISIBLE_DEVICES=1 python -m inkroute VOLUME OUT --weights reader-v3.pth --z0 Z0 --z1 Z1 --streams 3 --part 2/4 &
CUDA_VISIBLE_DEVICES=2 python -m inkroute VOLUME OUT --weights reader-v3.pth --z0 Z0 --z1 Z1 --streams 3 --part 3/4 &
CUDA_VISIBLE_DEVICES=3 python -m inkroute VOLUME OUT --weights reader-v3.pth --z0 Z0 --z1 Z1 --streams 3 --part 4/4 &
wait
```

**To stop the parts:** typed into a terminal as above, Ctrl-C ends only `wait`, and the parts go on. Use `kill $(jobs -p)`, then `wait`; each part finishes the crop at hand and prints `STOPPED`. Start a part again only when its old process has ended: the program does not notice a second process on the same part.

**Look for `DONE` from every part;** `OUT/finished.jsonl` has a line for each. A part without one stopped early: run its command again. Then run the same command once without `--part`:

```
python -m inkroute VOLUME OUT --weights reader-v3.pth --z0 Z0 --z1 Z1 --streams 3
```

It finishes whatever is left, on one card, and ends with `DONE`. Without that last run, a tower of a part that did not finish reads as 0. In the container, give each process its card with `--device nvidia.com/gpu=0`, `=1` and so on (docker, not tested: `--gpus device=0`).

**Keep everything the same for all parts and every restart:** the same package, libraries, driver and card model. The program refuses to go on if its own code, the settings or the weights differ. It does not check the libraries, the driver or the card: it accepts a change there, and `run.json` then shows only one of the versions used.

| | |
|---|---|
| **Stop and go on** | Ctrl-C lets the crop at hand finish (parts in the background: see "To stop the parts"). Run the same command again to go on. Up to three layers of one tower are read again. In our tests the result was the same, byte for byte, as without a stop, on the same card with enough free memory. The two tests on real scans were made with an earlier version that had another filter in step 5, one of them on a partial copy of its box ([numbers](../SPEED.md)). The present version was stopped and restarted on made-up volumes only, with a stand-in for the network |
| **A restart does not check finished output** | It goes on from the progress marks and does not read again what is already written. If output files were copied, moved or damaged, compare them first with a list of their sizes and hashes, or begin again in a new folder: a damaged copy can otherwise end with `DONE` and wrong blocks |
| **A crop that fails** | The program notes the tower and the crop, goes on with the next tower, and at the end lists the towers that did not finish and ends with code 4. Every finished layer is kept; run the same command again to try those towers again. After "out of memory", run again with `--streams 1`. A block missing under `--missing error`: complete the copy, then run the same command again; nothing was taken as empty. Any other crop that fails every time: report the crop and the message to the contact under "How to cite" |
| **The output cannot be written** | A full or failing disk while the towers run stops the run at once with code 5 and names the file; no crop is at fault. Free space, then run the same command again. A write error at the start (`run.json`) or in the last `DONE` line ends with code 1 and a traceback instead |
| **Progress** | `tower Y-X: crop N, z Z, read R` every 100 crops: the tower's first block in y and x, the crops of this start, the height reached, and how many were read. `OUT/progress/` holds one file a tower begun (25 for the largest volume) with its last finished layer of blocks. A `DONE` line covers this start of this part; its count of blocks taken as empty, too |
| **Several crops at once** | `--streams 3` works on three crops at once and wrote the same bytes in all our tests. Its speed is under "What it needs", measured on a card that also served a desktop. We compared it with one stream only in an earlier version with another filter: 0.92 seconds a crop (median of 6 runs, 0.75 to 1.02) against 1.31 (7 runs, 0.84 to 1.34); it was slower in 2 of 6 pairs of runs |
| **A local folder only** | A network address is refused. Copy the volume first, see "Get a scan"; for a small box `read_box.py` does both |
| **Wrong folder** | an output folder begun with another volume path, range, setting, weights, program or `--missing` choice is not touched |
| **Exit codes** | 0 done; 1 refused or could not start, see the message; 2 a wrong option; 3 stopped by Ctrl-C or TERM; 4 towers left unfinished by a crop; 5 the output cannot be written |

## If it stops

The last line of the output tells which mistake it is:

| Last line | What it means | What to do |
|---|---|---|
| `RuntimeError: No CUDA GPUs are available`, or `Found no NVIDIA driver on your system` | The program sees no NVIDIA card | Check `nvidia-smi`. Without a card, add `--device cpu`. That is very slow, for the made-up volume only: about 20 minutes on 4 cores, and nothing is printed until the end |
| `FileNotFoundError: ... 'reader-v3.pth'` | The weights are not there | Step 3 of "Install", or correct the path after `--weights` |
| `FileNotFoundError: SCAN.zarr/0 does not exist` | Wrong path, or the folder holds no level 0 | It must be the folder that holds the folder `0` |
| `ArrayNotFoundError: No array found in store ...` | The folder is no volume in Zarr format, its copy is not complete, or `SCAN.zarr/0` was given | Give the folder that holds the folder `0`, and check the copy |
| `DONE {... "read": 0 ...}` after a **first** run | **This run read nothing and wrote no scores.** With `--inside`, no crop fits into the box; or this `--part` has no tower to read; or the scan is empty there, or its copy is not complete | With `--inside`, take at least 351 voxels a side. A small volume has only one tower: leave `--part` out, unless the other parts run too. Check the copy |
| `look.py`: `... is compressed ...` or `... is not a plain TIFF` | The segment is stored compressed, as `tifxyz_original` of PHerc0841 is, or as a BigTIFF | Save its three pictures again with `tiffcp -c none IN OUT`, and put `meta.json` beside them. `tiffcp` is part of the libtiff tools (on Ubuntu `libtiff-tools`) |
| `ValueError: invalid literal for int() ...` or `ValueError: ... values to unpack ...`, after `--part` | The part is written wrongly | Write it with a slash: `--part 1/4` |
| `STOP: ... 502 ...` | Perhaps your proxy, not the bucket | Check `https_proxy`. For the tests, which ask your own computer: `no_proxy=localhost,127.0.0.1`, in small letters, because Python takes these first |
| `STOP: INK.zarr was begun with another volume. Choose a new folder.` | It may be the same scan with its path spelled in another way | Give the path as it stands in `INK.zarr/run.json`, under `run`, `volume`. If it is another scan, take a new output folder |

## Output

`ink.zarr/0`: Zarr 2, an 8-bit score, blocks of 88, compressed with Blosc (Zstd), axes z, y, x, the same shape as the scan. 255 is the highest score. **0 does not mean "no ink"**; the list below says what it can mean. Its description gives the scale in micrometres and nothing else; a translation in the scan's description is not copied, so overlay by voxel index. Blocks that hold only 0 are not stored and read as 0. `run.json` holds settings, hashes, versions and the card's numerics (cuDNN, driver, TF32 switches).

**To open it:** these are lines of Python. Save them as `open.py` in this folder and run `python open.py` in the same environment:

```
import zarr
ink = zarr.open_array("example-ink.zarr/0", mode="r")
print(ink.shape, ink.dtype, ink[132].max())      # one slice, as a numpy array
```

## Viewing the output

For display only, not part of the method. The program's output is the volume as written.

- **The bytes are the blended answer times 255, nothing more.** Do not rescale them by (p − .25)/.5, as the card of the Challenge's `ink_9um` model advises for that model: the level differs from scroll to scroll, and on PHerc0358 and PHerc0846A the median at sampled sheet faces (the greatest within ±4 voxels, measured without ink labels) was .23 and .19, so a fixed floor at .25 would black out more than half of it.
- **Contrast:** a stretch of the picture, for example between its own 1st and 99th percentile, makes faint ink easier to see.
- **Across the slab, take the mean.** On PHerc1447 the mean over 3 to 9 planes gives the same: 43.2% of marked ink at 5% false alarms for 3, 5, 7 and 9 planes (16,656, 16,670, 16,649 and 16,643 of 38,568). With the maximum, a thicker slab costs ink for this thinning: 9 planes against 3 cost 2.7 points on PHerc1447 and 4.7 on PHerc0841. Each view had its own cutoff, set with the ink labels of that scan; without labels these percentages cannot be reached. How readable each one is to a person is not known.
- **Overlay by voxel index.** The scan's own header has scale 1 without a unit, while the ink's scale is in micrometres; a viewer that applies both draws the ink about 9 times too large. Set the scan's scale to the voxel size, or the ink's to 1.
- **Scores next to missing or empty input.** Where part of a crop is missing or empty, the sheets are continued smoothly into it, so the output can hold scores there, beside the papyrus. Look only at the written face of the sheets.
- **What 0 means:** not read (under 5% of the crop known, masked, or outside the range); or set aside because a stronger layer lies within 9 voxels (`METHOD.md`, step 5); or too little crop weight at the voxel, near the rim of a range read with `--inside`; or rounded down; or a tower not finished. **Bare papyrus that was read often scores well above 0:** the reader itself gives blank papyrus about .28 to .41, before the filter. The short note inside the output's own description says "no ink or not read"; this list is the exact one. `was_read.py` tells "not read" apart, see below.

## Which voxels were read?

`python was_read.py INK.zarr READ.zarr` writes a second volume beside the ink, voxel for voxel. It needs no card, but it reads the scan again.

| Value | Meaning |
|---|---|
| 0 | Not read: outside the range, not finished, or in no crop that held enough of the scan |
| 1 | Read, but the scan holds 0 here. A score here is carried over from beside it |
| 2 | Read. A score of 0 means no ink **or set aside by the filter;** the mask cannot tell these two apart |

It does not say where the written side was taken by default, and a crop in which no sheet was found counts as read. For a run in one go on one tower it compares its number of crops with the run's own and says if they differ.

## Where to look first

`places.py` lists the places with the most strong scores. **In our one test its first places are not shown to hold more marked ink than chance.**

```
python places.py INK.zarr PLACES.csv --read READ.zarr
```

- **Strong** means among the highest 1% of this run's scores above 0. A place is a cube of 176 voxels; none overlap.
- **Each row:** a voxel to go to (`z`, `y`, `x`, at the level that was read), the cube, its strong scores, and `times_usual`: the strong part of its scores against that of the whole run.
- **It is no proof of ink.** A list always comes out. In a run of the made-up volume, which has no ink, `times_usual` of the first place was 3.58. The lists of two scans cannot be compared.
- **Tested once, on PHerc0841 alone,** with labels we had already used: on this scroll its first places are not shown to hold more marked ink than chance. Of the first 20 places, 14 had enough labels to count. Of their labelled points, .322 were marked as ink, against .263 for places drawn by chance; about one draw in five did as well. The rule was written beforehand, and a second program, written separately, gives the same verdict. In each place the labels lie on one sheet, while a place can hold several, so ink on another sheet would not count.
- **Not tested:** whether it saves tracing time.
- **Without `--read`,** scores beside missing parts of the scan count too.

## Look at the ink on a segment

`look.py` puts the scores on a surface you already have, in the tifxyz format (a folder with `x.tif`, `y.tif`, `z.tif` and `meta.json`), and writes a flat TIFF, one pixel for one voxel. It needs no card. The package does not fetch segments. Try it on the made-up volume, which has no ink in it, after the two commands under "Try it first":

```
python example_segment.py example.tifxyz
python look.py example-ink.zarr example.tifxyz example-look.tif --scan example-8.640um.zarr
```

- **Grey is the score,** the mean over 3 voxels to each side. Black: no surface. **Blue: not read,** for certain. **Brown: the whole block has no score,** most likely not read; the files do not say.
- **Dark is not proof of "no ink".** A 0 has several meanings, see "What 0 means" above. The line that begins `SURFACE:` says how much of the surface had scores and how much was 0.
- **Options:** `--voxels N` to each side, `--largest` instead of the mean, `--crop ROW0 ROW1 COL0 COL1`, `--both` for one picture of each side of the surface, `--scan` for the scan along the same surface. The program cannot tell which side is the written one.
- **The segment must belong to the same scan.** For another level the size comes from `run.json`, or from `--factor`; for a volume cut out of a larger scan give `--origin Z Y X`. A `mask.tif` in the segment is not used.
- **Check:** at the points of the next section its sampling gives the same AUC as our scorer. These are development labels, on one scroll.

## Check our accuracy table

`score_points.py` prints our AUC figures of the front page from your own runs. It needs no card, but it needs `look.py` beside it.

1. **The points.** They come from the public benchmark in [vesuvius-ink3d](https://github.com/yuichi916/vesuvius-ink3d) (MIT, commit 770107e). There, `python benchmark.py points benchmark` makes `points.npz` and `boxes.json` from the public meshes and ink labels of PHerc0841. We do not ship them: the labels keep their own terms.
2. **The ink.** Run inkroute once for each of the six boxes in `boxes.json` (`lo_zyx` and `hi_zyx` give `--z0 --y0 --x0` and `--z1 --y1 --x1`), on a local copy of `20250821151531-9.366um-1.2m-113keV-masked.zarr`. Do not use `--inside`: our runs also read the scan around each box. `get_box.py` with `--around` copies what one box needs (`--box` takes Z0 Z1 Y0 Y1 X0 X1) and prints the right command.
3. **The table.** `python score_points.py benchmark/points.npz INK1.zarr INK2.zarr INK3.zarr INK4.zarr INK5.zarr INK6.zarr`

- **On our stored runs it prints** .8690, .8540 and .8373 for the three sheets and .8534 for their mean, as on the front page.
- **Fewer volumes work too.** You then get a figure for each tile and no mean. Points that were not read are left out, and it says how many. A block that is not stored counts as "no ink": the files cannot tell an empty block from a lost one.

## What it needs

| | |
|---|---|
| Card | Tested on an NVIDIA GeForce RTX 4090 with 24 GB. The program's own peak is 3.4 GB with one stream and 4.6 to 9.6 GB with three, not counting CUDA's own reserve; with less free memory, use `--streams 1` |
| Memory | about 14 GB for each process at the default settings, 56 GB for four parts on one host [estimate]; less with `--cache-gb` |
| Disk | for the largest prize third about 0.1 TB in 240,000 to 420,000 files [estimate], at most 0.8 TB; at most 0.7 MB for a block of 88 voxels |
| Time for a crop | 0.89 to 1.22 seconds with `--streams 3`, in six runs of 24 crops. An earlier version with another filter took 0.70 seconds in one longer run of 880 crops. A crop without papyrus takes about 6 milliseconds. Loading the network is not counted |
| Time for the largest prize region | **54 to 161 hours on one card, 17 to 46 on four** [calculated]. **No whole third has been run.** The region is the highest third of the largest prize volume, 24,298 x 9,867 x 9,867 voxels: 1,390,895 crops, counting crops at the rim of a tower for both towers. How many of them hold papyrus is not known. The low end takes 19% of the grid's crops as read, at 0.70 seconds each, the speed of the earlier version; the high end 33%, at 1.22 seconds, the slowest of the six runs of this one. These are the lowest and highest shares of seven other scrolls ([TRAINING_DATA.md](TRAINING_DATA.md), section 3). On four cards the low end, 17 hours, comes from a scroll with a 23% share, whose work divides more evenly. With the middle share, 23%, it is 65 hours at 0.70 seconds and 113 at 1.22. `--part` does not share the work evenly: by calculation, the slowest of four parts would take 1.07 to 1.40 times the mean |
| Time for all 13 prize regions | **three to five weeks on one card** [calculated]: about 7.7 times as many crops as the largest one, at the middle share, 500 hours at 0.70 seconds a crop and 860 at 1.22. Four cards: one to one and a half weeks, as the parts are uneven |
| A coarser grid, tested and not offered | the "twin" grid: two grids of steps of 176, the second moved by 88 on all three axes. In `settings.json`: `"grids": [{"origin": [0, 0, 0], "step": [176, 176, 176]}, {"origin": [88, 88, 88], "step": [176, 176, 176]}]`. **It failed our accuracy rule, written beforehand:** on PHerc0841, with labels we had already used, its mean AUC is .8431 against .8534 for the full grid, and .8434 was needed. On sheet ag405 it is .8156 against .8373, and .8173 was needed; it is lower on w00 too and higher on ag896. An earlier version of the program had missed a stricter rule with it, and we set this looser one after we knew that |

## Licence

Our own code and documents: the MIT License, in `LICENSE`. What it does not cover, and all third-party parts: `THIRD_PARTY.md`. The scans have their own terms. Their stated default is CC BY-NC 4.0, which does not allow commercial use; check the terms of the scan you use, also for the ink volume you make from it.

## How to cite

Name this package, "inkroute, 2026 (copyright holder: see LICENSE)", with the address of this repository and the commit you used (the program still says 0.1.0). Please also name the parts it stands on: Reader V3 by Domenico Russo, the villa code of the Vesuvius Challenge, and the scan with its volume ID (addresses in `THIRD_PARTY.md`).

Questions and reports: the issue page of this repository.

## Tests

`python -m unittest discover -s tests` needs no card, no weights and no scan. It takes about a quarter of an hour on two cores of our computer and writes up to about 1 GB of temporary files; set `TMPDIR` if `/tmp` is small. The tests use a stand-in for the network, so they do not check how well it reads. They cover the runner and the programs beside it: `look.py`, `was_read.py`, `places.py`, `get_box.py`, `read_box.py` and `score_points.py`.

The container image does not hold those six programs. Run them in the environment made with pip, or mount this folder over the one in the image (not tested): `podman run --rm --security-opt label=disable --entrypoint python -v "$PWD:/app:ro" -v "$PWD/out:/out" inkroute look.py ...` (or `open.py`).

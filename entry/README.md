# inkroute: ink in 3D from a scroll scan, one small crop at a time

The program reads an OME-Zarr volume in crops of 264 x 264 x 264 voxels (2.28 mm at 8.64 um, 2.47 mm at 9.37 um) and writes an ink score volume of the same shape, voxel for voxel with the level it read. Each crop is read from its own voxels alone. Overlapping answers are blended by a weighted mean. The same weights and settings are used on every scroll. How it works: [METHOD.md](METHOD.md).

No network trained by us is in this package; in development we trained some that are not used, also on two judged volumes, PHerc1447 and PHerc0211, below their reserved thirds. We also ran detectors with fixed weights in the reserved thirds of PHerc0191 and PHerc0125, which the prize rules allow ([what ran there](TRAINING_DATA.md#what-ran-in-the-reserved-thirds)). The one trained part, Reader V3, is public work of others. What it was trained on, which regions we used and where we trained is in [TRAINING_DATA.md](TRAINING_DATA.md). The package was made for the rules of the Vesuvius Challenge's [3D Ink Detection Prize](https://scrollprize.org/prizes#3d-ink-detection-prize), which names 13 volumes, "the 13 prize volumes" below; [CHECKLIST.md](CHECKLIST.md) goes through these rules.

**The short way:** [one box of a real scan](#from-a-web-address-in-one-command), [where to look first](#where-to-look-first), [your segment](#look-at-the-ink-on-a-segment).

## What it can and cannot do so far

- **No readable text was found.** No region has shown letters that can be read in a row.
- **Ink against papyrus** was measured on labelled regions of three scrolls: PHerc1447, PHerc0841 and PHerc0306B. At 5% false alarms the package's method finds 43%, 57% and 58% of the marked ink. These are development regions, not an independent test. On PHerc1447 nearly all crops were read with missing parts left black, and it is not shown that the output follows letters there. In the later comparison with vesuvius-ink3d on this scroll no block of the scan was missing ([SPEED.md](../SPEED.md)). The PHerc0306B labels were drawn with the same reader's output in view. The percentages need ink labels to set the cutoff. A cutoff carried over from another scan can fail: in two of four cases it found far less ink, and in a third it called ink on 25.21% of the marked background (`METHOD.md`, step 5).
- **Ink is not shown to stay on one sheet.** With a cutoff fixed on PHerc0841, readings moved 6 voxels off the labelled sheet of PHerc0306B still call 30.6% of the marked ink sites on one side and 68.7% on the other. The reading at the sheet is higher than both on 73.4% of these sites, and on PHerc1447 on only 43.7%. Each reading is a mean over 4 voxels to each side ([more](../SPEED.md#limits)).
- **The sheet finder failed on one of two check scrolls,** PHerc0846A. It passed on PHerc0358. The cause of the failure is not known.
- **A supplied surface still reads better.** On the same marks of PHerc0306B, at the same false alarms, the same reader finds 76 to 79% of the ink on a surface that is given to it.
- **Only scans of about 7.5 to 9.47 um a voxel fit.** Coarser ones are refused, because a crop would be over 2.5 mm. Finer ones are read with only a warning, although the method was made for 8 to 9 um. All our figures come from scans of 8.64 to 9.366 um.
- **The middle of a roll is fitted poorly,** by tests on made-up sheets. Where a crop gives no sign of the written side, one side is taken by default without a warning, and always where a crop holds only sheets lying across the z axis, or nearly (`METHOD.md`, steps 1 and 3).

These figures are our own. Their labels, point lists and scoring scripts are not in this package, so they cannot be checked from it. Our own AUC figures for PHerc0841 on the front page can be, with public labels, a card and six runs: see [Check our accuracy table](#check-our-accuracy-table). Those for PHerc1447 cannot.

## Install

**Run every command below in the folder that holds this README.** Only the container build may be done in a second copy, see there.

1. **What it needs:** Linux on x86_64 with glibc 2.28 or newer; **Python 3.12 exactly**; an NVIDIA card of the Turing generation (2018) or later, with a driver for which `nvidia-smi` shows CUDA 13.0 or higher. We tested a 24 GB card.
2. **With pip,** in a virtual environment (about 3 GB of downloads, 6 GB installed). Python 3.12 and its `venv` module must be there first. On Ubuntu 24.04 that is the package `python3.12-venv`, on Fedora `python3.12` (not tested). Elsewhere, [uv](https://docs.astral.sh/uv/) can supply it: `uv python install 3.12`, then `"$(uv python find --managed-python 3.12)" -m venv venv` in place of `python3.12 -m venv venv` (not run as printed here). Or use the container.

```
python3.12 -m venv venv && . venv/bin/activate
pip install --require-hashes --no-deps -r requirements.lock
```

   `requirements.lock` is the file to install; `requirements.txt` only names the main versions. If a download hangs, stop it and run the same command again: in one test the largest one hung for 11 minutes, and the second try worked.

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
| **Store** | a local folder in Zarr format, version 2 or 3, holding an array per level, `VOLUME/0` for full resolution. Tested: Zarr 2, uncompressed blocks of 128, as the organisers store their volumes. Tested on made-up volumes only, with a stand-in for the whole method: Zarr 2 with compressed blocks (Blosc, zlib, Zstd), and Zarr 3 with the names of the blocks written with `/` or with dots, with gzip, and with shards. Other codecs that zarr 3.4.2 and numcodecs 0.17.1 read are expected to work but are not tested. `--level` reads another level, but only if the description gives that level's scale with a length unit, or if the volume has no description at all and `--voxel-um` gives the size; many of the organisers' volumes have a description without units, so on them only level 0 can be read |
| **Left-out blocks** | **The organisers' volumes do not store empty blocks:** in 11 of the 13 prize volumes we counted level 1 below the highest third, and only 21 to 36% of the possible blocks exist there. The highest thirds were not counted. With `--missing fill`, the default, the program takes a block that is not there as empty and counts it, if the volume's fill value is 0, as in the six prize volumes whose description we have checked; on their volumes a high count is normal. Only 0 counts as empty: empty places inside a stored block that hold another value are read as papyrus, without a message. If the fill value is another number, the run stops with code 1 at the first such block, because that number would be read as papyrus. The message names the first such block. Its own advice is not enough: follow "If it stops". `--missing error` is only for a complete copy that stores every block: a tower ends at its first block that is not there, the program names the block, goes on with the next tower and ends with code 4. The names of the blocks and their places in shards come from the volume's own description. If the file of a block is not there but lies under another usual name, the run stops with code 1 and names both. The program cannot look into shards of an unusual form (no checksum in their table, shards inside shards, shards packed once more). It refuses them with code 1 if the fill value is not 0, or with `--missing error`; otherwise a NOTE says that blocks left out inside them are read as empty and cannot be counted. All this was tested on made-up volumes only. A shard file that is cut short or damaged was not tried. When a block that is not already in memory is missing, the program also checks that the level's own description is still there, and stops if it is gone (an unmounted disk) |
| **Voxel size** | from the OME description at the level read (`multiscales`, also under `ome` as in Zarr 3; axes z, y, x; a scale with a length unit), from the folder's name (`...-8.640um-...`, level 0 only), or from `--voxel-um`. All of these that exist must agree within 0.0005 um, or the run stops; `--voxel-um` never overrides a description or a name that says otherwise. For this check, give the volume by its own folder: through a link, as `.`, or with a path inside `--level`, the program may not see the name or the description, and a wrong size then passes without a word. A scale without a unit counts only as level 0 with factors 1, 1, 1, as in many of the organisers' volumes; then the name or `--voxel-um` gives the size. Unequal spacing is refused. A crop over 2.5 mm is refused. `run.json` records where the size came from |
| **What 0 means** | nothing known: outside the scan or masked. A crop with under 5% non-zero voxels is not read. A voxel of real papyrus must not be 0 |

## Try it first, without scroll data

`example.py` writes a made-up volume: 264 x 264 x 264 voxels, `uint8`, axes z, y, x, 8.64 um, Zarr 2, uncompressed blocks of 128, with rolled sheets of grey inside a cylinder and 0 around it. There is no ink in it; it shows that the program runs.

```
python example.py example-8.640um.zarr
python -m inkroute example-8.640um.zarr example-ink.zarr --weights reader-v3.pth
```

The first line prints `example-8.640um.zarr shape (264, 264, 264) uint8 8.64 um non-zero 64.9%`. The second ends with a line that begins `DONE {"part": "1/1", "streams": 1, "went_on": false, ... "crops": 27, "read": 22, "blocks": 27, ...}`. It took 14 to 48 seconds in 13 runs on our card, some with slightly earlier versions. The last four took 30 to 48 seconds, with much other work on the computer. **Without a card,** add `--device cpu` to the second line: about 20 minutes on 4 cores, and nothing is printed until the end.

**Is the output right?** On our card the lines under "To open it" print `(264, 264, 264) uint8 143`: 143 is the largest value of slice 132. A run on the host and a run in the container wrote the same bytes there. On another card, driver or library version a small difference is no proof of a fault: see "Near ties" in METHOD.md.

It writes:

| | |
|---|---|
| `example-ink.zarr/0/...` | the ink, Zarr 2, `uint8`, the same shape as the input, blocks of 88: 27 block files here |
| `example-ink.zarr/.zgroup`, `.zattrs` | the OME description, with the voxel size |
| `example-ink.zarr/run.json` | settings, hashes, versions, and where the voxel size came from |
| `example-ink.zarr/progress/` | one file a tower, holding the last finished layer of blocks; for going on after a stop |
| `example-ink.zarr/finished.jsonl` | the `DONE` line of each finished run, one a part. A line cut off by a full disk stays, alone on its line; `was_read.py` leaves it out and says so |
| `example-ink.zarr/crops_read` | written at the first crop that was read. Do not delete it: a finished output would then look as if nothing had been read |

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
python read_box.py s3://vesuvius-challenge-open-data/PHerc0841/volumes/20250821151531-9.366um-1.2m-113keV-masked.zarr scans --box 13952 14464 3840 4352 3456 3968 --weights reader-v3.pth --go
```

- **Without `--go`** it only tells you the size. With it, `scans` holds the copy, `...-ink.zarr` and `...-read.zarr`. After a stop, run it again, if the rule under "If it stops" allows it. If `...-ink.zarr` was there already and the line `TO DOWNLOAD` names more than 0 blocks, the copy was broken or the scan has changed, and it reads on all the same: begin again in a new folder. If you stopped it while it wrote the mask, delete the folder `...-read.zarr` first: the line `STOPPED` does not say so, only the next start does.
- **Without a card** `--go` stops before the download and says so. With `--device cpu` it copies and reads the box, very slowly: the 22 crops of the made-up volume took about 20 minutes on 4 cores, and this box has 27. That was not tried on a real box.
- **The rim is not read:** here 37% of the box is in no crop. `--around` also copies and reads the scan around the box, and so reads all of it.
- **Your own box:** without `--around` at least 351 voxels a side, or no crop may fit inside. At most 2,000 blocks; for more, use rclone as above. Take a new folder for every box, and for `--around` after a run without it.
- **Only the copy:** `get_box.py` takes the same address, folder and box, without `--weights`. It needs only Python 3.12, no account and no card, and prints the inkroute command for the box.
- **Empty or lost?** Scans leave out empty blocks. Only the answer "not found" counts as empty; any other fault stops the program with a message. Every block is checked by size and MD5. Good blocks are kept after a stop.
- **One folder for each box, and one download at a time.** If two boxes share a folder, finishing or repeating one opens the copy while the other may still lack blocks. inkroute then reads the missing part as empty and ends with `DONE`. Outside the box the copy is empty.
- **Checked:** all 64 blocks equal the copy we used for the speed test, byte for byte. inkroute then read the 27 crops in 26.5 seconds from start to exit, once, with one stream on an RTX 4090. The whole command above has run once on the real scan: 64 seconds from start to exit with the download, all 27 crops read. Stopping and going on was tested against a made-up server only. The labels here are used ones, and on PHerc0841 our scores are weakest at this place. The scans have their own terms.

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

- **Check the copy before the first run,** with `rclone check` as above or against another list of names, sizes and hashes from the source. With `--missing fill`, the default, and a fill value of 0, a block missing from the copy reads as empty, like the blocks the organisers leave out. If the copy was incomplete, correct it and begin again in a new output folder.
- **Without `--inside`,** as above, crops at the lower end of the range also read up to 263 slices below `--z0`, as in a run over the whole volume, so the rim gets the same answer as everywhere else. A partial copy must hold all z blocks from floor((z0 − 263) / 128) on. With `--y0`, `--y1`, `--x0` or `--x1` the same margin of 263 voxels holds for y and x. **`--inside` uses no voxel outside the range:** use it when the slices outside may not enter the result. Then only crops wholly inside are used, the rim is read by fewer crops, and its outermost voxels may stay 0. A range that no crop fits into is refused with code 1 before anything is written; take at least 351 voxels a side. With a copy of a box only, copy the blocks of the larger range first. Both ways load whole blocks of 128 slices from the disk, so with `--inside`, too, some slices just outside the range are loaded, but no crop holds them.
- **The same path every time, and the same contents.** Give the volume's path exactly as the first time, on every machine: the program compares the text of the path only. Another spelling or mount point counts as another volume. But the same short path typed in another folder, `.` or a link that now leads to another scan does not: if that scan has the same shape and voxel size, the program goes on and mixes the two in one output. So start again from the same folder. Do not change or replace the volume from the first start to the last `DONE`, and if you write a mask, until `was_read.py` has ended. Do not move, rename or unmount the output folder while a run goes on: the program would make a new one, without the finished layers. It can then end with `DONE` although layers are missing or, over a whole scan, with code 6, and say that nothing was read.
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

**Look for `DONE` from every part;** `OUT/finished.jsonl` has a line for each. A part without one stopped early: run its command again, if the rule under "If it stops" allows it; if not, begin all parts again in a new output folder. When every part has ended, run the same command once without `--part`:

```
python -m inkroute VOLUME OUT --weights reader-v3.pth --z0 Z0 --z1 Z1 --streams 3
```

It finishes whatever is left, on one card, and ends with `DONE`. If the range is the whole scan, the scan is not empty, and no part read anything of it, this last run ends with code 6 and without `DONE`. The runs of the single parts end with 0 and a NOTE. If no part read anything of a smaller range, the last run, too, ends with 0 and the NOTE. Without that last run, a tower of a part that did not finish reads as 0. In the container, give each process its card with `--device nvidia.com/gpu=0`, `=1` and so on (docker, not tested: `--gpus device=0`).

**Keep everything the same for all parts and every restart:** the same package, libraries, driver and card model. The program refuses to go on if its own code, the settings or the weights differ. It does not check the libraries, the driver or the card: it accepts a change there, also from a card to `--device cpu`. Do not mix them in one output folder; `run.json` then shows only one of the versions used.

| | |
|---|---|
| **Stop and go on** | Ctrl-C lets the crop at hand finish (parts in the background: see "To stop the parts"). Run the same command again to go on. Up to three layers of one tower are read again. In our tests the result was the same, byte for byte, as without a stop, on the same card with enough free memory. The present version was tested on one box of a real scan, PHerc0841: 420 crops, all read, on one card, with three streams and one tower. It was stopped twice by TERM inside a layer and started again, and all 160 blocks of scores had the same bytes as without a stop. A run with one stream wrote the same 160 blocks too (one box, one card). Two larger tests on real scans were made with an earlier version that had another filter in step 5, one of them on a partial copy of its box ([numbers](../SPEED.md)). All other tests of a stop with the present version ran on made-up volumes, with a stand-in for the whole method. A power cut was not tested on a real scan |
| **A restart does not check finished output** | It goes on from the progress marks and does not read again what is already written. If output files were copied, moved or damaged, begin again in a new folder: a damaged copy can otherwise end with `DONE` and wrong blocks. A number in `progress/` that no run of this range can have written is ignored, and the tower is read again. A wrong number inside the range is believed: the layers up to it are skipped, also if they were never written |
| **A crop that fails** | The program notes the tower and the crop and goes on with the next tower. If the card runs out of memory, the next towers can fail with it. At the end the program lists the towers that did not finish and ends with code 4. Every finished layer is kept; to try those towers again, run the same command again, if the rule under "If it stops" allows it. After "out of memory", run again with `--streams 1`. A block missing under `--missing error`: complete the copy and begin again in a new output folder. Any other crop that fails every time: report the crop and the message to the contact under "How to cite" |
| **The output cannot be written** | A full or failing disk while the towers run stops the run with code 5 and names the file, unless a crop fails first: then the run ends with code 4 and the write error is not shown. After a stop, too, the run can end with code 3 and not show a write error, if the layer being written was not complete yet. So with code 4, and with code 3 if the disk may be full, check the free space and the rights of the output folder too, also those of `progress/`. Free space or mend the rights, then run the same command again. If the disk itself is failing, begin again in a new output folder on another disk. Any write error at the start (`run.json`, the description files) ends with code 5 too, also a folder without the right to write. At the last `DONE` line a full disk, a reached quota or a read-only disk ends with code 5; another error there still ends with code 1 and a traceback. A log (`stdout`) that cannot be written does not stop the run: `stderr` says so once. Tested on made-up volumes only |
| **Progress** | `tower Y-X: crop N, z Z, read R` every 100 crops: the tower's first block in y and x, the crops of this start, the height reached, and how many were read. `OUT/progress/` holds one file a tower begun (25 for the largest volume) with its last finished layer of blocks. A `DONE` line covers this start of this part; its count of blocks taken as empty, too |
| **Several crops at once** | `--streams 3` works on three crops at once and wrote the same bytes in all our tests. Its speed is under "What it needs", on a card that also served a desktop. On one small box and slow cores: 671 seconds, one stream 997 and 1,009 ([SPEED.md](../SPEED.md)). An earlier version with another filter took 0.92 seconds a crop (median of 6 runs, 0.75 to 1.02) against 1.31 (7 runs, 0.84 to 1.34); three streams were slower in 2 of 6 pairs |
| **A local folder only** | A network address is refused. Copy the volume first, see "Get a scan"; for a small box `read_box.py` does both |
| **Wrong folder** | an output folder begun with another volume path, range, setting, weights, program or `--missing` choice is not touched |
| **Exit codes** | 0 done; 1 refused, could not start, or stopped at a block of the scan that cannot be trusted, see the message; 2 a wrong option; 3 stopped by Ctrl-C or TERM; 4 towers left unfinished by a crop, or by a write error that is not shown (see "The output cannot be written"); 5 the output cannot be written; 6 nothing was read of a whole scan that is not empty, in no start and no part. **Not every damaged file gives code 1.** An uncompressed block file that is empty or too short ends the run with 4, and the message names a crop, not the file. A Blosc-compressed one that is cut short can pass with code 0 and wrong scores. So check the copy first |
| **If a script reads the codes** | **Changed since the last public version. 6 is new:** there is no `DONE` line, and the output holds only 0, which here means "not read"; before, such a run ended with 0. **1 now also ends four kinds of run that could end with 0 before:** a missing block with a fill value other than 0; a block under another file name; shards that the program cannot look into, with a fill value other than 0 or with `--missing error` (with `--missing error` some of these ended with 4 before); and `--inside` with no room for a crop. **5 in place of 1:** write errors at the start, and a full disk, a reached quota or a read-only disk at the last `DONE` line (see "The output cannot be written"). An empty range, an empty `--part` or a scan that holds only 0 still ends with 0; a NOTE on `stderr` says that no crop was read, unless another start or part has read one. So 0 does not say that something was read: `OUT/crops_read` is there if a crop was read, in any start or part. `"read"` in the `DONE` line counts this start of this part only |

## If it stops

**May you run the same command again?** Yes, if you stopped the run, its process was killed, a time limit ended it, or the card or the disk was full, and nothing but this run has touched the scan or the output folder since the first start. First make sure that no process of the run is left. After a full card add `--streams 1`, on the same card. **In every other case mend the fault and begin again in a new, empty output folder, with all parts:** if blocks were missing, misnamed or damaged, if the scan was moved, completed, repaired or changed, if the power failed, or if the output folder was moved, copied or out of reach, even if the run ended with `DONE`. Finished layers are not read again and keep what the faulty state gave them; do not copy them into the new folder. This holds also where a message or another line of this page says "run the same command again".

The last line of the output tells which mistake it is:

| Last line | What it means | What to do |
|---|---|---|
| `RuntimeError: No CUDA GPUs are available`, or `Found no NVIDIA driver on your system` | The program sees no NVIDIA card | Check `nvidia-smi`. Without a card, add `--device cpu`, in a new output folder and not in that of a card run. That is very slow: about 20 minutes on 4 cores for the made-up volume, and nothing is printed until the end |
| `FileNotFoundError: ... 'reader-v3.pth'` | The weights are not there | Step 3 of "Install", or correct the path after `--weights` |
| `FileNotFoundError: SCAN.zarr/0 does not exist` | Wrong path, or the folder holds no level 0 | It must be the folder that holds the folder `0` |
| `ArrayNotFoundError: No array found in store ...` | The folder is no volume in Zarr format, its copy is not complete, or `SCAN.zarr/0` was given | Give the folder that holds the folder `0`, and check the copy |
| `DONE {... "read": 0 ...}` after a **first** run | **This run read nothing and wrote no scores.** If no other start or part has read a crop either, a NOTE says so. This `--part` has no tower to read; or the scan holds next to nothing in this range, or no sheet was found there, or the copy is not complete | A small volume has only one tower: leave `--part` out, unless the other parts run too. Check the range and the copy. If the copy was not complete, complete it and begin again in a new output folder: the same command skips what is marked as finished |
| `STOP: nothing of this scan was read, although it is not empty. ...` | Code 6. In every crop fewer than 5% of the voxels are above 0, or no sheet was found. The output holds only 0, and here 0 means "not read". Only a run over the whole scan without `--part` ends so | Check the copy first. If it was not complete, complete it and begin again in a new output folder: the same command skips what is marked as finished, and ends with code 6 again. If the copy is right, this scan is too small or too empty for this program, or no sheet was found in it. If no sheet was found, `was_read.py` still marks these crops as read |
| `STOP: --inside: no crop of 264 voxels a side lies wholly inside the range ...` | Code 1. Nothing was written | Take at least 351 voxels a side, or leave out `--inside`. If your copy holds only a box, first copy the blocks of the larger range; without `--inside` also those up to 263 voxels around it. What was not copied is read as empty, and the run still ends with `DONE`. The message does not say this. |
| `STOP: block ... should be in the file ..., by the volume's own description. ...` | Code 1. The file lies there under another name, and the block would be taken as empty | Rename the files, or correct the description of the copy. **The message hides other faults:** compare the whole copy with the source and look at `fill_value`, as in the next row. Then begin again in a new output folder. |
| `STOP: block ... is not stored ...` | Code 1. The fill value of the volume is not 0, so a missing block would be read as papyrus | Make the copy whole, then begin again. (1) Compare every file of the copy with the source by name, size and hash, for example with `rclone check`, and fetch what is missing or differs. The message names only the first block, and in a scan with shards a block can be missing inside a file that is there. Do this before step 2: after it a lost block counts as empty without a word. (2) What the source lacks too is empty. Set `fill_value` to 0 in the description of the copy, and set empty places inside the stored blocks to 0 if they hold anything else: they are read as papyrus. Go by the place, outside the scroll, and not by the value: papyrus can have the same value. No program of this package does that for you. (3) **Begin again in a new output folder:** finished layers keep what they read before. The message itself does not say all this. |
| `look.py`: `... is compressed ...` or `... is not a plain TIFF` | The segment is stored compressed, as `tifxyz_original` of PHerc0841 is, or as a BigTIFF | Save its three pictures again with `tiffcp -c none IN OUT`, and put `meta.json` beside them. `tiffcp` is part of the libtiff tools (on Ubuntu `libtiff-tools`) |
| `STOP: a strip or tile of ... is missing or shorter than its header says, so the file was not read` | `look.py`: the picture file of the segment is damaged or its copy is not complete | Copy the segment again |
| `ValueError: invalid literal for int() ...` or `ValueError: ... values to unpack ...`, after `--part` | The part is written wrongly | Write it with a slash: `--part 1/4` |
| `STOP: ... 502 ...` | Perhaps your proxy, not the bucket | Check `https_proxy`. For the tests, which ask your own computer: `no_proxy=localhost,127.0.0.1`, in small letters, because Python takes these first |
| `STOP: INK.zarr was begun with another volume. Choose a new folder.` | It may be the same scan with its path spelled in another way | Give the path as it stands in `INK.zarr/run.json`, under `run`, `volume`, and if it is a short path, from the folder in which the run began. If it is another scan, take a new output folder |
| `STOP: INK.zarr was begun with another pitch_from. Choose a new folder.` | `--voxel-um` was given at one start and not at the other | Type the command exactly as the first time; the finished part is kept |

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
- **Overlay by voxel index.** Many of the organisers' scans have scale 1 without a unit, while the ink's scale is in micrometres; a viewer that applies both draws the ink about 9 times too large. Set the scan's scale to the voxel size, or the ink's to 1.
- **Scores next to missing or empty input.** Where part of a crop is missing or empty, the sheets are continued smoothly into it, so the output can hold scores there, beside the papyrus. Look only at the written face of the sheets.
- **What 0 means:** not read (under 5% of the crop known, no sheet found, masked, or outside the range); or no answer at this place in a crop that was read; or set aside because a stronger layer lies within 9 voxels (`METHOD.md`, step 5); or too little crop weight at the voxel, near the rim of a range read with `--inside`, at the lower edges of the volume, or where crops that were not read adjoin on more than one side; or rounded down; or a tower not finished. **Bare papyrus that was read often scores well above 0:** the reader itself gives blank papyrus about .28 to .41, before the filter. The short note inside the output's own description says "no ink or not read"; this list is fuller. `was_read.py` tells "not read" apart, see below.
- A volume without any papyrus gets scores too, because the sheet finder then lays sheets where there are none. One made-up crop of a constant 128 got scores up to 97 of 255, and one of even noise up to about 190. Such a run ends with `DONE` like any other.

## Which voxels were read?

`python was_read.py INK.zarr READ.zarr` writes a second volume beside the ink, voxel for voxel. It needs no card, but it reads the scan again. On a whole region it can load the same blocks of the scan more than once, and it prints nothing until it ends. It cannot go on after a stop: remove `READ.zarr` or give another name.

| Value | Meaning |
|---|---|
| 0 | Not read: outside the range, not finished, in no crop that held enough of the scan, or with too little crop weight, near the rim of a range read with `--inside`, at the lower edges of the volume, or where crops that were not read adjoin on more than one side |
| 1 | Read, but the scan holds 0 here. A score here is carried over from beside it |
| 2 | Read. A score of 0 means no ink, **set aside by the filter, or no answer at this place,** for example because the fit found no valid layer there, or because it is a corner of a tilted crop that is not laid flat. The mask cannot tell these apart, and the text that `was_read.py` prints names only the first two |

It does not say where the written side was taken by default, and a crop in which no sheet was found counts as read. For a run in one go on one tower it compares its number of crops with the run's own and says if they differ. It still does so if the same command was run once more after the end and read nothing. For every other run it prints `NOT CHECKED`; the mask is written all the same. It reads the scan again. If the scan was exchanged or changed after the run, the mask can be wrong and still end with 0; only some such changes are noticed, and `CHECKED` compares nothing but the number of crops. Leave the scan as it is until the mask is written.

## Where to look first

**Finish the run first:** before the first layer of blocks is finished there is no folder `progress`, and only a NOTE says so. `places.py` then ranks the blocks written so far, and `look.py` does not show the rest as "not read", but as blocks without any score. Later, too, `places.py` leaves out what is not finished, and its NOTE can name too few blocks or be missing: with `--part`, wait for all parts.

`places.py` lists the places with the most strong scores. **In our one test its first places are not shown to hold more marked ink than chance.**

```
python places.py INK.zarr PLACES.csv --read READ.zarr
```

- **Strong** means among the highest 1% of this run's scores above 0. A place is a cube of 176 voxels; none overlap.
- **Each row:** a voxel to go to (`z`, `y`, `x`, at the level that was read), the cube, its strong scores, and `times_usual`: the strong part of its scores against that of the whole run.
- **It is no proof of ink.** A list comes out whenever any score that counts is above 0, also from a scan without ink. In a run of the made-up volume, which has no ink, `times_usual` of the first place was 2.96 with `--read` and 3.58 without it. The lists of two scans cannot be compared.
- **Tested once, on PHerc0841 alone,** with labels we had already used: on this scroll its first places are not shown to hold more marked ink than chance. Of the first 20 places, 14 had enough labels to count. Of their labelled points, .322 were marked as ink, against .263 for places drawn by chance; about one draw in five did as well. The rule was written beforehand, and a second program, written separately, gives the same verdict. In each place the labels lie on one sheet, while a place can hold several, so ink on another sheet would not count.
- **Not tested:** whether it saves tracing time.
- **Without `--read`,** scores beside missing parts of the scan count too. Give `--read` the mask of this very run. The program compares only the shape, and whether scores lie where the mask says "not read"; the mask of another run can pass and give a wrong list.

## Look at the ink on a segment

`look.py` puts the scores on a surface you already have, in the tifxyz format (a folder with `x.tif`, `y.tif`, `z.tif` and `meta.json`), and writes a flat TIFF, one pixel for one voxel. It needs no card. The package does not fetch segments. Try it on the made-up volume, which has no ink in it, after the two commands under "Try it first":

```
python example_segment.py example.tifxyz
python look.py example-ink.zarr example.tifxyz example-look.tif --scan example-8.640um.zarr
```

- **Grey is the score,** the mean over 3 voxels to each side. Black: no surface. **Blue: not read,** for certain; a point less than one voxel from a voxel that was not read is blue too. **Brown: the whole block has no score,** most likely not read; the files do not say.
- **Dark is not proof of "no ink".** A 0 has several meanings, see "What 0 means" above. The line that begins `SURFACE:` says how much of the surface had scores and how much was 0.
- **Options:** `--voxels N` to each side, `--largest` instead of the mean, `--crop ROW0 ROW1 COL0 COL1`, `--both` for one picture of each side of the surface, `--scan` for the scan along the same surface. The program cannot tell which side is the written one. On a large segment `look.py` can take minutes; `--crop` makes it quick.
- **The first name must be an output of `inkroute`.** Of a scan, `look.py` shows the grey values as if they were scores and ends without an error; the only hint is a NOTE that `run.json` is missing.
- **The segment must belong to the same scan.** For another level `look.py` takes the factor 2 to the level from the name in `run.json`. If the scan's levels are spaced otherwise, or `run.json` is missing, give `--factor`; for a volume cut out of a larger scan give `--origin Z Y X`; a copy made by `get_box.py` keeps the numbers of the scan: give none. A `mask.tif` in the segment is not used. Where the segment jumps from one sheet to another without a marked gap, the picture joins the two sides by straight lines; what it shows between them lies on no sheet.
- **Check:** at the points of the next section its sampling gives the same AUC as our scorer. These are development labels, on one scroll.

## Check our accuracy table

`score_points.py` prints our AUC figures for PHerc0841 from your own runs. It needs no card, only `look.py` beside it. No script here makes the column of vesuvius-ink3d in the [table](../SPEED.md#accuracy-on-pherc0841).

1. **The points.** They come from the public benchmark in [vesuvius-ink3d](https://github.com/yuichi916/vesuvius-ink3d) (MIT, commit 770107e). In a copy of it, `python benchmark.py points benchmark` makes `points.npz` and `boxes.json` from the public meshes and ink labels of PHerc0841. We do not ship them: the labels keep their own terms.
2. **The ink.** Run inkroute once for each of the six boxes in `boxes.json` (`lo_zyx` and `hi_zyx` give `--z0 --y0 --x0` and `--z1 --y1 --x1`), on a local copy of `20250821151531-9.366um-1.2m-113keV-masked.zarr`. Do not use `--inside`: our runs also read the scan around each box. `get_box.py` with `--around` copies what one box needs (`--box` takes Z0 Z1 Y0 Y1 X0 X1) and prints the right command.
3. **The table.** `python score_points.py PATH/TO/vesuvius-ink3d/benchmark/points.npz INK1.zarr INK2.zarr INK3.zarr INK4.zarr INK5.zarr INK6.zarr`

- **On our stored runs it prints** .8690, .8540 and .8373 for the three sheets and .8534 for their mean, as in [SPEED.md](../SPEED.md#accuracy-on-pherc0841).
- **Fewer volumes work too.** You then get a figure for each tile and no mean. Our figures for the six boxes are in [auc.tsv](../speed-test/auc.tsv): .7827, .9000 and .9061 on w00, .8014 and .9015 on ag896, .8373 on ag405. With fewer than six boxes the program ends with code 1, and a line marked NOT WHOLE cannot be compared with the figure of a whole sheet. Points that were not read are left out, and it says how many. **Finish the run first:** if it was stopped before its first layer of blocks was finished, there is no folder `progress`. Then every point in its range counts as read, those without a score with 0, and only a NOTE says so. The figure can look right and be wrong. A block that is not stored counts as "no ink": the files cannot tell an empty block from a lost one.

## What it needs

| | |
|---|---|
| Card | Tested on an NVIDIA GeForce RTX 4090 with 24 GB. The program's own peak is 3.4 GB with one stream and 4.6 to 9.6 GB with three, not counting CUDA's own reserve. With three it added about 17,000 MiB to what the card already held (about 21,900 in all): under 24 GB, use `--streams 1` |
| Memory | about 14 GB for each process at the default settings, 56 GB for four parts on one host [estimate]; less with `--cache-gb` |
| Disk | for the largest prize third about 0.1 TB in 240,000 to 420,000 files [estimate], at most 0.8 TB; at most 0.7 MB for a block of 88 voxels |
| Time for a crop | With `--streams 3`: 0.89 to 1.22 seconds in six runs of only 24 crops each; 0.83 to 0.93 in four runs of 800 crops on PHerc0841, on slow processor cores. With one stream on PHerc0841: 0.76 to 0.80 seconds in three runs of 800 crops with some fast cores, and 1.22 to 1.31 in four runs of 567 to 800 crops on slow cores only; beside a computer game up to 1.47. The hours below rest on the 0.76 and the 1.31. An earlier version with another filter took 0.70 seconds in one longer run of 880 crops. A crop without papyrus takes about 6 milliseconds. Loading the network is not counted |
| Time for the largest prize region | **57 to 168 hours on one card, 15 to 59 on four** [calculated]. **No whole third has been run.** The region is the highest third of the largest prize volume, 24,298 x 9,867 x 9,867 voxels: 1,390,895 crops, counting crops at the rim of a tower for both towers. How many of them hold papyrus is not known. Both ends use times of the last public version with one stream, on PHerc0841. The low end takes 19% of the crops as read, at 0.76 seconds each, measured with some fast processor cores; the high end 33%, at 1.31 seconds, on slow cores only. Every other crop counts 6 milliseconds. These are the lowest and highest shares of seven other scrolls ([TRAINING_DATA.md](TRAINING_DATA.md), section 3). With three streams on slow cores (four runs of 800 crops, 0.83 to 0.93 seconds, median 0.85), from the median at a 23% share to the slowest at 33%, it is 77 to 120 hours. Three streams on fast cores have no undisturbed measurement. For four cards the lowest share is joined with the most even division (1.07) and the highest with the most uneven (1.40), though no scroll had both; with each of the seven scrolls at its own share and division it is 19 to 49 hours. A cold disk, compression, starts and repeated work are not counted. `--part` does not share the work evenly: by calculation, the slowest of four parts would take 1.07 to 1.40 times the mean |
| Time for all 13 prize regions | **18 to 54 days on one card, 5 to 19 on four** [calculated]: 437 to 1,286 hours on one card and 117 to 450 on four. They hold about 7.7 times as many crops as the largest one alone; shares and times as above. The division over four cards was worked out for the 25 towers of the largest region only; of the other twelve, eleven have 16 towers and one has 36. None has been run |
| A coarser grid, tested and not offered | the "twin" grid: two grids of steps of 176, the second moved by 88 on all three axes. In `settings.json`: `"grids": [{"origin": [0, 0, 0], "step": [176, 176, 176]}, {"origin": [88, 88, 88], "step": [176, 176, 176]}]`. **It failed our accuracy rule, written beforehand:** on PHerc0841, with labels we had already used, its mean AUC is .8431 against .8534 for the full grid, and .8434 was needed. On sheet ag405 it is .8156 against .8373, and .8173 was needed; it is lower on w00 too and higher on ag896. An earlier version of the program had missed a stricter rule with it, and we set this looser one after we knew that |

## What changed since the last public version

- **Repaired: faults of the program that passed without a word or with a wrong one.** In the last public version:
  - a block whose file had another name than the volume's description gives was taken as empty. The scores there could be wrong or 0, with code 0, also with `--missing error`;
  - a missing block in a volume with a fill value other than 0 was read as papyrus, with code 0;
  - a run that read nothing of a whole scan that is not empty, or a run with `--inside` and no room for a crop, could end with `DONE` and code 0;
  - blocks of Zarr 3 named with dots, or in shards, were called missing. The scores were right with `--missing fill`, but the count was wrong; with `--missing error` the towers failed;
  - a wrong large number in `progress/` made the program skip that tower and still end with code 0;
  - a full disk before the first tower or after the last one ended with code 1 and a traceback.
- **How it was tested.** The repairs: on made-up volumes only, on the processor, with a stand-in for the whole method (sheet finder, written side, filter and network). That they do no harm: on one box of PHerc0841 the program before and after the repairs wrote the same 160 blocks of scores (420 crops, one card, three streams). That scan has none of these faults, so this does not show that the repairs work.
- **Exit codes:** 6 is new, and 1 and 5 now end some runs that ended otherwise. See "Exit codes" under "Run".
- **An output folder begun with the last public version is refused.** Finish it with that version, or begin a new folder.
- **`read_box.py`** looks for a usable card before it downloads. **`was_read.py`** also compares the number of crops if the same command was run once more after the end.
- **`look.py` is repaired.** It drew a TIFF with missing or short strips or tiles as if it were whole; now it stops. Where a surface leaves what was read, it mixed scores with voxels that were not read, and these pixels came out too dark; now they are marked as not read. On our six stored runs `score_points.py`, which uses the same code, prints the same table before and after.
- **`example.py` and `example_segment.py`** say that the name of the folder is missing if it is left out, and end with code 2. Before, they ended in a traceback. What they write is the same.
- **Not repaired:** a wrong progress number inside the range is still believed.

## Licence

Our own code and documents: the MIT License, in `LICENSE`. What it does not cover, and all third-party parts: `THIRD_PARTY.md`. The scans have their own terms. Their stated default is CC BY-NC 4.0, which does not allow commercial use; check the terms of the scan you use, also for the ink volume you make from it.

## How to cite

Name this package, "inkroute, 2026 (copyright holder: see LICENSE)", with the address of this repository and the commit you used (the program still says 0.1.0). Please also name the parts it stands on: Reader V3 by Domenico Russo, the villa code of the Vesuvius Challenge, and the scan with its volume ID (addresses in `THIRD_PARTY.md`).

Questions and reports: the issue page of this repository.

## Tests

`python -m unittest discover -s tests` needs no card, no weights and no scan. On two cores of our computer, runs of these or nearly the same tests took 32, 36 and 66 minutes, the longest with much other work beside it. It writes up to about 1 GB of temporary files [estimate]; set `TMPDIR` if `/tmp` is small. The tests put a stand-in in place of the whole method, so they do not run the sheet finder, the written side, the flat layers, the way back or the network. They do not check how well it reads. They cover the runner and the programs beside it: `look.py`, `was_read.py`, `places.py`, `get_box.py`, `read_box.py` and `score_points.py`. One test starts the two example programs.

The container image does not hold those six programs. Run them in the environment made with pip, or mount this folder over the one in the image (not tested): `podman run --rm --security-opt label=disable --entrypoint python -v "$PWD:/app:ro" -v "$PWD/out:/out" inkroute look.py ...` (or `open.py`).

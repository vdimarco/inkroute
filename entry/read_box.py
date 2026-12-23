"""From the web address of a public scan to ink scores, in one command:

    python read_box.py ADDRESS FOLDER --box Z0 Z1 Y0 Y1 X0 X1 --weights reader-v3.pth          says how much it would download, and stops
    python read_box.py ADDRESS FOLDER --box Z0 Z1 Y0 Y1 X0 X1 --weights reader-v3.pth --go     downloads, reads, and writes the results

It runs three programs of this package, one after the other: get_box.py copies the blocks of the box, inkroute reads them, was_read.py marks what was
read. In FOLDER it leaves the copy, NAME-Z0-Y0-X0-ink.zarr and NAME-Z0-Y0-X0-read.zarr. ADDRESS and the box are those of get_box.py.
After a stop, run the same command again: blocks and layers that are finished are kept."""
import argparse
import json
from pathlib import Path
import signal

import get_box
import was_read
from inkroute import __main__ as inkroute


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('address')
    p.add_argument('folder', type=Path)
    p.add_argument('--box', type=int, nargs=6, required=True, metavar=('Z0', 'Z1', 'Y0', 'Y1', 'X0', 'X1'), help='in voxels; the upper ends are not included')
    p.add_argument('--weights', required=True, help='the weights file named in weights.json')
    p.add_argument('--around', action='store_true', help='also copy and read the scan around the box, so that its rim is read as often as its middle; a larger download')
    p.add_argument('--streams', type=int, default=1, help='crops on the card at once')
    p.add_argument('--device', default='cuda')
    p.add_argument('--go', action='store_true', help='download and run; without it the program only says how much it would download')
    a = p.parse_args(argv)
    if a.go and a.device.startswith('cuda'):
        try:
            import torch

            has_card = bool(torch.cuda.is_available())
        except Exception:
            has_card = False
        if not has_card:
            raise SystemExit('STOP: no usable graphics card was found, and nothing was downloaded. If this computer has an NVIDIA card, check first that nvidia-smi shows CUDA 13.0 or higher and that the packages are installed and, if you made a virtual environment, that it is active (README.md, "Install"). Without a card, run again with --device cpu; that is very slow: the made-up volume of README.md, 22 crops, took about 20 minutes on 4 processor cores. It was not tried on a real box.')
    if a.go and not Path(a.weights).is_file():
        raise SystemExit(f'STOP: the weights {a.weights} are not there. Fetch them first: README.md, "Install", step 3. Nothing was downloaded.')
    if not a.around and min(q-p for p, q in zip(a.box[::2], a.box[1::2])) < 351:
        raise SystemExit('STOP: without --around the box must have at least 351 voxels a side, or no crop may fit inside. Nothing was downloaded.')
    name = get_box.scan_path(a.address).rsplit('/', 1)[1]
    box = list(map(str, a.box))
    get_box.main([a.address, str(a.folder), '--box', *box, *['--around']*a.around, *['--go']*a.go])
    if not a.go:
        return 0
    ink, read = (a.folder/f'{name.removesuffix(".zarr")}-{"-".join(box[::2])}-{what}.zarr' for what in ('ink', 'read'))
    print(f'\nReading the box now; there is no need to type the command above. Output: {ink}', flush=True)
    code = inkroute.main([str(a.folder/name), str(ink), '--weights', a.weights, '--device', a.device, '--streams', str(a.streams), *['--inside']*(not a.around),
                          *(q for n, v in zip(('z0', 'z1', 'y0', 'y1', 'x0', 'x1'), box) for q in (f'--{n}', v))])
    if code:
        return code
    if read.exists():
        about = read/'.zattrs'
        if not about.is_file() or 'was_read' not in json.loads(about.read_text()):
            raise SystemExit(f'STOP: {read} was not finished. Delete this folder and run the same command again; the copy and the scores are kept.')
        print(f'{read} is there already')
        return 0
    signal.signal(signal.SIGINT, signal.default_int_handler)               # inkroute had taken Ctrl-C for itself
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    return was_read.main([str(ink), str(read)])


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit('STOPPED. What has arrived is kept; run the same command again to go on.') from None

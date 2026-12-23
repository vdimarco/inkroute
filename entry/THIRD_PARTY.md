# Third-party parts

The source package includes the adapted forward pass and licence notices. Users supply the external model, libraries and local scan.

**What our licence covers.** The MIT License in `LICENSE` covers our own code and documents only. The weights, the scans and the NVIDIA libraries keep their own terms, listed below. So do any labels; none are in this package, and we list no terms for them. The licence says nothing about ink volumes that the program makes from a scan; check the terms of that scan. Two MIT notices of others are kept unchanged in `licences/`: the villa ink model (its forward pass is in `inkroute/network.py`) and Reader V3.

| Part | Source, version | Licence | In this package? |
|---|---|---|---|
| **Reader V3** weights, `reader-v3.pth` | [huggingface.co/domenicor046/reader-v3](https://huggingface.co/domenicor046/reader-v3), revision `aee1d64bced4eb35546348f3d276b9e2a0b99c46`, sha256 `ea405417450abd8ace1b8ff79ebce3adb646c5e48ab95da46844d77efe984d8a` | MIT, by its model card | no: `weights.json` names it, the program checks its hash |
| Forward pass of the reader's network, `inkroute/network.py` | [ScrollPrize/villa](https://github.com/ScrollPrize/villa), `vesuvius/src/vesuvius/ink_detection`, revision `a546cf2` | MIT, Copyright (c) 2024 Vesuvius Challenge | **included,** with its licence in `licences/villa-MIT.txt` |
| cuda-bindings 13.5.1 | pypi.org/project/cuda-bindings | Apache-2.0 | no |
| cuda-pathfinder 1.10.1 | pypi.org/project/cuda-pathfinder | Apache-2.0 | no |
| cuda-toolkit 13.0.3.0 | pypi.org/project/cuda-toolkit | not stated in the package; its home page is NVIDIA's, developer.nvidia.com/cuda-toolkit | no |
| donfig 0.8.1.post1 | pypi.org/project/donfig | MIT | no |
| filelock 4.7.0 | pypi.org/project/filelock | MIT | no |
| fsspec 2026.9.0 | pypi.org/project/fsspec | BSD-3-Clause | no |
| google-crc32c 1.9.1 | pypi.org/project/google-crc32c | Apache-2.0 | no |
| Jinja2 3.1.6 | pypi.org/project/Jinja2 | BSD License | no |
| MarkupSafe 3.0.4 | pypi.org/project/MarkupSafe | BSD-3-Clause | no |
| mpmath 1.3.0 | pypi.org/project/mpmath | BSD | no |
| msgspec 0.23.0 | pypi.org/project/msgspec | BSD-3-Clause | no |
| networkx 3.7 | pypi.org/project/networkx | BSD-3-Clause | no |
| numcodecs 0.17.1 | pypi.org/project/numcodecs | MIT | no |
| numpy 2.5.5 | pypi.org/project/numpy | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | no |
| nvidia-cublas 13.1.1.3 | pypi.org/project/nvidia-cublas | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-cuda-cupti 13.0.85 | pypi.org/project/nvidia-cuda-cupti | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-cuda-nvrtc 13.0.88 | pypi.org/project/nvidia-cuda-nvrtc | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-cuda-runtime 13.0.96 | pypi.org/project/nvidia-cuda-runtime | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-cudnn-cu13 9.24.0.43 | pypi.org/project/nvidia-cudnn-cu13 | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-cufft 12.0.0.61 | pypi.org/project/nvidia-cufft | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-cufile 1.15.1.6 | pypi.org/project/nvidia-cufile | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-curand 10.4.0.35 | pypi.org/project/nvidia-curand | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-cusolver 12.0.4.66 | pypi.org/project/nvidia-cusolver | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-cusparse 12.6.3.3 | pypi.org/project/nvidia-cusparse | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-cusparselt-cu13 0.8.1 | pypi.org/project/nvidia-cusparselt-cu13 | NVIDIA Proprietary Software | no |
| nvidia-nccl-cu13 2.30.7 | pypi.org/project/nvidia-nccl-cu13 | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-nvjitlink 13.5.79 | pypi.org/project/nvidia-nvjitlink | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-nvshmem-cu13 3.4.5 | pypi.org/project/nvidia-nvshmem-cu13 | LicenseRef-NVIDIA-Proprietary | no |
| nvidia-nvtx 13.0.85 | pypi.org/project/nvidia-nvtx | Apache 2.0 | no |
| packaging 26.4 | pypi.org/project/packaging | Apache-2.0 OR BSD-2-Clause | no |
| PyYAML 6.0.5 | pypi.org/project/PyYAML | MIT | no |
| setuptools 84.2.1 | pypi.org/project/setuptools | MIT | no |
| sympy 1.14.0 | pypi.org/project/sympy | BSD | no |
| torch 2.14.0 | pypi.org/project/torch | Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND MIT | no |
| triton 3.8.0 | pypi.org/project/triton | MIT | no |
| typing_extensions 4.16.0 | pypi.org/project/typing_extensions | PSF-2.0 | no |
| zarr 3.4.2 | pypi.org/project/zarr | MIT | no |
| Scans of the scrolls | Vesuvius Challenge open data | Check the terms for each asset. The stated default is CC BY-NC 4.0. | no |

**Installed metadata.** The table covers all 37 name and version pairs in `requirements.lock`. Fourteen packages declare proprietary NVIDIA terms in an expression or licence field. For `nvidia-nvtx`, the licence field says Apache 2.0 while a classifier says proprietary. The metadata of `cuda-toolkit` gives no licence and names NVIDIA's CUDA Toolkit page as its home; we treat it as under NVIDIA's terms. The libraries are fetched when you install or build. This package is a recipe only: no built image is published, because an image would pass NVIDIA's libraries on. Check their terms before you pass on an image of your own.

**Teacher labels.** Six entries in the Reader V3 training list refer to the [dense archive](https://huggingface.co/domenicor046/ink9um-dense-labels#how-the-labels-were-made). Its current description identifies a canonical 2.4 µm model and explains that manual labels take priority where available. The sources include ink_canonical_2um. The exact examples seen in training are unverified. Another 70 rows refer to Reader V2 labels: in the table of [TRAINING_DATA.md](TRAINING_DATA.md), the 56 rows whose form begins with `native_v2_` and the 14 rows of PHerc0009B with the form `native_8p64_116kev`. The identity of their teacher remains uncertain. The packaged runner uses neither teacher nor label files. The organisers list Reader V3 as allowed.

The table reports package metadata. The public model history describes a sequence from ink_9um through Reader V2 to Reader V3.

**Models named here because they are not used.** They are other models for these scrolls: atlas-mini-h with its DINOVOL g256 backbone, Hecate and ink_canonical_2um. None of them is in this package, and the program does not use them. We found no licence for the g256 weights, and the training history of the last two is not clear to us.

**Licence texts:** our own code and documents are under the MIT License, whose text is in `LICENSE`. In `licences/`: `villa-MIT.txt` for the included forward pass, and `reader-v3-MIT.txt` (below).

The [pinned Reader V3 model card](https://huggingface.co/domenicor046/reader-v3/blob/aee1d64bced4eb35546348f3d276b9e2a0b99c46/README.md) declares MIT. That revision lists no separate licence file. The [author's repository](https://github.com/DomRusso2/reader-v3/tree/4a9f1c633d2f30d9b522922ec1cb52c082013183) directs users to that model. We preserve its [original MIT licence](https://github.com/DomRusso2/reader-v3/blob/4a9f1c633d2f30d9b522922ec1cb52c082013183/LICENSE) unchanged in [reader-v3-MIT.txt](licences/reader-v3-MIT.txt), copyright 2026 Domenico Russo. The model itself stays outside this package.

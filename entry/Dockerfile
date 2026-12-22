# The entry in a container. Build:  podman build -t inkroute .      (or docker build)
# The weights are not in the image. Fetch them as README.md says and mount them read-only; the program checks their hash:
#   podman run --rm --device nvidia.com/gpu=all --security-opt label=disable -v "$PWD/scans:/scans:ro" \
#       -v "$PWD/reader-v3.pth:/weights/reader-v3.pth:ro" -v "$PWD/out:/out" inkroute \
#       /scans/VOLUME.zarr /out/ink.zarr --weights /weights/reader-v3.pth --z0 A --z1 B
# The base is the official Python image, 3.12.16-slim, fetched on 21 December 2026 (UTC) and fixed by its digest.
FROM docker.io/library/python@sha256:c0f2c86bffc717a7b42cb53ff6022ff5f51f25f355ef496fca4b06b316e78fcd
ENV PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
COPY requirements.lock .
RUN pip install --require-hashes --no-deps -r requirements.lock
COPY LICENSE settings.json weights.json README.md CHECKLIST.md METHOD.md TRAINING_DATA.md THIRD_PARTY.md ./
COPY licences licences
COPY inkroute inkroute
ENTRYPOINT ["python", "-m", "inkroute"]

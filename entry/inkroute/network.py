"""The reader: a network that takes 17 layers of a flattened sheet and answers with ink for every pixel of it.

The forward pass is a CUDA/CPU port of the hybrid 3D/2D U-Net of villa (vesuvius/ink_detection, revision a546cf2), MIT License, Copyright (c) 2024
Vesuvius Challenge; the full text is in licences/villa-MIT.txt. The weights are not part of this repository; weights.json names them."""
import hashlib
from pathlib import Path

import torch
import torch.nn.functional as F


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        while part := f.read(1 << 22):
            h.update(part)
    return h.hexdigest()


def load(path, sha256, device):
    """The weights by name, after the file was found to be the pinned one."""
    got = digest(path)
    if got != sha256:
        raise SystemExit(f'STOP: {path} is not the pinned weights file: sha256 {got}, expected {sha256}')
    saved = torch.load(path, weights_only=True, map_location='cpu')
    if saved['config']['model_type'] != 'vesuvius_unet_3d_stem_2d' or saved['config']['image_normalization']['mode'] != 'robust_mad':
        raise SystemExit(f'STOP: {path} holds another kind of network')
    return {k: v.to(device) for k, v in saved['model'].items() if '.all_modules.' not in k}


def forward(x, weights):
    """x: (n, 1, 17, h, w), scaled. Returns ink between 0 and 1, (n, h, w)."""
    def params(key):
        return weights[key+'.weight'], weights.get(key+'.bias')

    def norm(x, key):
        weight, bias = params(key)
        return F.instance_norm(x, weight=weight, bias=bias)

    def block(x, key, stride=1, padding=1):
        return norm(F.conv2d(x, *params(key+'.conv'), stride=stride, padding=padding), key+'.norm')

    for i in (0, 3):
        x = F.conv3d(x, *params(f'depth_fusion.features.{i}'), padding=1)
        x = F.leaky_relu(norm(x, f'depth_fusion.features.{i+1}'))
    logits = F.conv3d(x, *params('depth_fusion.attention_logits'))
    x = torch.cat([(x*logits.softmax(2)).sum(2), x.amax(2)], dim=1)
    x = F.leaky_relu(block(x, 'network.shared_encoder.stem.convs.0'))
    skips = []
    for stage, count in enumerate((1, 3, 4, 6, 6, 6)):
        for i in range(count):
            key = f'network.shared_encoder.stages.{stage}.blocks.{i}'
            stride = 2 if stage > 0 and i == 0 else 1
            skip = F.avg_pool2d(x, 2) if stride == 2 else x
            x = F.leaky_relu(block(x, key+'.conv1', stride))
            if skip.shape[1] != x.shape[1]:
                skip = block(skip, key+'.skip.1', padding=0)
            x = F.leaky_relu(block(x, key+'.conv2')+skip)
        skips.append(x)
    for i, skip in enumerate(reversed(skips[:-1])):
        x = F.conv_transpose2d(x, *params(f'network.shared_decoder.transpconvs.{i}'), stride=2)
        x = F.leaky_relu(block(torch.cat([x, skip], dim=1), f'network.shared_decoder.stages.{i}.convs.0'))
    return F.conv2d(x, *params('network.task_heads.ink'))[:, 0].sigmoid()

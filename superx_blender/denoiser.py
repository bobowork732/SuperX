from __future__ import annotations

import math
from typing import List, Optional, Sequence


Pixel = Sequence[float]


def _clamp(value: float, lo: float, hi: float) -> float:
    return min(max(value, lo), hi)


def _color_distance(a: Pixel, b: Pixel) -> float:
    dr = float(a[0]) - float(b[0])
    dg = float(a[1]) - float(b[1])
    db = float(a[2]) - float(b[2])
    return math.sqrt(dr * dr + dg * dg + db * db)


def denoise_pixels(
    pixels: Sequence[Pixel],
    width: int,
    height: int,
    strength: float = 0.55,
    passes: int = 4,
    normals: Optional[Sequence[Pixel]] = None,
    albedo: Optional[Sequence[Pixel]] = None,
    depth: Optional[Sequence[float]] = None,
) -> List[List[float]]:
    """Small edge-aware A-trous-like denoiser for v0.3.

    Guide buffers are optional so final renders still denoise when native guide buffers are
    unavailable. Color, normal, albedo, and depth differences reduce filter weight.
    """

    if width <= 0 or height <= 0:
        return []
    strength = _clamp(strength, 0.0, 1.0)
    if strength <= 0.0:
        return [[float(c) for c in px] for px in pixels]

    current = [[float(px[0]), float(px[1]), float(px[2]), float(px[3]) if len(px) > 3 else 1.0] for px in pixels]
    kernel = (1.0 / 16.0, 4.0 / 16.0, 6.0 / 16.0, 4.0 / 16.0, 1.0 / 16.0)
    max_passes = max(1, min(int(passes), 8))

    for pass_index in range(max_passes):
        step = 1 << pass_index
        next_pixels = [px[:] for px in current]
        for y in range(height):
            for x in range(width):
                center_i = y * width + x
                center = current[center_i]
                accum = [0.0, 0.0, 0.0, 0.0]
                weight_sum = 0.0
                for ky in range(-2, 3):
                    yy = min(max(y + ky * step, 0), height - 1)
                    wy = kernel[ky + 2]
                    for kx in range(-2, 3):
                        xx = min(max(x + kx * step, 0), width - 1)
                        wx = kernel[kx + 2]
                        sample_i = yy * width + xx
                        sample = current[sample_i]
                        weight = wx * wy
                        weight *= math.exp(-_color_distance(center, sample) * (4.0 - 2.0 * strength))
                        if normals:
                            weight *= max(0.0, min(1.0, float(normals[center_i][0]) * float(normals[sample_i][0]) + float(normals[center_i][1]) * float(normals[sample_i][1]) + float(normals[center_i][2]) * float(normals[sample_i][2])))
                        if albedo:
                            weight *= math.exp(-_color_distance(albedo[center_i], albedo[sample_i]) * 2.0)
                        if depth:
                            weight *= math.exp(-abs(float(depth[center_i]) - float(depth[sample_i])) * 0.1)
                        accum[0] += sample[0] * weight
                        accum[1] += sample[1] * weight
                        accum[2] += sample[2] * weight
                        accum[3] += sample[3] * weight
                        weight_sum += weight
                if weight_sum > 0.0:
                    filtered = [c / weight_sum for c in accum]
                    blend = strength * (1.0 - pass_index / (max_passes + 1.0))
                    next_pixels[center_i] = [
                        center[0] * (1.0 - blend) + filtered[0] * blend,
                        center[1] * (1.0 - blend) + filtered[1] * blend,
                        center[2] * (1.0 - blend) + filtered[2] * blend,
                        center[3],
                    ]
        current = next_pixels
    return current


def apply_glow(pixels: Sequence[Pixel], width: int, height: int, strength: float, radius: int) -> List[List[float]]:
    if strength <= 0.0 or radius <= 0:
        return [[float(c) for c in px] for px in pixels]
    radius = max(1, min(int(radius), 16))
    source = [[float(px[0]), float(px[1]), float(px[2]), float(px[3]) if len(px) > 3 else 1.0] for px in pixels]
    out = [px[:] for px in source]
    for y in range(height):
        for x in range(width):
            center_i = y * width + x
            bloom = [0.0, 0.0, 0.0]
            weight_sum = 0.0
            for yy in range(max(0, y - radius), min(height, y + radius + 1)):
                for xx in range(max(0, x - radius), min(width, x + radius + 1)):
                    dx = xx - x
                    dy = yy - y
                    dist2 = dx * dx + dy * dy
                    weight = math.exp(-dist2 / max(radius * radius, 1))
                    px = source[yy * width + xx]
                    bright = max(max(px[0], px[1], px[2]) - 1.0, 0.0)
                    bloom[0] += px[0] * bright * weight
                    bloom[1] += px[1] * bright * weight
                    bloom[2] += px[2] * bright * weight
                    weight_sum += weight
            if weight_sum > 0.0:
                out[center_i][0] += bloom[0] / weight_sum * strength
                out[center_i][1] += bloom[1] / weight_sum * strength
                out[center_i][2] += bloom[2] / weight_sum * strength
    return out

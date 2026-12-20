#!/usr/bin/env python3
"""Analyze an image and derive a text-to-music prompt specification.

Two layers are kept separate on purpose:
  1. Signal layer (this script): measurable pixels -> tempo, key, mode,
     melody contour, rhythm density, dynamics, texture and structure.
  2. Semantic layer (the agent reading the image): subject, era, culture,
     medium and story -> genre family and instrumentation choices.

The script never guesses what the picture depicts. It reports numbers,
maps them with documented deterministic rules, and drafts prompts that
the agent then refines with the semantic reading.

Usage:
  python3 analyze_image.py IMAGE [--steps 32] [--scan horizontal]
      [--out report.md] [--json spec.json] [--midi melody.mid]

Dependencies: Pillow and numpy only.
"""

import argparse
import colorsys
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

# ---------------------------------------------------------------- helpers

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# Hue (degrees) -> tonic, following the circle of fifths. Inspired by
# Scriabin-style colour/key correspondences, but fixed and documented so
# results are reproducible and comparable across images.
HUE_TO_TONIC = [
    (0, "C"), (30, "G"), (60, "D"), (90, "A"), (120, "E"), (150, "B"),
    (180, "F#"), (210, "C#"), (240, "G#"), (270, "D#"), (300, "A#"),
    (330, "F"),
]

SCALES = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "lydian": [0, 2, 4, 6, 7, 9, 11],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "aeolian": [0, 2, 3, 5, 7, 8, 10],
    "harmonic minor": [0, 2, 3, 5, 7, 8, 11],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "major pentatonic": [0, 2, 4, 7, 9],
    "minor pentatonic": [0, 3, 5, 7, 10],
}


def clamp01(x):
    return float(min(1.0, max(0.0, x)))


def rgb_to_hsv_np(rgb):
    """rgb: HxWx3 float in [0,1]. Returns h in degrees, s and v in [0,1]."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    diff = mx - mn
    h = np.zeros_like(mx)
    mask = diff > 1e-9
    safe_diff = np.where(diff == 0, 1, diff)
    idx = mask & (mx == r)
    h[idx] = ((60 * ((g - b) / safe_diff) + 360) % 360)[idx]
    idx = mask & (mx == g)
    h[idx] = (60 * ((b - r) / safe_diff) + 120)[idx]
    idx = mask & (mx == b)
    h[idx] = (60 * ((r - g) / safe_diff) + 240)[idx]
    s = np.where(mx > 1e-9, diff / np.where(mx == 0, 1, mx), 0.0)
    return h % 360, s, mx


def entropy_norm(values, bins=64):
    hist, _ = np.histogram(values, bins=bins, range=(0.0, 1.0))
    p = hist / max(hist.sum(), 1)
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum() / math.log2(bins))


def hue_name(deg):
    names = ["red", "orange", "yellow", "chartreuse", "green", "teal",
             "cyan", "azure", "blue", "violet", "magenta", "rose"]
    return names[int(((deg + 15) % 360) // 30)]


def tonic_for_hue(deg):
    best = min(HUE_TO_TONIC,
               key=lambda kv: min(abs(kv[0] - deg), 360 - abs(kv[0] - deg)))
    return best[1]


def midi_name(m):
    return f"{NOTE_NAMES[m % 12]}{m // 12 - 1}"


def smooth(seq, window=3):
    if len(seq) < window:
        return list(seq)
    out = []
    half = window // 2
    for i in range(len(seq)):
        lo, hi = max(0, i - half), min(len(seq), i + half + 1)
        out.append(float(np.median(seq[lo:hi])))
    return out


# ---------------------------------------------------------------- analysis

def analyze(path, steps=32, scan="horizontal"):
    img = Image.open(path).convert("RGB")
    orig_w, orig_h = img.size
    img_small = img.copy()
    img_small.thumbnail((512, 512))
    rgb = np.asarray(img_small).astype(np.float64) / 255.0
    h_px, w_px = rgb.shape[:2]
    gray = rgb @ np.array([0.299, 0.587, 0.114])
    hue, sat, val = rgb_to_hsv_np(rgb)

    # Edges and texture
    gx = np.zeros_like(gray)
    gy = np.zeros_like(gray)
    gx[:, 1:-1] = gray[:, 2:] - gray[:, :-2]
    gy[1:-1, :] = gray[2:, :] - gray[:-2, :]
    grad = np.sqrt(gx ** 2 + gy ** 2)
    edge_density = clamp01(float((grad > 0.12).mean()) * 3.0)
    sharpness = clamp01(float(np.percentile(grad, 99)) * 1.5)
    # Diagonal energy share hints at swing / syncopation
    diag_share = clamp01(float(np.abs(gx * gy).mean()) * 40.0)

    brightness = float(gray.mean())
    contrast = clamp01(float(gray.std()) * 2.4)
    dyn_range = float(np.percentile(gray, 95) - np.percentile(gray, 5))
    dark_ratio = float((gray < 0.25).mean())
    light_ratio = float((gray > 0.75).mean())
    info_entropy = entropy_norm(gray)
    color_entropy = entropy_norm(sat)
    mean_sat = float(sat.mean())
    sat_weighted = (sat ** 2) * val  # emphasise saturated colour over skin and neutrals
    if sat_weighted.sum() > 1e-9:
        ang = np.deg2rad(hue)
        mean_hue = float(np.rad2deg(math.atan2(
            float((sat_weighted * np.sin(ang)).sum()),
            float((sat_weighted * np.cos(ang)).sum()))) % 360)
        hue_concentration = clamp01(math.hypot(
            float((sat_weighted * np.sin(ang)).sum()),
            float((sat_weighted * np.cos(ang)).sum())) / float(sat_weighted.sum()))
    else:
        mean_hue, hue_concentration = 0.0, 0.0
    warm_mask = ((hue < 70) | (hue > 330)) & (sat > 0.35)
    cool_mask = (hue >= 160) & (hue <= 300) & (sat > 0.35)
    warm_ratio = float(warm_mask.mean())
    cool_ratio = float(cool_mask.mean())
    warmth = clamp01(0.5 + (warm_ratio - cool_ratio) * 1.6)

    # Palette via deterministic k-means on sampled pixels. Median-cut
    # tends to merge saturated accents into neutrals, which loses the
    # very colours that should drive key and timbre decisions.
    flat = rgb.reshape(-1, 3)
    step = max(1, len(flat) // 20000)
    sample = flat[::step]
    rng = np.random.default_rng(7)
    centers = sample[rng.choice(len(sample), size=6, replace=False)]
    for _ in range(24):
        dists = ((sample[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
        labels = dists.argmin(axis=1)
        new_centers = np.array([
            sample[labels == i].mean(axis=0) if (labels == i).any() else centers[i]
            for i in range(6)])
        if np.allclose(new_centers, centers):
            centers = new_centers
            break
        centers = new_centers
    counts = np.bincount(labels, minlength=6).astype(float)
    counts /= counts.sum()
    palette = []
    for i in np.argsort(-counts):
        r, g, b = (centers[i] * 255).astype(int)
        hh, ss, vv = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        palette.append({
            "hex": f"#{r:02X}{g:02X}{b:02X}",
            "coverage": round(float(counts[i]), 3),
            "hue": hue_name(hh * 360) if ss > 0.18 else "neutral",
            "saturation": round(ss, 2),
            "value": round(vv, 2),
        })

    # Composition
    saliency = grad * 2.0 + np.abs(gray - brightness)
    ys, xs = np.mgrid[0:h_px, 0:w_px]
    wsum = saliency.sum() + 1e-9
    centroid_x = float((saliency * xs).sum() / wsum / max(w_px - 1, 1))
    centroid_y = float((saliency * ys).sum() / wsum / max(h_px - 1, 1))
    sym_lr = clamp01(1.0 - float(np.abs(gray - gray[:, ::-1]).mean()) * 4.0)
    sym_tb = clamp01(1.0 - float(np.abs(gray - gray[::-1, :]).mean()) * 4.0)
    center = gray[h_px // 4:3 * h_px // 4, w_px // 4:3 * w_px // 4]
    negative_space = clamp01(float((grad < 0.03).mean()))
    # Horizon: row with strongest horizontal edge energy in middle band
    row_edge = np.abs(gy).mean(axis=1)
    band = row_edge[h_px // 5:4 * h_px // 5]
    horizon_y = float((np.argmax(band) + h_px // 5) / max(h_px - 1, 1)) \
        if len(band) else 0.5
    grid = []
    for gy_i in range(3):
        row = []
        for gx_i in range(3):
            tile = saliency[gy_i * h_px // 3:(gy_i + 1) * h_px // 3,
                            gx_i * w_px // 3:(gx_i + 1) * w_px // 3]
            row.append(round(float(tile.mean()), 4))
        grid.append(row)

    # Scanning profiles. Horizontal scan: left to right is time, the
    # vertical position of visual weight is pitch. Vertical scan swaps
    # the roles and reads the image as stacked layers over time.
    def profile(axis_steps, horizontal=True):
        cols = []
        for i in range(axis_steps):
            if horizontal:
                sl = slice(i * w_px // axis_steps, (i + 1) * w_px // axis_steps)
                g, s_, gr, hu, sa = gray[:, sl], saliency[:, sl], grad[:, sl], hue[:, sl], sat[:, sl]
                pos = np.arange(h_px)[:, None] / max(h_px - 1, 1)
            else:
                sl = slice(i * h_px // axis_steps, (i + 1) * h_px // axis_steps)
                g, s_, gr, hu, sa = gray[sl, :], saliency[sl, :], grad[sl, :], hue[sl, :], sat[sl, :]
                pos = np.arange(w_px)[None, :] / max(w_px - 1, 1)
            w_ = s_.sum() + 1e-9
            cols.append({
                "brightness": float(g.mean()),
                "saturation": float(sa.mean()),
                "edge": clamp01(float((gr > 0.12).mean()) * 3.0),
                "energy": float(s_.mean()),  # normalized below
                "weight_pos": float((s_ * pos).sum() / w_),
                "hue": float(np.rad2deg(math.atan2(float(((sa ** 2) * np.sin(np.deg2rad(hu))).sum()), float(((sa ** 2) * np.cos(np.deg2rad(hu))).sum()))) % 360) if (sa > 0.2).any() else mean_hue,
            })
        return cols

    cols = profile(steps, horizontal=True)
    rows = profile(steps, horizontal=False)
    for prof in (cols, rows):
        ref = float(np.percentile([c["energy"] for c in prof], 90)) or 1.0
        for c in prof:
            c["energy"] = clamp01(c["energy"] / ref)
    main_profile = cols if scan == "horizontal" else rows
    cross_profile = rows if scan == "horizontal" else cols

    # Periodicity of the scan energy suggests meter and loop length
    energy_seq = np.array([c["energy"] for c in main_profile])
    trend = np.linspace(energy_seq[0], energy_seq[-1], len(energy_seq))
    spectrum = np.abs(np.fft.rfft(energy_seq - trend))
    period = None
    if len(spectrum) > 3 and spectrum[2:].max() > 0:
        k = int(np.argmax(spectrum[2:])) + 2
        period = round(steps / k, 1)

    # Self-similarity at lags suggests motif repetition
    feats = np.array([[c["brightness"], c["saturation"], c["edge"],
                       c["weight_pos"]] for c in main_profile])
    best_lag, best_sim = None, -1.0
    for lag in (8, 12, 16):
        if lag >= steps:
            continue
        a, b = feats[:-lag], feats[lag:]
        sim = 1.0 - float(np.abs(a - b).mean())
        if sim > best_sim:
            best_lag, best_sim = lag, sim

    # Saturated accent hues can be small in area yet decisive for mood
    # and timbre, so report them separately from the coverage palette.
    accent_weight = np.where(sat > 0.4, sat ** 2, 0.0)
    accent_bins = np.zeros(12)
    bin_idx = ((hue + 15) % 360 // 30).astype(int)
    for i in range(12):
        accent_bins[i] = accent_weight[bin_idx == i].sum()
    total_accent = accent_bins.sum()
    accent_hues = []
    if total_accent > 0:
        for i in np.argsort(-accent_bins)[:3]:
            if accent_bins[i] / total_accent > 0.08:
                accent_hues.append({
                    "hue": hue_name(i * 30),
                    "share_of_saturated": round(float(accent_bins[i] / total_accent), 3),
                })

    bands = {}
    for name, sl in [("top", slice(0, h_px // 3)),
                     ("middle", slice(h_px // 3, 2 * h_px // 3)),
                     ("bottom", slice(2 * h_px // 3, h_px))]:
        bands[name] = {
            "energy": round(clamp01(float(saliency[sl].mean()) * 1.6), 3),
            "brightness": round(float(gray[sl].mean()), 3),
            "darkness": round(float((gray[sl] < 0.3).mean()), 3),
        }

    metrics = {
        "size": [orig_w, orig_h],
        "aspect_ratio": round(orig_w / orig_h, 3),
        "orientation": "landscape" if orig_w > orig_h * 1.1 else
                       "portrait" if orig_h > orig_w * 1.1 else "square",
        "brightness": round(brightness, 3),
        "contrast": round(contrast, 3),
        "dynamic_range": round(dyn_range, 3),
        "dark_ratio": round(dark_ratio, 3),
        "light_ratio": round(light_ratio, 3),
        "mean_saturation": round(mean_sat, 3),
        "dominant_hue_deg": round(mean_hue, 1),
        "dominant_hue": hue_name(mean_hue),
        "hue_concentration": round(hue_concentration, 3),
        "warmth": round(warmth, 3),
        "edge_density": round(edge_density, 3),
        "sharpness": round(sharpness, 3),
        "diagonal_share": round(diag_share, 3),
        "information_entropy": round(info_entropy, 3),
        "color_entropy": round(color_entropy, 3),
        "negative_space": round(negative_space, 3),
        "symmetry_left_right": round(sym_lr, 3),
        "symmetry_top_bottom": round(sym_tb, 3),
        "saliency_centroid": [round(centroid_x, 3), round(centroid_y, 3)],
        "center_brightness": round(float(center.mean()), 3),
        "horizon_y": round(horizon_y, 3),
        "grid_energy_3x3": grid,
        "bands": bands,
        "palette": palette,
        "accent_hues": accent_hues,
        "scan_period_steps": period,
        "motif_repeat_lag_steps": best_lag,
        "motif_repeat_similarity": round(best_sim, 3),
    }
    return metrics, main_profile, cross_profile


# ---------------------------------------------------------------- mapping

def map_to_music(m, profile, steps):
    # Saturation only lifts valence when the image is also bright. A dark
    # saturated image reads intense rather than hopeful.
    valence = clamp01(0.15 + 0.55 * m["brightness"]
                      + 0.35 * m["mean_saturation"] * m["brightness"]
                      + 0.2 * (m["warmth"] - 0.5))
    entropy_norm = clamp01((m["information_entropy"] - 0.55) / 0.45)
    arousal = clamp01(0.35 * m["edge_density"] + 0.25 * m["contrast"]
                      + 0.2 * entropy_norm + 0.2 * m["mean_saturation"])
    tension = clamp01(0.5 * (1 - m["hue_concentration"])
                      + 0.5 * m["contrast"])

    tonic = tonic_for_hue(m["dominant_hue_deg"])
    if m["mean_saturation"] < 0.12:
        key_confidence = "low (near-monochrome image, tonic is a convention)"
    elif m["hue_concentration"] > 0.55:
        key_confidence = "high (one hue family dominates)"
    else:
        key_confidence = "medium (several hue families compete)"

    if valence > 0.62 and arousal > 0.55:
        mode = "lydian"
    elif valence > 0.58:
        mode = "major"
    elif valence > 0.48 and arousal <= 0.45:
        mode = "major pentatonic"
    elif valence > 0.45:
        mode = "mixolydian" if m["warmth"] > 0.55 else "dorian"
    elif valence > 0.36:
        mode = "dorian" if arousal > 0.5 else "aeolian"
    elif arousal > 0.6:
        mode = "phrygian"
    elif tension > 0.6:
        mode = "harmonic minor"
    else:
        mode = "aeolian"

    bpm = int(round((64 + arousal * 68) / 2.0) * 2)
    bpm = max(56, min(144, bpm))

    period = m["scan_period_steps"]
    if period and abs(period - round(period)) < 0.6:
        p = int(round(period))
        if p % 3 == 0 and p % 2 != 0:
            meter = "3/4"
        elif p % 6 == 0:
            meter = "6/8"
        else:
            meter = "4/4"
    else:
        meter = "4/4"
    swing = "light swing" if m["diagonal_share"] > 0.45 and arousal < 0.65 \
        else "straight" if m["symmetry_left_right"] > 0.55 else "syncopated"

    # Melody from the scan: visual weight high in frame -> high pitch.
    melody_steps = 16
    per = max(1, steps // melody_steps)
    raw_pitch, velocities, rests = [], [], []
    energies = [c["energy"] for c in profile]
    rest_threshold = float(np.median(energies)) * 0.45
    for i in range(melody_steps):
        chunk = profile[i * per:(i + 1) * per] or profile[-1:]
        pos = float(np.mean([c["weight_pos"] for c in chunk]))
        energy = float(np.mean([c["energy"] for c in chunk]))
        raw_pitch.append(1.0 - pos)
        velocities.append(round(0.35 + 0.65 * energy, 2))
        rests.append(energy < rest_threshold and m["negative_space"] > 0.35)
    raw_pitch = smooth(raw_pitch)
    scale = SCALES[mode]
    tonic_midi = 60 + NOTE_NAMES.index(tonic)
    if tonic_midi > 66:
        tonic_midi -= 12
    degrees = []
    span = len(scale) * 2 - 1
    lo, hi = min(raw_pitch), max(raw_pitch)
    for p in raw_pitch:
        norm = 0.5 if hi - lo < 1e-6 else (p - lo) / (hi - lo)
        # Blend absolute register with normalized contour so a bright,
        # top-heavy image still sounds higher than a dark, bottom-heavy one.
        blended = 0.55 * norm + 0.45 * clamp01(p)
        degrees.append(int(round(blended * span)))
    melody = []
    for i, d in enumerate(degrees):
        midi = tonic_midi + 12 * (d // len(scale)) + scale[d % len(scale)]
        melody.append({
            "step": i + 1,
            "note": None if rests[i] else midi_name(midi),
            "midi": None if rests[i] else midi,
            "velocity": velocities[i],
        })
    played = [n["midi"] for n in melody if n["midi"] is not None]
    if played and max(played) > 79:
        for n in melody:
            if n["midi"] is not None:
                n["midi"] -= 12
                n["note"] = midi_name(n["midi"])
    contour = []
    for a, b in zip(degrees, degrees[1:]):
        contour.append("up" if b > a else "down" if b < a else "same")
    ups, downs = contour.count("up"), contour.count("down")
    if ups > downs * 1.6:
        contour_word = "steadily rising"
    elif downs > ups * 1.6:
        contour_word = "steadily falling"
    elif degrees[len(degrees) // 2] >= max(degrees[:3] + degrees[-3:]):
        contour_word = "arch-shaped, peaking in the middle"
    else:
        contour_word = "wave-like, undulating"

    # Rhythm accents from edge peaks in the fine scan
    edge_seq = [c["edge"] for c in profile]
    rhythm = "".join(
        "X" if e >= 0.55 else "x" if e >= 0.32 else "."
        for e in edge_seq)
    rhythm_density = clamp01(sum(1 for ch in rhythm if ch != ".") / len(rhythm))

    # Harmony: one chord per quarter of the scan, root from local hue,
    # quality from local brightness.
    chords = []
    quarter = max(1, steps // 4)
    for i in range(4):
        chunk = profile[i * quarter:(i + 1) * quarter] or profile[-1:]
        local_hue = float(np.median([c["hue"] for c in chunk]))
        local_bright = float(np.mean([c["brightness"] for c in chunk]))
        local_sat = float(np.mean([c["saturation"] for c in chunk]))
        root = tonic_for_hue(local_hue)
        quality = "maj7" if local_bright > 0.62 else \
                  "m7" if local_bright < 0.4 else \
                  "add9" if local_sat > 0.4 else "sus4"
        chords.append(f"{root}{quality}")

    # Structure from the energy curve in quarters
    q_energy = []
    for i in range(4):
        chunk = energies[i * quarter:(i + 1) * quarter] or energies[-1:]
        q_energy.append(round(float(np.mean(chunk)), 3))
    peak_q = int(np.argmax(q_energy)) + 1
    structure = (f"energy by quarter {q_energy}, peak in quarter {peak_q}, "
                 f"map to intro, build, peak and release accordingly")

    # Texture and production from image surface qualities
    if m["negative_space"] > 0.55 and m["edge_density"] < 0.35:
        density_word, arrangement = "sparse", "sparse arrangement with long silences"
    elif m["information_entropy"] > 0.88 or m["edge_density"] > 0.62:
        density_word, arrangement = "dense", "dense layered arrangement"
    else:
        density_word, arrangement = "medium", "medium-density arrangement"
    if density_word == "dense":
        reverb = "medium plate reverb"
    elif m["negative_space"] > 0.5:
        reverb = "large hall reverb"
    elif m["contrast"] > 0.55:
        reverb = "intimate room reverb"
    else:
        reverb = "medium plate reverb"
    production = ("dry and close" if m["sharpness"] > 0.65 else
                  "soft and washed" if m["sharpness"] < 0.3 else "polished")
    if m["mean_saturation"] < 0.15:
        production += ", muted lo-fi colour"
    elif m["mean_saturation"] > 0.5:
        production += ", vivid saturated mix"

    # Signal-only genre family hint. The semantic layer may override this.
    if arousal < 0.35 and m["negative_space"] > 0.45:
        genre_hint = "ambient neoclassical"
    elif arousal > 0.68 and m["contrast"] > 0.55:
        genre_hint = "driving electronic"
    elif m["brightness"] < 0.35 and m["mean_saturation"] > 0.45:
        genre_hint = "dark cinematic"
    elif m["warmth"] > 0.62 and arousal < 0.6:
        genre_hint = "warm acoustic folk-jazz"
    elif valence < 0.4 and arousal > 0.5:
        genre_hint = "dark cinematic"
    elif m["edge_density"] < 0.4:
        genre_hint = "dreamy downtempo"
    else:
        genre_hint = "cinematic instrumental pop"

    instruments = []
    if m["bands"]["top"]["energy"] > 0.3:
        instruments.append("high strings or bells")
    instruments.append("felt piano" if m["sharpness"] < 0.45 else "bright piano")
    if m["edge_density"] > 0.45:
        instruments.append("plucked strings")
    if m["bands"]["bottom"]["darkness"] > 0.3:
        instruments.append("deep cello and sub bass")
    else:
        instruments.append("warm acoustic bass")
    if arousal > 0.55:
        instruments.append("soft electronic percussion")
    if m["negative_space"] > 0.45:
        instruments.append("airy synth pads")

    mood_words = []
    mood_words.append("bright and hopeful" if valence > 0.6 else
                      "melancholic" if valence < 0.4 else "bittersweet")
    mood_words.append("energetic" if arousal > 0.62 else
                      "calm" if arousal < 0.38 else "flowing")
    if tension > 0.62:
        mood_words.append("tense")
    if m["warmth"] > 0.65:
        mood_words.append("warm")
    elif m["warmth"] < 0.35:
        mood_words.append("cool and distant")

    return {
        "valence": round(valence, 3),
        "arousal": round(arousal, 3),
        "tension": round(tension, 3),
        "tonic": tonic,
        "key_confidence": key_confidence,
        "mode": mode,
        "bpm": bpm,
        "meter": meter,
        "groove": swing,
        "genre_hint_signal_only": genre_hint,
        "mood": mood_words,
        "instruments": instruments,
        "melody_16_steps": melody,
        "melody_contour": contour_word,
        "rhythm_pattern_32": rhythm,
        "rhythm_density": round(rhythm_density, 3),
        "chord_progression_quarters": chords,
        "structure": structure,
        "arrangement_density": density_word,
        "arrangement": arrangement,
        "reverb": reverb,
        "production": production,
    }


# ---------------------------------------------------------------- prompts

def draft_prompts(m, s):
    instruments = ", ".join(s["instruments"][:4])
    mood = ", ".join(s["mood"])
    notes = " ".join(n["note"] or "rest" for n in s["melody_16_steps"])
    chords = " - ".join(s["chord_progression_quarters"])
    suno = (
        f"{s['genre_hint_signal_only']}, instrumental, {mood}, "
        f"{s['bpm']} BPM, {s['meter']}, {s['tonic']} {s['mode']}, "
        f"{instruments}, {s['melody_contour']} melody, "
        f"{s['arrangement']}, {s['reverb']}, {s['production']} production, "
        f"no vocals, no lyrics"
    )
    descriptive = (
        f"An instrumental {s['genre_hint_signal_only']} piece at {s['bpm']} BPM "
        f"in {s['meter']}, key of {s['tonic']} {s['mode']}, {mood}. "
        f"Lead melody follows a {s['melody_contour']} contour over the "
        f"progression {chords}. Instrumentation: {instruments}. "
        f"{s['arrangement'].capitalize()} with {s['reverb']} and a "
        f"{s['production']} mix. Structure follows the image energy curve: "
        f"{s['structure']}."
    )
    zh = {
        "ambient neoclassical": "氛围新古典", "driving electronic": "律动电子",
        "warm acoustic folk-jazz": "温暖原声民谣爵士",
        "dark cinematic": "暗黑电影配乐", "dreamy downtempo": "梦幻慢板电子",
        "cinematic instrumental pop": "电影感器乐流行",
        "bright and hopeful": "明亮而充满希望", "melancholic": "忧郁",
        "bittersweet": "苦甜交织", "energetic": "富有能量", "calm": "平静",
        "flowing": "流动", "tense": "带张力", "warm": "温暖",
        "cool and distant": "清冷疏离",
        "high strings or bells": "高音弦乐与铃声", "felt piano": "毛毡钢琴",
        "bright piano": "明亮钢琴", "plucked strings": "拨弦",
        "deep cello and sub bass": "低沉大提琴与低音",
        "warm acoustic bass": "温暖原声贝斯",
        "soft electronic percussion": "柔和电子打击乐",
        "airy synth pads": "空灵合成器铺底",
        "steadily rising": "持续上行", "steadily falling": "持续下行",
        "arch-shaped, peaking in the middle": "拱形、中段达峰",
        "wave-like, undulating": "波浪起伏",
        "sparse arrangement with long silences": "稀疏编曲、留白充足",
        "dense layered arrangement": "密集分层编曲",
        "medium-density arrangement": "中等密度编曲",
        "large hall reverb": "大厅混响", "intimate room reverb": "亲近的房间混响",
        "medium plate reverb": "中等板式混响",
        "dry and close": "干声贴近", "soft and washed": "柔和水洗感",
        "polished": "精致抛光",
    }
    def t(text):
        for en, cn in sorted(zh.items(), key=lambda kv: -len(kv[0])):
            text = text.replace(en, cn)
        return text
    chinese = (
        f"{t(s['genre_hint_signal_only'])}风格纯音乐，{t(mood)}，{s['bpm']} BPM，"
        f"{s['meter']}拍，{s['tonic']} {s['mode']}调式，乐器以"
        f"{t(instruments)}为主，旋律呈{t(s['melody_contour'])}走向，"
        f"{t(s['arrangement'])}，{t(s['reverb'])}，{t(s['production'])}的混音质感，"
        f"无人声无歌词"
    )
    return {
        "suno_style": suno,
        "descriptive_udio_stable_audio": descriptive,
        "chinese": chinese,
        "melody_notes_for_reference": notes,
        "negative": "no vocals, no lyrics, no artist imitation, "
                    "avoid sudden genre changes",
        "warning": "Text-to-music models rarely reproduce an exact note "
                   "sequence from text. Treat the notes as a contour "
                   "reference, or export the MIDI for exact control.",
    }


# ---------------------------------------------------------------- midi

def _varlen(n):
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append(0x80 | (n & 0x7F))
        n >>= 7
    return bytes(reversed(out))


def write_midi(path, spec):
    """Write melody plus chord roots as a format-1 MIDI file, no deps."""
    bpm = spec["bpm"]
    ticks = 480
    step_ticks = ticks // 2  # eighth notes
    melody_events = b""
    pending = 0
    for note in spec["melody_16_steps"]:
        if note["midi"] is None:
            pending += step_ticks
            continue
        vel = int(40 + note["velocity"] * 70)
        melody_events += _varlen(pending) + bytes([0x90, note["midi"], vel])
        melody_events += _varlen(step_ticks - 20) + bytes([0x80, note["midi"], 0])
        pending = 20
    melody_events += _varlen(0) + b"\xff\x2f\x00"

    chord_events = b""
    for chord in spec["chord_progression_quarters"]:
        root_name = chord.rstrip("maj7add9sus4m7") or chord[:1]
        # Recover root spelling such as F# or C# from the chord label
        for name in sorted(NOTE_NAMES, key=len, reverse=True):
            if chord.startswith(name):
                root_name = name
                break
        root = 48 + NOTE_NAMES.index(root_name)
        third = root + (3 if "m7" in chord and "maj" not in chord else 4)
        for pitch in (root, third, root + 7):
            chord_events += _varlen(0) + bytes([0x91, pitch, 55])
        chord_events += _varlen(step_ticks * 4 - 20)
        for j, pitch in enumerate((root, third, root + 7)):
            chord_events += _varlen(0 if j == 0 else 0) + bytes([0x81, pitch, 0])
        chord_events += _varlen(20)
    chord_events += _varlen(0) + b"\xff\x2f\x00"

    tempo = int(60_000_000 / bpm)
    meta = (_varlen(0) + b"\xff\x51\x03" + tempo.to_bytes(3, "big")
            + _varlen(0) + b"\xff\x2f\x00")

    def track(data):
        return b"MTrk" + struct.pack(">I", len(data)) + data

    header = b"MThd" + struct.pack(">IHHH", 6, 1, 3, ticks)
    Path(path).write_bytes(header + track(meta) + track(melody_events)
                           + track(chord_events))


# ---------------------------------------------------------------- report

def render_report(image_name, m, s, prompts, scan):
    pal = ", ".join(f"{p['hex']} {p['hue']} {int(p['coverage'] * 100)}%"
                    for p in m["palette"])
    notes = prompts["melody_notes_for_reference"]
    lines = [
        f"# Image to music analysis: {image_name}",
        "",
        "Signal layer only. Add the semantic reading (subject, era, culture,",
        "medium, story) before finalizing genre and instrumentation.",
        "",
        "## Measured image metrics",
        "",
        f"- Size {m['size'][0]}x{m['size'][1]}, {m['orientation']}, "
        f"aspect {m['aspect_ratio']}",
        f"- Brightness {m['brightness']}, contrast {m['contrast']}, "
        f"dynamic range {m['dynamic_range']}, dark {m['dark_ratio']}, "
        f"light {m['light_ratio']}",
        f"- Saturation {m['mean_saturation']}, dominant hue "
        f"{m['dominant_hue']} {m['dominant_hue_deg']} deg, hue concentration "
        f"{m['hue_concentration']}, warmth {m['warmth']}",
        f"- Edge density {m['edge_density']}, sharpness {m['sharpness']}, "
        f"diagonal share {m['diagonal_share']}",
        f"- Information entropy {m['information_entropy']}, color entropy "
        f"{m['color_entropy']}, negative space {m['negative_space']}",
        f"- Symmetry left-right {m['symmetry_left_right']}, top-bottom "
        f"{m['symmetry_top_bottom']}, saliency centroid "
        f"{m['saliency_centroid']}, horizon y {m['horizon_y']}",
        f"- Palette: {pal}",
        f"- Saturated accent hues: {m['accent_hues']}",
        f"- Scan mode {scan}, energy period {m['scan_period_steps']} steps, "
        f"motif repeat lag {m['motif_repeat_lag_steps']} steps "
        f"(similarity {m['motif_repeat_similarity']})",
        "",
        "## Derived musical specification",
        "",
        f"- Valence {s['valence']}, arousal {s['arousal']}, tension {s['tension']}",
        f"- Key {s['tonic']} {s['mode']} (confidence: {s['key_confidence']})",
        f"- Tempo {s['bpm']} BPM, meter {s['meter']}, groove {s['groove']}",
        f"- Mood: {', '.join(s['mood'])}",
        f"- Genre hint from signal only: {s['genre_hint_signal_only']}",
        f"- Instruments: {', '.join(s['instruments'])}",
        f"- Melody contour: {s['melody_contour']}",
        f"- Melody 16 steps: {notes}",
        f"- Rhythm pattern 32 steps: {s['rhythm_pattern_32']} "
        f"(density {s['rhythm_density']})",
        f"- Chords by scan quarter: {' - '.join(s['chord_progression_quarters'])}",
        f"- Structure: {s['structure']}",
        f"- Arrangement: {s['arrangement']}, {s['reverb']}, "
        f"{s['production']} production",
        "",
        "## Draft prompts",
        "",
        "Suno style:",
        "",
        "```text",
        prompts["suno_style"],
        "```",
        "",
        "Descriptive (Udio / Stable Audio / generic):",
        "",
        "```text",
        prompts["descriptive_udio_stable_audio"],
        "```",
        "",
        "Chinese:",
        "",
        "```text",
        prompts["chinese"],
        "```",
        "",
        f"Negative: {prompts['negative']}",
        "",
        prompts["warning"],
        "",
    ]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("image")
    ap.add_argument("--steps", type=int, default=32,
                    help="scan resolution, default 32")
    ap.add_argument("--scan", choices=["horizontal", "vertical"],
                    default="horizontal")
    ap.add_argument("--out", help="write markdown report here")
    ap.add_argument("--json", help="write full JSON spec here")
    ap.add_argument("--midi", help="write melody and chords as MIDI here")
    args = ap.parse_args(argv)

    metrics, profile, _cross = analyze(args.image, args.steps, args.scan)
    spec = map_to_music(metrics, profile, args.steps)
    prompts = draft_prompts(metrics, spec)
    report = render_report(Path(args.image).name, metrics, spec, prompts,
                           args.scan)
    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps(
            {"metrics": metrics, "music": spec, "prompts": prompts},
            ensure_ascii=False, indent=2), encoding="utf-8")
    if args.midi:
        write_midi(args.midi, spec)
    print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())

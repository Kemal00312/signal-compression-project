#!/usr/bin/env python3
"""Diagnose SSIM shape mismatch on a USC-SIPI-style TIFF (Mandrill/Baboon).

Does not modify compression_gui.py. Loads 4.2.03.tiff, runs JPEG (DCT),
prints mse_ref / recon_luma / _original_bgr shapes immediately before SSIM,
and re-raises the raw SSIM exception (except swallowed in the GUI).
"""
from __future__ import annotations

import os
import sys
import traceback
import urllib.request

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

TIFF_PATH = os.path.join(ROOT, "tests", "manual", "4.2.03.tiff")
TIFF_RGBA_PATH = os.path.join(ROOT, "tests", "manual", "4.2.03_rgba.tiff")


def _make_mandrill_like(h: int = 512, w: int = 512) -> np.ndarray:
    """Photographic-like 512x512 BGR uint8 (high-frequency color texture)."""
    rng = np.random.RandomState(42)
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.clip(90 + 80 * np.sin(xx / 7.0) + 40 * np.sin(yy / 11.0), 0, 255)
    g = np.clip(60 + 90 * np.sin(xx / 13.0 + 1.2) + 50 * np.cos(yy / 9.0), 0, 255)
    b = np.clip(40 + 70 * np.cos(xx / 17.0) + 90 * np.sin(yy / 5.0), 0, 255)
    noise = rng.randint(-35, 36, size=(h, w, 3))
    rgb = np.stack([r, g, b], axis=-1).astype(np.int16) + noise
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def ensure_tiff(path: str, rgba: bool = False) -> str:
    if os.path.isfile(path):
        print(f"[TIFF] mevcut: {path}")
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    urls = [
        "https://sipi.usc.edu/database/download.php?vol=misc&img=4.2.03",
        "http://sipi.usc.edu/database/misc/4.2.03.tiff",
    ]
    raw = None
    if not rgba:
        for url in urls:
            try:
                print(f"[TIFF] indirme denemesi: {url}")
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    raw = resp.read()
                if raw and len(raw) > 10_000:
                    with open(path, "wb") as f:
                        f.write(raw)
                    print(f"[TIFF] indirildi ({len(raw)} bytes) -> {path}")
                    return path
            except Exception as e:
                print(f"[TIFF] indirme başarısız: {e}")
    bgr = _make_mandrill_like()
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    if rgba:
        alpha = np.full((rgb.shape[0], rgb.shape[1], 1), 255, dtype=np.uint8)
        arr = np.concatenate([rgb, alpha], axis=2)
        Image.fromarray(arr, mode="RGBA").save(path, format="TIFF")
        print(f"[TIFF] sentetik RGBA yazıldı: {path} shape={arr.shape}")
    else:
        Image.fromarray(rgb, mode="RGB").save(path, format="TIFF")
        print(f"[TIFF] sentetik RGB yazıldı: {path} shape={rgb.shape}")
    return path


def inspect_file(path: str) -> None:
    print(f"\n===== DOSYA İNCELEME: {os.path.basename(path)} =====")
    with open(path, "rb") as f:
        buf = np.frombuffer(f.read(), dtype=np.uint8)
    unchanged = cv2.imdecode(buf, cv2.IMREAD_UNCHANGED)
    color = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    pil = Image.open(path)
    print(f"  PIL: mode={pil.mode} size={pil.size}")
    if unchanged is not None:
        print(f"  cv2.IMREAD_UNCHANGED: shape={unchanged.shape} dtype={unchanged.dtype}")
    if color is not None:
        print(f"  cv2.IMREAD_COLOR:     shape={color.shape} dtype={color.dtype}")


def run_jpeg_ssim_probe(path: str) -> None:
    from compression_gui import CompressionApp
    from skimage.metrics import structural_similarity as _ssim
    from core.utils import ssim_fn

    print(f"\n===== JPEG + SSIM PROBE: {os.path.basename(path)} =====")
    app = CompressionApp()
    app.withdraw()
    try:
        app.method_var.set("JPEG (DCT)")
        app.comp_mode_var.set("BPP")
        app.compression_coeff_entry.delete(0, "end")
        app.compression_coeff_entry.insert(0, "0.5")
        app._image_path = path
        app._reload_luma()
        print(f"  _is_color_image = {app._is_color_image}")
        print(f"  _luma.shape     = {None if app._luma is None else (app._luma.shape, app._luma.dtype)}")
        orig = app._original_bgr
        print(f"  _original_bgr   = {None if orig is None else (orig.shape, orig.dtype)}")

        snap = app._snapshot_process_inputs()
        with app._use_process_snap(snap):
            result = app._process_compute_body(snap)

        recon_luma = result["recon_luma"]
        luma = snap["luma"]
        if isinstance(recon_luma, np.ndarray) and recon_luma.ndim == 3:
            mse_ref = app._get_resized_color_bgr()
            if mse_ref is None:
                mse_ref = luma
        else:
            mse_ref = luma

        print("\n--- SSIM bloğundan HEMEN ÖNCE ---")
        print(f"  mse_ref.shape      = {getattr(mse_ref, 'shape', None)}  dtype={getattr(mse_ref, 'dtype', None)}")
        print(f"  recon_luma.shape   = {getattr(recon_luma, 'shape', None)}  dtype={getattr(recon_luma, 'dtype', None)}")
        ob = app._original_bgr
        print(f"  _original_bgr.shape= {None if ob is None else ob.shape}  dtype={None if ob is None else ob.dtype}")

        same = (
            isinstance(mse_ref, np.ndarray)
            and isinstance(recon_luma, np.ndarray)
            and mse_ref.shape == recon_luma.shape
        )
        print(f"  ŞEKİLLER AYNI MI?  {same}")
        if isinstance(mse_ref, np.ndarray) and isinstance(recon_luma, np.ndarray):
            print(f"  kanal mse_ref      = {mse_ref.shape[2] if mse_ref.ndim == 3 else '2D'}")
            print(f"  kanal recon_luma   = {recon_luma.shape[2] if recon_luma.ndim == 3 else '2D'}")
            print(f"  H/W mse_ref        = {mse_ref.shape[:2]}")
            print(f"  H/W recon_luma     = {recon_luma.shape[:2]}")
            print(f"  H/W farkı var mı?  {mse_ref.shape[:2] != recon_luma.shape[:2]}")
            ch_ref = mse_ref.shape[2] if mse_ref.ndim == 3 else 1
            ch_rec = recon_luma.shape[2] if recon_luma.ndim == 3 else 1
            print(f"  kanal farkı var mı? {ch_ref != ch_rec}  ({ch_ref} vs {ch_rec})")

        mse = float(np.mean((mse_ref.astype(np.float64) - recon_luma.astype(np.float64)) ** 2))
        psnr = 10 * np.log10(255**2 / mse) if mse > 1e-12 else 99.99
        print(f"  MSE={mse:.4f}  PSNR={psnr:.2f} dB")

        print("\n--- SSIM (except YOK, ham hata) ---")
        try:
            if isinstance(recon_luma, np.ndarray) and recon_luma.ndim == 3:
                ssim_val = float(_ssim(
                    mse_ref.astype(np.float64), recon_luma.astype(np.float64),
                    data_range=255.0, channel_axis=-1
                ))
            else:
                ssim_val = ssim_fn(
                    mse_ref.astype(np.float64), recon_luma.astype(np.float64),
                    data_range=255.0
                )
            print(f"  SSIM (ham) = {ssim_val:.6f}")
        except Exception as e:
            print(f"  TAM HATA: {type(e).__name__}: {e}")
            traceback.print_exc()

        # GUI yolunu da çalıştır (except yutar → 0.0 beklenir)
        app._process_apply_ui(result, snap)
        print(f"  GUI _last_ssim (except yutarsa 0.000) = {getattr(app, '_last_ssim', None)}")
        print(f"  GUI _last_psnr = {getattr(app, '_last_psnr', None)}")
    finally:
        app.destroy()


def main() -> None:
    rgb = ensure_tiff(TIFF_PATH, rgba=False)
    rgba = ensure_tiff(TIFF_RGBA_PATH, rgba=True)
    inspect_file(rgb)
    inspect_file(rgba)
    run_jpeg_ssim_probe(rgb)
    run_jpeg_ssim_probe(rgba)


if __name__ == "__main__":
    main()

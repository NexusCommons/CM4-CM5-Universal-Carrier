#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Capture README / docs snapshots from the built 3D configurator.

Uses the same control presets and camera views as the interactive viewer, so screenshots
stay consistent with ``viewer.json``.  Requires Playwright with a Chromium build
(``pip install playwright`` and ``playwright install chromium``).
"""
from __future__ import annotations

import argparse
import glob
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_HTML = ROOT / "docs" / "index.html"
DEFAULT_IMAGES = ROOT / "docs" / "images"
VIEWPORT = {"width": 1680, "height": 1050}

SHOTS = [
    dict(name="viewer-hero.jpg", preset="pi_cm5", view="iso", explode="0", zoom=0,
         note="Default Pi CM5 baseline with the carrier, module overlay and sidebar controls."),
    dict(name="radxa-cm5-j3-lift.jpg", preset="radxa_cm5_j3", view="iso", explode="70", zoom=0,
         note="Radxa CM5 with optional J3 socket and USB 3.0 port, module overlay lifted 70%."),
    dict(name="viewer-keepout-plan.jpg", preset="keepout_plan", view="top", explode="0", zoom=0,
         note="Keepout plan preset: module outline (cyan), antenna candidate (amber), J3 site (red)."),
    dict(name="viewer-io-edge.jpg", preset="radxa_cm5_j3", view="io", explode="0", zoom=3,
         note="I/O edge with HDMI 0, Gigabit Ethernet, USB 2.0 host, optional J3 USB 3.0 and 12 V input."),
    dict(name="viewer-bottom.jpg", preset="pi_cm5", view="bottom", explode="0", zoom=0,
         note="Carrier underside concept: no copper routing is implied."),
]


def find_chromium_executable():
    for pattern in (
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "ms-playwright", "chromium-*", "chrome-win64", "chrome.exe"),
        os.path.join(os.path.expanduser("~"), ".cache", "ms-playwright", "chromium-*", "chrome-linux*", "chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ):
        hits = sorted(glob.glob(pattern), reverse=True)
        if hits:
            return hits[0]
    return None


def launch_chromium(pw):
    args = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"]
    try:
        return pw.chromium.launch(headless=True, args=args)
    except Exception as exc:
        exe = find_chromium_executable()
        if not exe:
            raise exc
        return pw.chromium.launch(headless=True, args=args, executable_path=exe)


def main():
    ap = argparse.ArgumentParser(description="Capture CM4 / CM5 carrier viewer snapshots")
    ap.add_argument("--html", default=str(DEFAULT_HTML), help="built viewer HTML")
    ap.add_argument("--images-dir", default=str(DEFAULT_IMAGES), help="output image directory")
    ap.add_argument("--only", default="", help="optional comma-separated snapshot names")
    args = ap.parse_args()

    from playwright.sync_api import sync_playwright

    html = Path(args.html).resolve()
    out_dir = Path(args.images_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    only = {s.strip() for s in args.only.split(",") if s.strip()}
    url = html.as_uri()

    errors = []
    with sync_playwright() as pw:
        browser = launch_chromium(pw)
        for shot in SHOTS:
            stem = Path(shot["name"]).stem
            if only and shot["name"] not in only and stem not in only:
                continue
            context = browser.new_context(viewport=VIEWPORT, device_scale_factor=1)
            page = context.new_page()
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            page.goto(url, wait_until="load")
            page.wait_for_function("window.FortneyViewer && window.FortneyViewer.state")
            page.wait_for_timeout(1200)  # embedded PNG textures decode asynchronously
            page.locator(f'.preset-btn[data-preset="{shot["preset"]}"]').click()
            page.wait_for_timeout(150)
            page.evaluate(
                """(v) => {
                  const range = document.getElementById('explodeRange');
                  if (range) { range.value = v; range.dispatchEvent(new Event('input', { bubbles: true })); }
                  const inp = document.getElementById('explodeRange');
                  if (inp && v === '0') { inp.dispatchEvent(new Event('change', { bubbles: true })); }
                }""",
                shot["explode"],
            )
            page.locator(f'.vbtn[data-view="{shot["view"]}"]').click()
            page.wait_for_timeout(350)
            if shot["zoom"]:
                page.evaluate(
                    """(steps) => {
                      const c = document.getElementById('canvas');
                      for (let i = 0; i < steps; i++) {
                        c.dispatchEvent(new WheelEvent('wheel', {
                          deltaY: -180, bubbles: true, cancelable: true,
                          clientX: c.getBoundingClientRect().left + c.clientWidth * 0.5,
                          clientY: c.getBoundingClientRect().top + c.clientHeight * 0.55
                        }));
                      }
                    }""",
                    shot["zoom"],
                )
                page.wait_for_timeout(500)
            err = page.locator("#err").inner_text().strip()
            if err:
                errors.append(f"{shot['name']}: {err}")
            state = page.evaluate("window.FortneyViewer.state()")
            if state.get("selection"):
                page.evaluate("window.FortneyViewer.setView('%s')" % shot["view"])
            page.wait_for_timeout(350)
            out = out_dir / shot["name"]
            page.screenshot(path=str(out), type="jpeg", quality=88)
            print("wrote", out.relative_to(ROOT), f"{VIEWPORT['width']}x{VIEWPORT['height']}",
                  f"preset={shot['preset']} view={shot['view']} explode={state.get('explode')}")
            context.close()
        browser.close()

    if errors:
        raise SystemExit("viewer errors during snapshots:\n  " + "\n  ".join(errors))


if __name__ == "__main__":
    main()

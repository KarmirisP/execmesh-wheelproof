#!/usr/bin/env python3
"""
record_demo.py — Automated video recorder for the ExecMesh × WheelProof demo.

Uses Playwright to drive a real browser through the full demo flow,
recording the session as a video file you can add voiceover/music to later.

Prerequisites:
    pip install playwright
    playwright install chromium

Usage:
    # Start backend + frontend first, then:
    python record_demo.py

    # Custom URLs and output:
    python record_demo.py --frontend http://localhost:3000 --output demo_video --width 1920 --height 1080

Output:
    demo_video/demo.webm  (raw recording)
    demo_video/screenshots/*.png  (key-frame screenshots for pitch deck)
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, Page


def wait_for_idle(page: Page, ms: int = 1500):
    """Wait for network + animations to settle."""
    page.wait_for_load_state("networkidle", timeout=15000)
    page.wait_for_timeout(ms)


def screenshot(page: Page, outdir: Path, name: str):
    """Save a timestamped screenshot."""
    path = outdir / f"{name}.png"
    page.screenshot(path=str(path), full_page=True)
    print(f"    📸 {path.name}")


def click_tab(page: Page, tab_text: str):
    """Click a tab button by its visible text."""
    buttons = page.locator("button")
    for i in range(buttons.count()):
        btn = buttons.nth(i)
        if tab_text.lower() in (btn.inner_text() or "").lower():
            btn.click()
            page.wait_for_timeout(600)
            return
    print(f"    ⚠ Tab '{tab_text}' not found")


def click_action_button(page: Page):
    """Click the main action button (Generate & Verify / Run N Trials)."""
    buttons = page.locator("button")
    for i in range(buttons.count()):
        btn = buttons.nth(i)
        text = (btn.inner_text() or "").lower()
        if any(kw in text for kw in ["generate", "run", "verify"]):
            if "tab" not in text and btn.is_enabled():
                btn.click()
                return True
    return False


def wait_for_results(page: Page, timeout_sec: int = 30):
    """Wait until 'Running...' disappears from any button."""
    start = time.time()
    while time.time() - start < timeout_sec:
        buttons = page.locator("button")
        any_running = False
        for i in range(buttons.count()):
            if "running" in (buttons.nth(i).inner_text() or "").lower():
                any_running = True
                break
        if not any_running:
            page.wait_for_timeout(1200)  # let animations finish
            return True
        page.wait_for_timeout(300)
    return False


def set_digit_scale(page: Page, value: int):
    """Set the digit scale input."""
    inputs = page.locator("input[type='number']")
    if inputs.count() > 0:
        inp = inputs.first
        inp.fill("")
        inp.type(str(value), delay=80)
        page.wait_for_timeout(300)


def record_demo(
    frontend_url: str = "http://localhost:3000",
    output_dir: str = "demo_video",
    width: int = 1440,
    height: int = 900,
    slow_mo: int = 60,
):
    outdir = Path(output_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    shots = outdir / "screenshots"
    shots.mkdir(exist_ok=True)

    print("=" * 60)
    print(" ExecMesh × WheelProof — Demo Video Recorder")
    print("=" * 60)
    print(f"  Frontend: {frontend_url}")
    print(f"  Output:   {outdir}/")
    print(f"  Size:     {width}×{height}")
    print()

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--disable-gpu", "--no-sandbox"],
        )

        context = browser.new_context(
            viewport={"width": width, "height": height},
            record_video_dir=str(outdir),
            record_video_size={"width": width, "height": height},
            color_scheme="dark",
        )

        page = context.new_page()

        # ── SCENE 1: Landing / Full Stack Tab ──
        print("[1/5] Opening demo...")
        page.goto(frontend_url, wait_until="networkidle", timeout=20000)
        page.wait_for_timeout(2000)
        screenshot(page, shots, "01_landing")

        # ── SCENE 2: Full Stack Generation ──
        print("[2/5] Full Stack tab — Generate & Verify...")
        click_tab(page, "Full Stack")
        page.wait_for_timeout(800)
        set_digit_scale(page, 10)
        page.wait_for_timeout(500)
        screenshot(page, shots, "02_fullstack_before")

        click_action_button(page)
        page.wait_for_timeout(1000)
        screenshot(page, shots, "03_fullstack_pipeline")

        wait_for_results(page, timeout_sec=30)
        page.wait_for_timeout(2000)
        # Scroll to show full results
        page.evaluate("window.scrollTo({top: 300, behavior: 'smooth'})")
        page.wait_for_timeout(1500)
        screenshot(page, shots, "04_fullstack_results")

        page.evaluate("window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'})")
        page.wait_for_timeout(1500)
        screenshot(page, shots, "05_fullstack_proof")

        # ── SCENE 3: BN Curve (Python) Tab ──
        print("[3/5] BN Curve tab — Python comparison...")
        page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
        page.wait_for_timeout(800)
        click_tab(page, "BN Curve")
        page.wait_for_timeout(800)

        click_action_button(page)
        wait_for_results(page, timeout_sec=30)
        page.wait_for_timeout(1500)
        screenshot(page, shots, "06_bn_results")

        page.evaluate("window.scrollTo({top: 400, behavior: 'smooth'})")
        page.wait_for_timeout(1500)
        screenshot(page, shots, "07_bn_parameters")

        page.evaluate("window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'})")
        page.wait_for_timeout(1500)
        screenshot(page, shots, "08_bn_verification")

        # ── SCENE 4: Statistical Benchmark ──
        print("[4/5] Statistical Benchmark tab — 10 trials...")
        page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
        page.wait_for_timeout(800)
        click_tab(page, "Statistical Benchmark")
        page.wait_for_timeout(800)

        click_action_button(page)
        wait_for_results(page, timeout_sec=60)
        page.wait_for_timeout(2000)
        screenshot(page, shots, "09_benchmark_tiles")

        page.evaluate("window.scrollTo({top: 300, behavior: 'smooth'})")
        page.wait_for_timeout(1500)
        screenshot(page, shots, "10_benchmark_chart")

        page.evaluate("window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'})")
        page.wait_for_timeout(1500)
        screenshot(page, shots, "11_benchmark_stats")

        # ── SCENE 5: Prime Triplets ──
        print("[5/5] Prime Triplets tab — the dramatic one...")
        page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
        page.wait_for_timeout(800)
        click_tab(page, "Prime Triplets")
        page.wait_for_timeout(800)

        click_action_button(page)
        wait_for_results(page, timeout_sec=30)
        page.wait_for_timeout(2000)
        screenshot(page, shots, "12_triplets_speedup")

        page.evaluate("window.scrollTo({top: document.body.scrollHeight, behavior: 'smooth'})")
        page.wait_for_timeout(1500)
        screenshot(page, shots, "13_triplets_found")

        # ── Hold final frame ──
        page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
        page.wait_for_timeout(3000)
        screenshot(page, shots, "14_final")

        # ── Close and save video ──
        page.close()
        context.close()
        browser.close()

    # Find the recorded video file
    video_files = list(outdir.glob("*.webm"))
    if video_files:
        # Rename to clean name
        final = outdir / "demo.webm"
        video_files[0].rename(final)
        print(f"\n{'='*60}")
        print(f" ✅ Video saved: {final}")
        print(f" 📸 Screenshots: {shots}/")
        print(f"{'='*60}")
        print(f"\nTo convert to MP4 (if ffmpeg installed):")
        print(f"  ffmpeg -i {final} -c:v libx264 -crf 18 -preset slow {outdir}/demo.mp4")
        print(f"\nTo add audio track later:")
        print(f"  ffmpeg -i {outdir}/demo.mp4 -i voiceover.mp3 -c:v copy -c:a aac -shortest {outdir}/final.mp4")
    else:
        print("\n⚠ No video file found. Check Playwright installation.")

    print("\nDone.")


def main():
    parser = argparse.ArgumentParser(
        description="Record ExecMesh × WheelProof demo video",
    )
    parser.add_argument("--frontend", default="http://localhost:3000", help="Frontend URL")
    parser.add_argument("--output", default="demo_video", help="Output directory")
    parser.add_argument("--width", type=int, default=1440, help="Video width")
    parser.add_argument("--height", type=int, default=900, help="Video height")
    parser.add_argument("--slow-mo", type=int, default=60, help="Slow-motion delay ms")
    args = parser.parse_args()

    record_demo(
        frontend_url=args.frontend,
        output_dir=args.output,
        width=args.width,
        height=args.height,
        slow_mo=args.slow_mo,
    )


if __name__ == "__main__":
    main()

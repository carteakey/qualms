"""Screenshot capture utilities for running and capturing output.py windows."""

import logging
import subprocess
import sys
import time
from pathlib import Path

log = logging.getLogger(__name__)


def _screenshot_pil(screenshot_path: Path) -> bool:
    """Capture screenshot using PIL ImageGrab (no system deps needed)."""
    try:
        from PIL import ImageGrab
        img = ImageGrab.grab()
        img.save(str(screenshot_path))
        return True
    except Exception:
        return False


def _screenshot_xdotool(pid: int, screenshot_path: Path) -> bool:
    """Capture a specific window screenshot using xdotool + ImageMagick import."""
    try:
        result = subprocess.run(
            ["xdotool", "search", "--pid", str(pid)],
            capture_output=True, text=True, timeout=3,
        )
        window_ids = result.stdout.strip().split("\n")
        if window_ids and window_ids[0]:
            subprocess.run(
                ["import", "-window", window_ids[-1], str(screenshot_path)],
                timeout=5,
            )
            return screenshot_path.exists()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return False


def _screenshot_scrot(screenshot_path: Path) -> bool:
    """Capture focused window using scrot."""
    try:
        subprocess.run(
            ["scrot", "-u", str(screenshot_path)],
            timeout=5,
        )
        return screenshot_path.exists()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def capture_output_screenshot(
    code_path: Path,
    screenshot_path: Path,
    display_seconds: float = 5.0,
) -> bool:
    """Run an output.py file, wait, then capture a screenshot.

    Tries multiple capture strategies in order:
      1. xdotool + ImageMagick import (window-specific)
      2. scrot (focused window)
      3. PIL ImageGrab (Python-only, no system deps)

    Also checks for runtime errors and saves them to runtime_error.txt.
    """
    log.info("Running %s for %.0fs to capture screenshot…", code_path, display_seconds)

    proc = subprocess.Popen(
        [sys.executable, str(code_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    # Check if process crashes quickly (before display timeout)
    try:
        proc.wait(timeout=min(2.0, display_seconds))
        # Process exited already — likely a crash
        stderr_output = proc.stderr.read().decode(errors="replace") if proc.stderr else ""
        if proc.returncode != 0:
            error_path = code_path.parent / "runtime_error.txt"
            error_path.write_text(f"Exit code: {proc.returncode}\n\n{stderr_output}")
            log.error(
                "❌ %s crashed (exit %d): %s",
                code_path.name,
                proc.returncode,
                stderr_output.strip().split("\n")[-1] if stderr_output.strip() else "unknown error",
            )
            return False
        # Exited cleanly (maybe a non-GUI script)
        log.info("Process exited cleanly (exit 0) before display timeout.")
        return False
    except subprocess.TimeoutExpired:
        pass  # Still running — good, it's a GUI app

    # Wait remaining display time
    remaining = display_seconds - 2.0
    if remaining > 0:
        time.sleep(remaining)

    # Try capture strategies in order of reliability
    captured = False

    if not captured:
        captured = _screenshot_xdotool(proc.pid, screenshot_path)
        if captured:
            log.info("Screenshot saved (xdotool): %s", screenshot_path)

    if not captured:
        captured = _screenshot_scrot(screenshot_path)
        if captured:
            log.info("Screenshot saved (scrot): %s", screenshot_path)

    if not captured:
        captured = _screenshot_pil(screenshot_path)
        if captured:
            log.info("Screenshot saved (PIL): %s", screenshot_path)

    if not captured:
        log.warning(
            "Screenshot capture failed. Install one of: Pillow, xdotool+imagemagick, or scrot."
        )

    # Kill the window
    try:
        proc.terminate()
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()

    # Capture any stderr even if the process was running
    stderr_output = proc.stderr.read().decode(errors="replace") if proc.stderr else ""
    if stderr_output.strip():
        error_path = code_path.parent / "runtime_error.txt"
        error_path.write_text(f"Exit code: {proc.returncode}\n\n{stderr_output}")
        if proc.returncode != 0:
            log.warning("⚠️  %s had errors (exit %d)", code_path.name, proc.returncode)
        else:
            log.info("Process had stderr output (saved to runtime_error.txt)")

    return captured


def run_outputs(run_dir: Path, display_seconds: float = 5.0) -> None:
    """Find and run all output.py files in a run directory, capturing screenshots."""
    crashed = []
    for model_dir in sorted(run_dir.iterdir()):
        if not model_dir.is_dir():
            continue
        code_path = model_dir / "output.py"
        if code_path.exists():
            screenshot_path = model_dir / "screenshot.png"
            capture_output_screenshot(code_path, screenshot_path, display_seconds)
            if (model_dir / "runtime_error.txt").exists():
                crashed.append(model_dir.name)

    if crashed:
        log.warning(
            "⚠️  Runtime errors in: %s (see runtime_error.txt in each dir)",
            ", ".join(crashed),
        )

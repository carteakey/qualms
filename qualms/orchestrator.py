"""Orchestrate llama-server processes — start, health-check, stop."""

import logging
import os
import signal
import subprocess
import time
from typing import Optional

import requests

from .config import ModelConfig

log = logging.getLogger(__name__)


def _build_server_cmd(config: ModelConfig) -> list[str]:
    """Build the llama-server command line from a ModelConfig."""
    cmd: list[str] = []

    # Optional taskset prefix
    if config.taskset_cpus:
        cmd.extend(["taskset", "-c", config.taskset_cpus])

    cmd.append(config.server_binary)
    cmd.extend(["-m", config.model_path])
    cmd.extend(["--alias", config.alias])
    cmd.extend(["--host", config.host])
    cmd.extend(["--port", str(config.port)])
    cmd.extend(["--api-key", config.api_key])

    # Extra flags
    for key, value in config.server_args.items():
        flag = f"--{key}" if len(key) > 1 else f"-{key}"
        if isinstance(value, bool):
            if value:
                cmd.append(flag)
        else:
            cmd.extend([flag, str(value)])

    return cmd


def is_server_ready(port: int, host: str = "127.0.0.1") -> bool:
    """Check if the llama-server /health endpoint returns OK."""
    try:
        r = requests.get(f"http://{host}:{port}/health", timeout=3)
        return r.status_code == 200
    except (requests.ConnectionError, requests.Timeout):
        return False


def wait_for_server(
    port: int,
    host: str = "127.0.0.1",
    timeout: float = 300,
    poll_interval: float = 3.0,
) -> bool:
    """Block until the server's /health endpoint returns 200 or timeout."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if is_server_ready(port, host):
            return True
        time.sleep(poll_interval)
    return False


def start_server(
    config: ModelConfig,
    timeout: float = 300,
    log_file: Optional[str] = None,
    retries: int = 2,
) -> subprocess.Popen:
    """Launch llama-server and wait for it to become healthy.

    Retries up to *retries* times if the server fails to become ready.
    Returns the Popen object.  Raises RuntimeError if all attempts fail.
    """
    cmd = _build_server_cmd(config)
    env = {**os.environ, **config.env}

    for attempt in range(1, retries + 1):
        log.info(
            "Starting server (attempt %d/%d): %s", attempt, retries, " ".join(cmd)
        )

        log_fh = open(log_file, "w") if log_file else subprocess.DEVNULL
        proc = subprocess.Popen(
            cmd,
            env=env,
            stdout=log_fh,
            stderr=subprocess.STDOUT,
            preexec_fn=os.setsid,  # own process group for clean shutdown
        )

        if wait_for_server(config.port, timeout=timeout):
            log.info("Server %s is ready on port %d", config.name, config.port)
            return proc

        log.warning(
            "Server for %s did not become ready within %ds (attempt %d/%d)",
            config.name, timeout, attempt, retries,
        )
        stop_server(proc)

        if attempt < retries:
            backoff = 5.0 * attempt
            log.info("Waiting %.0fs before retry …", backoff)
            time.sleep(backoff)

    raise RuntimeError(
        f"Server for {config.name} failed to start after {retries} attempt(s)"
    )


def stop_server(proc: subprocess.Popen, timeout: float = 10) -> None:
    """Gracefully stop a llama-server process."""
    if proc.poll() is not None:
        return  # already exited

    log.info("Stopping server (pid=%d)…", proc.pid)
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        proc.wait(timeout=timeout)
    except (subprocess.TimeoutExpired, ProcessLookupError):
        log.warning("Server did not exit gracefully, sending SIGKILL…")
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            proc.wait(timeout=5)
        except Exception:
            pass
    log.info("Server stopped.")

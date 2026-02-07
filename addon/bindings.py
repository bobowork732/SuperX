"""Thin Python API that can be backed by ctypes/pybind11 native bindings."""

from __future__ import annotations

import json
import pathlib
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class _Job:
    config: dict
    progress: float = 0.0
    canceled: bool = False
    done: bool = False
    lock: threading.Lock = field(default_factory=threading.Lock)


_JOBS: dict[str, _Job] = {}


def set_device(device: str, backend: str) -> dict:
    chosen = device
    if device == "GPU" and backend not in {"CUDA", "OPTIX", "VULKAN", "METAL"}:
        chosen = "CPU"
    return {"device": chosen, "backend": backend}


def export_scene_bundle(filepath: str, scene_data: dict | None = None) -> str:
    path = pathlib.Path(filepath)
    payload = scene_data or {"schema": "superx.scene.v0.2", "objects": [], "lights": [], "materials": []}
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return str(path)


def start_render(scene: dict, frame: int, config: dict) -> str:
    job_id = str(uuid.uuid4())
    job = _Job(config={"frame": frame, "scene": scene, **config})
    _JOBS[job_id] = job

    def _run():
        for step in range(1, 101):
            time.sleep(0.01)
            with job.lock:
                if job.canceled:
                    job.done = True
                    return
                job.progress = step / 100.0
        with job.lock:
            job.done = True

    threading.Thread(target=_run, daemon=True).start()
    return job_id


def update_progress(job_id: str, callback: Callable[[float, bool], None]) -> None:
    job = _JOBS[job_id]
    with job.lock:
        callback(job.progress, job.done)


def cancel_render(job_id: str) -> bool:
    job = _JOBS.get(job_id)
    if not job:
        return False
    with job.lock:
        job.canceled = True
    return True

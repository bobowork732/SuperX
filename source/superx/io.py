from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse
import re

from .core import Material, MeshObject, Scene, Transform


class AssetLoader:
    """Load geometry + materials for SuperX scenes."""

    def load_obj(self, path: str | Path) -> MeshObject:
        src = Path(path)
        vertices: list[tuple[float, float, float]] = []
        indices: list[tuple[int, int, int]] = []
        material = self._auto_material(src)

        for raw in src.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line.startswith("v "):
                _, x, y, z = line.split()[:4]
                vertices.append((float(x), float(y), float(z)))
            elif line.startswith("f "):
                face_tokens = line.split()[1:]
                face_indices = [self._parse_face_index(token, src) for token in face_tokens]
                if len(face_indices) < 3:
                    continue
                i0 = face_indices[0]
                for idx in range(1, len(face_indices) - 1):
                    indices.append((i0, face_indices[idx], face_indices[idx + 1]))
            elif line.startswith("mtllib "):
                mtl_name = line.split(maxsplit=1)[1]
                parsed = self._load_mtl(src.parent / mtl_name)
                if parsed is not None:
                    material = parsed

        return MeshObject(
            name=src.stem,
            vertices=vertices,
            indices=indices,
            transform=Transform(),
            material=material,
        )

    def _parse_face_index(self, token: str, src: Path) -> int:
        head = token.split("/")[0].strip()
        if not head:
            raise ValueError(f"Malformed OBJ face token '{token}' in {src}")
        try:
            index = int(head)
        except ValueError as exc:
            raise ValueError(f"Malformed OBJ face token '{token}' in {src}") from exc
        if index == 0:
            raise ValueError(f"OBJ face index 0 is invalid in {src}")
        if index < 0:
            raise ValueError(f"Negative OBJ face indices are not supported in {src}: '{token}'")
        return index - 1

    def load_fbx_animation(self, path: str | Path) -> dict:
        """Mock text-based FBX metadata parser for extracting simple frame count hints."""
        src = Path(path)
        if src.suffix.lower() != ".fbx":
            raise ValueError("FBX animation file expected")
        if not src.exists():
            raise FileNotFoundError(f"FBX file not found: {src}")

        raw_bytes = src.read_bytes()
        text = raw_bytes.decode("utf-8", errors="ignore")

        frame_count = 120
        maybe_frames = re.search(r"FrameCount\s*[:=]\s*(\d+)", text)
        if maybe_frames:
            frame_count = int(maybe_frames.group(1))

        return {
            "clip_name": src.stem,
            "frame_count": frame_count,
            "fps": 24,
            "source": str(src),
            "parser": "mock-text",
        }

    def _auto_material(self, geometry_path: Path) -> Material:
        texture_candidates = [
            geometry_path.with_suffix(ext)
            for ext in (".png", ".jpg", ".jpeg", ".tga", ".exr")
        ]
        texture = next((str(p) for p in texture_candidates if p.exists()), None)
        return Material(name=f"{geometry_path.stem}_material", texture_path=texture)

    def _load_mtl(self, mtl_path: Path) -> Material | None:
        if not mtl_path.exists():
            return None

        name = mtl_path.stem
        albedo = (1.0, 1.0, 1.0)
        texture: str | None = None
        for raw in mtl_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.strip()
            if line.startswith("newmtl "):
                name = line.split(maxsplit=1)[1]
            elif line.startswith("Kd "):
                _, r, g, b = line.split()[:4]
                albedo = (float(r), float(g), float(b))
            elif line.startswith("map_Kd "):
                texture = str((mtl_path.parent / line.split(maxsplit=1)[1]).resolve())

        return Material(name=name, albedo=albedo, texture_path=texture)


@dataclass
class TBASBridge:
    endpoint: str = "ws://localhost:7100/live"

    def connect_local(self, strict_local: bool = True) -> str:
        """Validate and establish a local-only TBAS connection descriptor."""
        parsed = urlparse(self.endpoint)
        host = parsed.hostname or ""

        if strict_local and host not in {"localhost", "127.0.0.1", "::1"}:
            raise ValueError(
                f"TBAS local connection requires localhost/loopback endpoint, got: {self.endpoint}"
            )

        return f"Connected SuperX local live link to TBAS at {self.endpoint}"

    def connect_live(self) -> str:
        return self.connect_local(strict_local=True)

    def push_scene(self, scene: Scene) -> str:
        return f"Pushed scene '{scene.name}' ({len(scene.objects)} objects) to TBAS"

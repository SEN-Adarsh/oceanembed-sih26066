"""Runtime configuration for the artifact-backed API."""

from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    root_dir: Path
    training_dir: Path
    results_dir: Path
    checkpoint_dir: Path
    operational_dir: Path
    model_version: str = "OceanEmbedHybrid"
    preprocessing_version: str = "training-stats-v1"

    @classmethod
    def from_env(cls, root: str | Path | None = None) -> "Settings":
        configured_root = root or os.getenv("OCEANEMBED_ROOT")
        if configured_root:
            root_dir = Path(configured_root).resolve()
        else:
            root_dir = Path.cwd().resolve()
            for candidate in (root_dir, *root_dir.parents):
                if (candidate / "Datasets" / "training" / "stats.json").exists():
                    root_dir = candidate
                    break
        return cls(
            root_dir=root_dir,
            training_dir=Path(os.getenv("OCEANEMBED_TRAINING_DIR", root_dir / "Datasets" / "training")),
            results_dir=Path(os.getenv("OCEANEMBED_RESULTS_DIR", root_dir / "results")),
            checkpoint_dir=Path(os.getenv("OCEANEMBED_CHECKPOINT_DIR", root_dir / "checkpoints")),
            operational_dir=Path(os.getenv("OCEANEMBED_OPERATIONAL_DIR", root_dir / "results" / "operational")),
        )

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Context:
    outdir: Path
    mode: str = "full"                      # "full" or "quick"
    ensemble_seeds: tuple[int, ...] = tuple(range(101, 121))   # 20 replication seeds
    artifacts: dict = field(default_factory=dict)              # data handed to the figure module

    @property
    def quick(self) -> bool:
        return self.mode == "quick"

    def path(self, *parts: str) -> Path:
        p = self.outdir.joinpath(*parts)
        p.parent.mkdir(parents=True, exist_ok=True)
        return p

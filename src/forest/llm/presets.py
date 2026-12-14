"""The three preset models (spec 5.3, design notes section 1).

File names, sizes and SHA-256 values are pinned here: a download is only
accepted if it matches exactly, and a file is only loaded if its hash still
matches (decision 7 and 8 in the design notes).
"""

from __future__ import annotations

from dataclasses import dataclass
from ..i18n import tr_noop


@dataclass(frozen=True)
class Preset:
    key: str
    label: str
    note: str
    repo: str
    filename: str
    size: int
    sha256: str
    ctx: int

    @property
    def url(self) -> str:
        return f"https://huggingface.co/{self.repo}/resolve/main/{self.filename}"


PRESETS: tuple[Preset, ...] = (
    Preset("gemma-4-12b", "Gemma 4 12B QAT", tr_noop("默认。回答质量最好，8 GB 显存比较紧"),
           "unsloth/gemma-4-12B-it-qat-GGUF", "gemma-4-12B-it-qat-UD-Q4_K_XL.gguf",
           6716356800, "90fd44e29e0d7cffeb0fd00dc73cfdab9ed0b0e95306ecf7821ea634c940c370", 8192),
    Preset("gemma-4-e4b", "Gemma 4 E4B QAT", tr_noop("快速模式，上下文更长"),
           "unsloth/gemma-4-E4B-it-qat-GGUF", "gemma-4-E4B-it-qat-UD-Q4_K_XL.gguf",
           4215695776, "df0fd4ee07072c607c29a0a1cb4f98918426cca12f45a2776bdd6ee6d09a4de3", 32768),
    Preset("qwen3.5-9b", "Qwen3.5-9B", tr_noop("中文备用"),
           "unsloth/Qwen3.5-9B-GGUF", "Qwen3.5-9B-Q4_K_M.gguf",
           5680522464, "03b74727a860a56338e042c4420bb3f04b2fec5734175f4cb9fa853daf52b7e8", 8192),
)
DEFAULT_PRESET = PRESETS[0].key

# Only the discrete GPU is offered (decision 15); ROCm is the default.
BACKENDS: tuple[str, ...] = ("ROCm0", "Vulkan0")
DEFAULT_BACKEND = "ROCm0"
# llama-server's --device value for "no GPU".  Not a choice in the settings:
# forest falls back to it on its own when the GPU cannot start.
CPU_BACKEND = "none"


def by_key(key: str) -> Preset | None:
    return next((p for p in PRESETS if p.key == key), None)


def by_filename(name: str) -> Preset | None:
    return next((p for p in PRESETS if p.filename == name), None)

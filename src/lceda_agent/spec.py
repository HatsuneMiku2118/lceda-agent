from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

LCSC_RE = re.compile(r"^C\d+$")


@dataclass
class Spec:
    project_name: str
    layers: int
    outline: dict = field(default_factory=dict)
    components: list = field(default_factory=list)
    nets: list = field(default_factory=list)
    assertions: dict = field(default_factory=dict)
    source: str = ""


def load(path):
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    data = json.loads(text) if p.suffix.lower() == ".json" else yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError("spec 顶层必须是对象")
    return Spec(
        project_name=str(data.get("project_name") or ""),
        layers=int(data.get("layers") or 0),
        outline=dict(data.get("board_outline_mm") or {}),
        components=list(data.get("components") or []),
        nets=list(data.get("nets") or []),
        assertions=dict(data.get("assertions") or {}),
        source=str(p.resolve()),
    )


def validate(spec):
    problems = []
    if not spec.project_name:
        problems.append("project_name 不能为空")
    if spec.layers not in (2, 4, 6):
        problems.append(f"layers 必须是 2/4/6，当前 {spec.layers}")
    for key in ("width", "height"):
        value = spec.outline.get(key)
        if not isinstance(value, (int, float)) or value <= 0:
            problems.append(f"board_outline_mm.{key} 必须是正数")
    tolerance = spec.outline.get("tolerance")
    if tolerance is not None and (not isinstance(tolerance, (int, float)) or tolerance < 0):
        problems.append("board_outline_mm.tolerance 必须是非负数")
    if not spec.components:
        problems.append("components 不能为空")
    refs = set()
    for index, comp in enumerate(spec.components):
        ref = str(comp.get("ref") or "")
        if not ref:
            problems.append(f"components[{index}].ref 不能为空")
        elif ref in refs:
            problems.append(f"重复 ref: {ref}")
        refs.add(ref)
        if not comp.get("part"):
            problems.append(f"{ref or index}: part 不能为空")
        if not comp.get("footprint"):
            problems.append(f"{ref or index}: footprint 不能为空")
        qty = comp.get("qty", 1)
        if not isinstance(qty, int) or qty < 1:
            problems.append(f"{ref or index}: qty 必须 >= 1")
        lcsc = comp.get("lcsc")
        if lcsc and not LCSC_RE.match(str(lcsc)):
            problems.append(f"{ref or index}: lcsc 必须是 C 加数字")
    names = set()
    for index, net in enumerate(spec.nets):
        name = str(net.get("name") or "")
        if not name:
            problems.append(f"nets[{index}].name 不能为空")
        elif name in names:
            problems.append(f"重复网络: {name}")
        names.add(name)
        if not net.get("pins"):
            problems.append(f"net {name or index}: pins 不能为空")
    return problems

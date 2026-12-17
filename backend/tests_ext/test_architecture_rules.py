"""Test kiến trúc (audit 12/2026, Phase 3/5 — docs/architecture/module-dependencies.md mục 3):
chặn việc services/*.py quay lại import thẳng từ app/ hoặc backend/src/ thay vì đi qua
adapters/legacy_eta.py — đúng vi phạm đã dọn ở Phase 3.1 (F-01/F-02). Test này không kiểm tra
hành vi, chỉ kiểm tra QUY TẮC import tĩnh (đọc AST, không chạy code), để quy tắc "chỉ adapters/
được import app/src" không bị vi phạm lại trong tương lai mà không ai để ý."""

import ast
import pathlib

import pytest

# Các gốc module/tên mà services/*.py KHÔNG được import trực tiếp (chỉ adapters/legacy_eta.py
# được phép) — khớp danh sách đã audit: app/ (toàn bộ), và các module nằm trong backend/src/ mà
# services/ từng import thẳng (osm, delay_risk_detector, trip_tracker).
_FORBIDDEN_ROOTS = ("app", "osm", "delay_risk_detector", "trip_tracker")

_SERVICES_DIR = pathlib.Path(__file__).resolve().parents[1] / "logistics_ext" / "services"


def _root_module(mod: str) -> str:
    return mod.split(".", 1)[0] if mod else ""


def _forbidden_imports(path: pathlib.Path) -> list:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if _root_module(alias.name) in _FORBIDDEN_ROOTS:
                    found.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            # import tương đối (from . import x / from ..foo import y) có level > 0 và module có
            # thể là None — không phải import tuyệt đối từ app/src, luôn bỏ qua.
            if node.level == 0 and _root_module(node.module or "") in _FORBIDDEN_ROOTS:
                found.append(node.module)
    return found


@pytest.mark.parametrize("path", sorted(_SERVICES_DIR.glob("*.py")), ids=lambda p: p.name)
def test_services_only_import_app_or_src_via_adapters(path: pathlib.Path):
    violations = _forbidden_imports(path)
    assert not violations, (
        f"{path.name} import thẳng {violations} — phải đi qua adapters/legacy_eta.py "
        f"(xem docs/migration/phase-01-architecture-audit.md, mục F-01/F-02)"
    )

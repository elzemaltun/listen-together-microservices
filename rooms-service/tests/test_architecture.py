"""Architecture test: reads the imports and fails if one of them points outwards.

Allowed direction: infrastructure -> application -> domain.
"""

import ast
import sys
from pathlib import Path

import pytest

APP = Path(__file__).parent.parent / "app"


def imports_of(layer: str) -> list[str]:
    names = []
    for file in (APP / layer).glob("**/*.py"):
        for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):          # import x
                names += [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):    # from x import y
                names.append(node.module or ".")
    return names


@pytest.mark.parametrize("layer, allowed", [
    ("domain", ("app.domain",)),
    ("application", ("app.domain", "app.application")),
])
def test_layer_imports_only_inner_layers_and_plain_python(layer, allowed):
    imports = imports_of(layer)
    assert imports, f"no imports found in app/{layer}, is the folder name still right?"
    for name in imports:
        plain_python = name.split(".")[0] in sys.stdlib_module_names
        assert plain_python or name.startswith(allowed), f"app/{layer} must not import {name}"

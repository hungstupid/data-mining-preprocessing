"""Inventory imports in Python and notebook code and check the assignment's library policy."""

import ast
from collections import defaultdict
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
METHODS = {
    "numpy", "pandas", "matplotlib", "seaborn", "sklearn", "scipy", "statsmodels",
    "missingno", "imblearn", "nltk", "spacy", "cv2", "PIL", "tensorflow", "torch",
    "tokenizers", "sentence_transformers",
}
RETRIEVAL = {"datasets", "huggingface_hub", "kaggle", "kagglehub"}
TOOLING = {"IPython", "nbformat", "nbclient", "threadpoolctl"}
DIRECT_PACKAGES = (METHODS | RETRIEVAL | {name.lower() for name in TOOLING}) - {
    "sklearn", "imblearn", "cv2", "PIL", "sentence_transformers", "huggingface_hub",
} | {
    "scikit-learn", "imbalanced-learn", "opencv-python", "pillow", "sentence-transformers",
    "huggingface-hub", "jupyterlab", "jupyter-book", "ipykernel", "nbconvert",
}
REMOVED_PACKAGES = {"gensim", "wordcloud", "smart-open", "umap-learn"}
DYNAMIC = {"__import__", "builtins.__import__", "importlib.import_module"}


def dotted_name(node, aliases):
    if isinstance(node, ast.Name):
        return aliases.get(node.id, node.id)
    if isinstance(node, ast.Attribute):
        owner = dotted_name(node.value, aliases)
        return f"{owner}.{node.attr}" if owner else None
    if isinstance(node, ast.Call) and dotted_name(node.func, aliases) in {"getattr", "builtins.getattr"}:
        if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
            owner = dotted_name(node.args[0], aliases)
            return f"{owner}.{node.args[1].value}" if owner else None
    return None


def import_inventory(source, location):
    tree = ast.parse(source, filename=location)
    nodes = list(ast.walk(tree))
    aliases, imports = {}, []
    for node in nodes:
        if isinstance(node, ast.Import):
            for item in node.names:
                root = item.name.split(".")[0]
                aliases[item.asname or root] = item.name if item.asname else root
                imports.append((root, node.lineno))
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            imports.append((node.module.split(".")[0], node.lineno))
            for item in node.names:
                aliases[item.asname or item.name] = f"{node.module}.{item.name}"

    for node in sorted((node for node in nodes if isinstance(node, ast.Assign)), key=lambda node: node.lineno):
        name = dotted_name(node.value, aliases)
        if name in DYNAMIC:
            for target in node.targets:
                if isinstance(target, ast.Name):
                    aliases[target.id] = name
    for node in nodes:
        if isinstance(node, ast.Call) and dotted_name(node.func, aliases) in DYNAMIC:
            argument = node.args[0] if node.args else next(
                (kw.value for kw in node.keywords if kw.arg == "name"), None,
            )
            if not isinstance(argument, ast.Constant) or not isinstance(argument.value, str):
                raise ValueError(f"{location}:{node.lineno}: dynamic import needs a literal module name")
            root = argument.value.split(".")[0]
            if root:
                imports.append((root, node.lineno))
    return imports


def python_sources():
    for folder in ("src", "scripts", "tests"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            yield str(path.relative_to(ROOT)), path.read_text(encoding="utf-8")
    for path in sorted((ROOT / "book").rglob("*.ipynb")):
        cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
        for index, cell in enumerate(cells, 1):
            if cell["cell_type"] == "code":
                yield f"{path.relative_to(ROOT)} cell {index}", "".join(cell["source"])


def check_requirements(violations):
    for filename in ("requirements.txt", "requirements-lock.txt"):
        for line in (ROOT / filename).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            match = re.match(r"[\w.-]+", line)
            if not match:
                violations.append(f"{filename}: unresolved requirement {line}")
                continue
            name = re.sub(r"[-_.]+", "-", match[0]).lower()
            if name in REMOVED_PACKAGES or (filename == "requirements.txt" and name not in DIRECT_PACKAGES):
                violations.append(f"{filename}: unexpected dependency {name}")


def main():
    observed = defaultdict(set)
    violations = []
    local_modules = {"src", "scripts"} | {path.stem for path in (ROOT / "src").glob("*.py")}
    allowed = METHODS | RETRIEVAL | TOOLING | local_modules | sys.stdlib_module_names
    for location, source in python_sources():
        try:
            for module, line in import_inventory(source, location):
                observed[module].add(location)
                if module not in allowed:
                    violations.append(f"{location}:{line}: unexpected import {module}")
        except (SyntaxError, ValueError) as error:
            violations.append(str(error))
    check_requirements(violations)
    for module in sorted(observed.keys() - sys.stdlib_module_names - local_modules):
        files = sorted({location.split(" cell ")[0] for location in observed[module]})
        purpose = "method" if module in METHODS else "data/model retrieval" if module in RETRIEVAL else "tooling"
        print(f"{module} [{purpose}]: {', '.join(files)}")
    if violations:
        raise SystemExit("\n".join(violations))
    print("Library compliance passed for Python sources and all notebook code cells.")


if __name__ == "__main__":
    main()

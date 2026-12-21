"""Audit PyAutoReduce API references in AGENTS.md, skills/, wiki/core/ and scripts/
against the installed package.

Walks every Markdown file in scope and extracts the symbols it cites, in the two forms
PyAutoReduce code uses: dotted names (`autoreduce.maturity`, `autoreduce.noise.rms`) and
names bound by an import (`from autoreduce import TargetSpec`). Each one is resolved
against the installed package, the arguments of calls to them are checked against
`inspect.signature`, and a Markdown report lists the misses with suggested replacements.
`--code` / `--file` run the same checks as the pre-execution code gate.

This is the mechanical half of the `ar_audit_skill_apis` skill. The skill drives
interpretation and curates fixes; this script just produces the raw report.

Usage:

    source activate.sh
    python autoassistant/audit_skill_apis.py --check-install
    python autoassistant/audit_skill_apis.py --scope all   # AGENTS.md + skills + wiki/core/api + wiki/core/stack + scripts
    python autoassistant/audit_skill_apis.py --scope skills
    python autoassistant/audit_skill_apis.py --scope wiki

Report lands at `autoassistant/audit/skill_api_audit_<YYYY-MM-DD>.md` by default.
"""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import difflib
import hashlib
import importlib
import importlib.metadata
import importlib.util
import inspect
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import Iterable, Optional

try:
    import yaml
except ImportError:  # pragma: no cover - yaml ships with the stack (autonerves dep)
    yaml = None

# ---------------------------------------------------------------------------
# API baseline. This file records the public API surface (version + the sorted public
# names) of the PyAutoReduce the skills/wiki were last validated against. The
# session-start check in AGENTS.md (`--check-version`) compares the installed package
# against it, so the agent learns the API has moved *before* a user hits an
# AttributeError on a removed symbol.
# ---------------------------------------------------------------------------
BASELINE_REL_PATH = Path("wiki") / "core" / "api_audit_baseline.json"

# Modules whose public surface we record: the package root plus the documented helper
# modules. Everything else in PyAutoReduce is a pipeline stage and private by convention.
#
# The stack is `autoreduce` alone. PyAutoReduce imports none of autolens, autogalaxy,
# autoarray or autofit, and today it does not depend on autonerves either. Adding any of
# them here would make `--check-version` report `not_installed` for a correct install.
BASELINE_MODULES: tuple[str, ...] = (
    "autoreduce",
    "autoreduce.instruments",
    "autoreduce.maturity",
    "autoreduce.noise.rms",
    "autoreduce.validation",
)
VERSIONED_MODULES: tuple[str, ...] = ("autoreduce",)

# The distribution is `pyautoreduce`; the import package is `autoreduce`. The PyPI name
# `autoreduce` belongs to an unrelated project, whose package imports under the same name.
DISTRIBUTION = "pyautoreduce"
# Names only our `autoreduce` has. A module without them is the unrelated project.
IDENTITY_NAMES: tuple[str, ...] = ("TargetSpec", "reduce_target", "maturity")

INSTALL_READY = 0
INSTALL_NOT_FOUND = 2
INSTALL_IMPORT_FAILED = 3
BASELINE_MISSING = 4

# ---------------------------------------------------------------------------
# Aliases. Standardised in AGENTS.md "Conventions". `autoarray` (alias `aa`) is optional:
# scripts may load a finished product with it, PyAutoReduce never needs it. Its symbols
# are checked when it is installed and skipped, with a notice, when it is not.
# ---------------------------------------------------------------------------
ALIAS_TO_MODULE: dict[str, str] = {
    "aa": "autoarray",
    "autoarray": "autoarray",
    "autoreduce": "autoreduce",
}
OPTIONAL_MODULES: tuple[str, ...] = ("autoarray",)

_ALIASES_SORTED = sorted(ALIAS_TO_MODULE.keys(), key=len, reverse=True)
ALIAS_RE = re.compile(
    r"(?<![A-Za-z0-9_.])(" + "|".join(_ALIASES_SORTED) + r")((?:\.[A-Za-z_]\w*)+)"
)

CODE_FENCE_RE = re.compile(r"^```(\w*)\s*$")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
# The module path of an import statement; its names come from the syntax tree instead.
_IMPORT_LINE_RE = re.compile(r"(?m)(?:^|(?<=;))[ \t]*(?:from|import)[ \t]+[\w.]+")


# ---------------------------------------------------------------------------
# Idiom deny-list — content-vs-version drift the symbol resolver cannot see.
#
# The symbol resolver and the validate_pyauto_code.py gate check names. They cannot see a
# mistake in which every name is fine: installing the wrong distribution, or importing a
# modelling library into a reduction script. This curated list flags those by *shape*.
#
# A file opts out (intentional fixtures, this script's own regex strings) by carrying
# the `pyauto-api-gate: skip` marker — same escape hatch the code gate honours.
# ---------------------------------------------------------------------------
IDIOM_SKIP_MARKER = "pyauto-api-gate: skip"

# Region opt-out, finer than the whole-file marker above: every line from one containing
# `pyauto-api-gate: off` through one containing `pyauto-api-gate: on` (both inclusive) is
# blanked before the symbol, call and idiom scans, keeping line numbers intact. For
# documents that must name removed API on purpose (AGENTS.md's "Wrong:" plotter
# example) while the rest of the file stays audited. In Markdown, put the markers in
# inline HTML comments (`<!-- pyauto-api-gate: off -->`) so they do not render.
GATE_OFF_MARKER = "pyauto-api-gate: off"
GATE_ON_MARKER = "pyauto-api-gate: on"


def mask_gate_off_regions(text: str) -> str:
    """Blank every line inside an off/on region (an unclosed region runs to EOF)."""
    if GATE_OFF_MARKER not in text:
        return text
    out: list[str] = []
    off = False
    for line in text.split("\n"):
        if not off and GATE_OFF_MARKER in line:
            off = True
        if off:
            out.append("")
            if GATE_ON_MARKER in line:
                off = False
            continue
        out.append(line)
    return "\n".join(out)


@dataclass(frozen=True)
class IdiomRule:
    name: str
    regex: re.Pattern
    why_defunct: str
    replacement: str
    citation: str
    # Python source only (a Markdown page may legitimately show downstream modelling).
    python_only: bool = False
    # The rule applies only to a text that also matches this.
    requires: Optional[re.Pattern] = None


@dataclass(frozen=True)
class IdiomHit:
    rule: IdiomRule
    line_no: int
    line: str


# Add an entry whenever a mistake is invisible to the symbol check, i.e. whenever the fix is
# "do this instead", not "rename the symbol".
DENY_LIST: tuple[IdiomRule, ...] = (
    IdiomRule(
        name="pip-install-unrelated-autoreduce",
        # `autoreduce` as a requirement of a pip install: bare, pinned or with extras. A
        # path or URL ending in the name, and `pyautoreduce`, do not match. A line that
        # warns against the command (never / not / unrelated / wrong) is not a hit.
        regex=re.compile(
            r"^(?!.*\b(?:never|not|don't|unrelated|wrong)\b).*"
            r"\bpip3?\s+install\b[^\n`]*?(?<![\w./@+-])autoreduce(?![\w./-])",
            re.IGNORECASE,
        ),
        why_defunct=(
            "the PyPI name `autoreduce` belongs to an unrelated project, so this installs "
            "somebody else's package under the same import name"
        ),
        replacement=(
            "install the `pyautoreduce` distribution from source: pip install "
            '"pyautoreduce @ git+https://github.com/PyAutoLabs/PyAutoReduce"'
        ),
        citation="PyAutoReduce:pyproject.toml",
    ),
    IdiomRule(
        name="modelling-import-in-reduction",
        regex=re.compile(r"(?:^|;)\s*(?:import|from)\s+(?:autolens|autogalaxy|autofit)\b"),
        why_defunct=(
            "a reduction script must not import a modelling library: PyAutoReduce writes "
            "FITS files and the modelling happens in a separate script"
        ),
        replacement=(
            "finish the reduction, then load data.fits / noise_map.fits / psf.fits in a "
            "separate modelling script"
        ),
        citation="autoreduce_workspace:config/build/check_imports.py",
        python_only=True,
        requires=re.compile(r"\b(?:import|from)\s+autoreduce\b"),
    ),
)


def lint_idioms(text: str, *, python: bool = False) -> list[IdiomHit]:
    """Return every deny-list idiom hit in `text` (line-numbered).

    Whole-text, line-by-line scan: an idiom is drift whether it appears in a fenced
    code block, an inline span, or a prose sentence, so we do not split Markdown here.
    `python=True` also applies the rules that only make sense for Python source.
    A file carrying the skip marker opts out entirely (returns no hits)."""
    if IDIOM_SKIP_MARKER in text:
        return []
    text = mask_gate_off_regions(text)
    rules = [
        rule
        for rule in DENY_LIST
        if (python or not rule.python_only)
        and (rule.requires is None or rule.requires.search(text))
    ]
    return [
        IdiomHit(rule=rule, line_no=i, line=line.strip())
        for i, line in enumerate(text.splitlines(), start=1)
        for rule in rules
        if rule.regex.search(line)
    ]


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Symbol:
    alias: str
    chain: tuple[str, ...]
    # Set for a name bound by an import statement: the module the statement names. It is
    # imported directly, because `autoreduce.maturity` and `autoreduce.report` are
    # functions as attributes but modules as import paths. An empty `chain` with a
    # `module` is the import of the module itself.
    module: str = ""

    @property
    def text(self) -> str:
        if self.module and not self.chain:
            return f"import {self.module}"
        if self.module:
            return f"from {self.module} import {'.'.join(self.chain)}"
        return self.alias + "." + ".".join(self.chain)

    @property
    def call_text(self) -> str:
        """How a call to it reads: `TargetSpec` when imported, else the dotted name."""
        return ".".join(self.chain) if self.module else self.text


@dataclass
class Resolution:
    status: str  # "ok" | "missing_attr" | "import_failed"
    resolved_depth: int = 0
    parent_repr: str = ""
    candidates: list[str] = field(default_factory=list)
    error: str = ""
    # The resolved object itself (status "ok" only), kept so call-signature checks
    # can inspect it without a second attribute walk. Excluded from repr/compare.
    obj: object = field(default=None, repr=False, compare=False)


@dataclass
class CallIssue:
    """A call to a resolvable PyAutoReduce callable whose arguments its installed
    signature cannot accept (e.g. `TargetSpec(pixfraction=...)`)."""

    line_no: int
    call: str  # the callable, e.g. "TargetSpec"
    problem: str  # e.g. "unexpected keyword argument `pixfraction`"
    hint: str  # accepted names / closest match


@dataclass
class InstallationCheck:
    status: str  # "ready" | "not_installed" | "import_failed"
    python: str
    prefix: str
    versions: dict[str, str] = field(default_factory=dict)
    locations: dict[str, str] = field(default_factory=dict)
    missing: list[str] = field(default_factory=list)
    errors: dict[str, str] = field(default_factory=dict)
    install_kind: str = "unknown"
    cache_defaults: dict[str, str] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Extraction
# ---------------------------------------------------------------------------
def iter_markdown_segments(text: str) -> Iterable[tuple[str, str]]:
    """Yield ("code"|"prose", segment_text) for each segment of `text`.

    Fenced ``` blocks count as code (regardless of language tag). Everything
    else is prose. Inline-code spans inside prose are surfaced separately by
    INLINE_CODE_RE so we still catch `` `autoreduce.foo.bar` `` references inside
    explanatory paragraphs.
    """
    in_code = False
    buf: list[str] = []

    for line in text.splitlines():
        if CODE_FENCE_RE.match(line.rstrip()):
            if buf:
                yield ("code" if in_code else "prose", "\n".join(buf))
                buf = []
            in_code = not in_code
            continue
        buf.append(line)

    if buf:
        yield ("code" if in_code else "prose", "\n".join(buf))


def import_bindings(text: str) -> dict[str, Symbol]:
    """{local name: symbol} for every import of a tracked package in Python `text`.

    PyAutoReduce code is written `from autoreduce import TargetSpec, reduce_target`, so
    the names it uses are bare. This maps each one back to what it was imported from.
    Text that is not valid Python has no bindings."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return {}
    tracked = set(ALIAS_TO_MODULE.values())
    out: dict[str, Symbol] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            module = node.module or ""
            root = module.split(".")[0]
            if node.level or root not in tracked:
                continue
            for name in node.names:
                if name.name != "*":
                    out[name.asname or name.name] = Symbol(root, (name.name,), module)
        elif isinstance(node, ast.Import):
            for name in node.names:
                root = name.name.split(".")[0]
                if root not in tracked:
                    continue
                if name.asname:
                    out[name.asname] = Symbol(root, (), name.name)
                else:
                    out.setdefault(root, Symbol(root, (), root))
                    if name.name != root:
                        out[name.name] = Symbol(root, (), name.name)
    return out


def _markdown_bindings(text: str) -> dict[str, Symbol]:
    """Bindings from all of a page's Python blocks: a later block relies on earlier imports."""
    out: dict[str, Symbol] = {}
    for _, source in iter_markdown_python(text):
        out.update(import_bindings(source))
    return out


def extract_symbols(text: str) -> dict[Symbol, set[str]]:
    """Return {symbol: {"code", "prose"}} for one file's contents."""
    out: dict[Symbol, set[str]] = {
        sym: {"code"} for sym in _markdown_bindings(text).values()
    }

    for kind, segment in iter_markdown_segments(text):
        if kind == "code":
            for m in ALIAS_RE.finditer(_IMPORT_LINE_RE.sub("", segment)):
                sym = Symbol(m.group(1), tuple(m.group(2).lstrip(".").split(".")))
                out.setdefault(sym, set()).add("code")
        else:
            for inline in INLINE_CODE_RE.findall(segment):
                for m in ALIAS_RE.finditer(inline):
                    sym = Symbol(m.group(1), tuple(m.group(2).lstrip(".").split(".")))
                    out.setdefault(sym, set()).add("prose")
    return out


def extract_symbols_code(text: str) -> dict[Symbol, set[str]]:
    """Return {symbol: {"code"}} for a raw Python source file.

    Unlike `extract_symbols` (which splits Markdown into code/prose), a `.py`
    file is code throughout, so we run the alias regex over the whole text. Used
    for the `scripts` scope, which audits generated scripts under `scripts/`, where a
    stale symbol actually executes.

    An import statement is read from the syntax tree, never by the regex: the module
    path in `from autoreduce.maturity import ...` is not an attribute chain.
    """
    out: dict[Symbol, set[str]] = {
        sym: {"code"} for sym in import_bindings(text).values()
    }
    if out:
        text = _IMPORT_LINE_RE.sub("", text)
    for m in ALIAS_RE.finditer(text):
        sym = Symbol(m.group(1), tuple(m.group(2).lstrip(".").split(".")))
        out.setdefault(sym, set()).add("code")
    return out


# ---------------------------------------------------------------------------
# Resolution
# ---------------------------------------------------------------------------
_module_cache: dict[str, ModuleType | None] = {}
_import_errors: dict[str, str] = {}


def import_root(alias: str) -> ModuleType | None:
    target = ALIAS_TO_MODULE[alias]
    if target in _module_cache:
        return _module_cache[target]
    try:
        mod = importlib.import_module(target)
    except Exception as e:  # noqa: BLE001
        _module_cache[target] = None
        _import_errors[target] = repr(e)
        return None
    _module_cache[target] = mod
    return mod


def resolve(sym: Symbol) -> Resolution:
    root = import_root(sym.alias)
    if root is not None and sym.module:
        try:
            root = importlib.import_module(sym.module)
        except ModuleNotFoundError as e:
            if not (e.name and sym.module.startswith(e.name)):
                # The module exists; an optional dependency of it does not.
                return Resolution(status="import_failed", error=repr(e))
            return Resolution(status="missing_attr", parent_repr=sym.alias)
        except Exception as e:  # noqa: BLE001
            return Resolution(status="import_failed", error=repr(e))
    if root is None:
        return Resolution(
            status="import_failed",
            error=_import_errors.get(ALIAS_TO_MODULE[sym.alias], "import failed"),
        )

    current = root
    for i, attr in enumerate(sym.chain):
        try:
            current = getattr(current, attr)
        except AttributeError:
            if isinstance(current, ModuleType):
                module_name = f"{current.__name__}.{attr}"
                try:
                    current = importlib.import_module(module_name)
                    _module_cache[module_name] = current
                    continue
                except Exception:  # noqa: BLE001
                    pass
            candidates = difflib.get_close_matches(attr, dir(current), n=3, cutoff=0.6)
            for c in _cross_module_candidates(attr):
                if c not in candidates:
                    candidates.append(c)
            return Resolution(
                status="missing_attr",
                resolved_depth=i,
                parent_repr=_short_repr(current),
                candidates=candidates,
            )
        except Exception as e:  # noqa: BLE001
            # A pathological attribute access (recursive __getattr__, RecursionError,
            # a property that raises) must never crash the whole audit — treat it as
            # an unresolved error row instead.
            return Resolution(
                status="error", resolved_depth=i, error=f"{type(e).__name__}: {e}"[:160]
            )

    return Resolution(
        status="ok",
        resolved_depth=len(sym.chain),
        parent_repr=_short_repr(current),
        obj=current,
    )


# ---------------------------------------------------------------------------
# Call-signature checks
#
# Symbol resolution proves `TargetSpec` exists; it cannot see that
# `TargetSpec(name=..., pixfraction=0.8)` passes a keyword the installed class does not
# take (a TypeError at run time). For every call whose callee is a tracked dotted name or
# an imported name, we resolve the callee, read `inspect.signature`, and flag
#   - a keyword argument the signature does not name (unless it takes **kwargs), and
#   - more positional arguments than it accepts (unless it takes *args).
# Deliberately conservative: callees we cannot resolve, inspect, or that accept
# **kwargs / *args are skipped, `**mapping` / `*seq` unpacking is never judged, and
# calls on runtime objects (`row.foo(...)`) are out of reach of a static check. Source that does not parse as Python is skipped.
# ---------------------------------------------------------------------------
_MAX_ACCEPTED_LISTED = 10


def _dotted_callee(
    node: ast.AST, bindings: dict[str, Symbol] | None = None
) -> Optional[Symbol]:
    """`autoreduce.TargetSpec.from_yaml` -> Symbol("autoreduce", ("TargetSpec", "from_yaml")).

    A name `bindings` maps to an import resolves too, so `TargetSpec(...)` is judged after
    `from autoreduce import TargetSpec`. Anything else is None."""
    parts: list[str] = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if not isinstance(node, ast.Name):
        return None
    bound = (bindings or {}).get(node.id)
    if bound is not None and (bound.chain or parts):
        return Symbol(bound.alias, bound.chain + tuple(reversed(parts)), bound.module)
    if node.id in ALIAS_TO_MODULE and parts:
        return Symbol(node.id, tuple(reversed(parts)))
    return None


# Keyed by the callable itself, never by id(): resolving a classmethod such as
# `TargetSpec.from_yaml` returns a new bound method that is freed straight after,
# and CPython reuses a freed object's id, so an id key handed one method another
# method's signature (false "unexpected keyword argument" reports, #202). Holding
# the object as the key keeps its id taken, and equal bound methods (same function,
# same class) still share one entry.
_signature_cache: dict[object, Optional[inspect.Signature]] = {}


def _compute_signature(obj: object) -> Optional[inspect.Signature]:
    try:
        return inspect.signature(obj)  # type: ignore[arg-type]
    except (TypeError, ValueError):  # builtins, C extensions, odd metaclasses
        return None
    except Exception:  # noqa: BLE001 - never let introspection crash the audit
        return None


def _signature_of(obj: object) -> Optional[inspect.Signature]:
    try:
        if obj in _signature_cache:
            return _signature_cache[obj]
    except Exception:  # noqa: BLE001 - unhashable, or an odd __eq__: compute, do not cache
        return _compute_signature(obj)
    signature = _compute_signature(obj)
    _signature_cache[obj] = signature
    return signature


def _accepted_hint(names: list[str], bad: str) -> str:
    close = difflib.get_close_matches(bad, names, n=2, cutoff=0.6)
    shown = names[:_MAX_ACCEPTED_LISTED]
    more = "" if len(names) <= _MAX_ACCEPTED_LISTED else f", … (+{len(names) - len(shown)})"
    hint = "accepts: " + (", ".join(shown) + more if shown else "no keyword arguments")
    if close:
        hint = "did you mean " + " / ".join(f"`{c}`" for c in close) + "? " + hint
    return hint


def check_call_signatures(
    text: str, *, line_offset: int = 0, bindings: dict[str, Symbol] | None = None
) -> list[CallIssue]:
    """Return argument mismatches for calls to tracked packages in Python `text`.

    `bindings` are import bindings from elsewhere (a page's earlier blocks).
    `line_offset` shifts reported line numbers (used for Markdown code blocks).
    Returns [] for text that is not valid Python."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return []
    bindings = {**(bindings or {}), **import_bindings(text)}
    issues: list[CallIssue] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        sym = _dotted_callee(node.func, bindings)
        if sym is None:
            continue
        res = resolve(sym)
        # A missing symbol is reported by the symbol check; don't double-report it.
        if res.status != "ok" or not callable(res.obj):
            continue
        sig = _signature_of(res.obj)
        if sig is None:
            continue
        params = list(sig.parameters.values())
        kinds = {p.kind for p in params}
        line_no = getattr(node, "lineno", 0) + line_offset

        if inspect.Parameter.VAR_KEYWORD not in kinds:
            keyword_names = [
                p.name
                for p in params
                if p.kind
                in (inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.KEYWORD_ONLY)
            ]
            for kw in node.keywords:
                if kw.arg is None or kw.arg in keyword_names:
                    continue  # `**mapping` unpacking is never judged
                issues.append(
                    CallIssue(
                        line_no=line_no,
                        call=sym.call_text,
                        problem=f"unexpected keyword argument `{kw.arg}`",
                        hint=_accepted_hint(keyword_names, kw.arg),
                    )
                )

        starred = any(isinstance(a, ast.Starred) for a in node.args)
        if inspect.Parameter.VAR_POSITIONAL not in kinds and not starred:
            n_positional = sum(
                p.kind
                in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
                for p in params
            )
            if len(node.args) > n_positional:
                issues.append(
                    CallIssue(
                        line_no=line_no,
                        call=sym.call_text,
                        problem=(
                            f"{len(node.args)} positional arguments given, "
                            f"at most {n_positional} accepted"
                        ),
                        hint=f"signature: {sym.call_text}{sig}"[:240],
                    )
                )
    return issues


def iter_markdown_python(text: str) -> Iterable[tuple[int, str]]:
    """Yield (line_offset, python_source) for the Python a Markdown file cites:
    fenced blocks tagged `python`/`py` or untagged, plus inline code spans that
    contain an alias-rooted call. Offsets make reported line numbers file-relative.
    Blocks in other languages (bash, yaml, text, …) are not Python and are skipped."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = CODE_FENCE_RE.match(lines[i].rstrip())
        if m:
            lang = m.group(1).lower()
            start = i + 1
            j = start
            while j < len(lines) and not CODE_FENCE_RE.match(lines[j].rstrip()):
                j += 1
            if lang in ("", "python", "py", "python3"):
                yield start, "\n".join(lines[start:j])
            i = j + 1
            continue
        for span in INLINE_CODE_RE.findall(lines[i]):
            if "(" in span and ALIAS_RE.search(span):
                yield i, span
        i += 1


def check_call_signatures_markdown(text: str) -> list[CallIssue]:
    bindings = _markdown_bindings(text)
    issues: list[CallIssue] = []
    for offset, source in iter_markdown_python(text):
        issues.extend(
            check_call_signatures(source, line_offset=offset, bindings=bindings)
        )
    return issues


def _short_repr(obj) -> str:
    mod = getattr(obj, "__module__", None)
    name = (
        getattr(obj, "__name__", None) or getattr(obj, "__class__", type(obj)).__name__
    )
    if mod and name:
        return f"{mod}.{name}"
    return repr(obj)[:80]


_cross_cache: dict[str, list[str]] = {}


def _cross_module_candidates(leaf: str) -> list[str]:
    """Look for `leaf` anywhere across the tracked packages + one submodule level."""
    if leaf in _cross_cache:
        return _cross_cache[leaf]
    hits: list[str] = []
    for mod_name in VERSIONED_MODULES + OPTIONAL_MODULES:
        root = _module_cache.get(mod_name)
        if root is None:
            try:
                root = importlib.import_module(mod_name)
                _module_cache[mod_name] = root
            except Exception:  # noqa: BLE001
                continue
        if hasattr(root, leaf):
            hits.append(f"{mod_name}.{leaf}")
        for sub in dir(root):
            if sub.startswith("_"):
                continue
            try:
                sub_obj = getattr(root, sub)
            except Exception:  # noqa: BLE001
                continue
            if isinstance(sub_obj, ModuleType) and hasattr(sub_obj, leaf):
                hits.append(f"{mod_name}.{sub}.{leaf}")
    _cross_cache[leaf] = hits
    return hits


# ---------------------------------------------------------------------------
# File-set selection
# ---------------------------------------------------------------------------
def select_files(root: Path, scope: str) -> list[Path]:
    skills = sorted((root / "skills").glob("*.md"))
    wiki_api = sorted((root / "wiki" / "core" / "api").glob("*.md"))
    wiki_stack = sorted((root / "wiki" / "core" / "stack").glob("*.md"))
    # User pipelines + agent scripts — the .py files where stale symbols actually
    # execute. Scanned
    # recursively because scripts/ mirrors autoreduce_workspace's nested layout.
    # The assistant's own tooling lives in autoassistant/ (not scanned): it
    # contains alias-pattern text (regexes, module-name strings, docstrings) that
    # isn't real API usage.
    tooling = {"audit_skill_apis.py", "refresh_api_docs.py", "test_api_gate.py"}
    scripts = [
        p for p in sorted((root / "scripts").rglob("*.py")) if p.name not in tooling
    ]
    # The agent instructions every harness loads first: their examples are copied
    # verbatim, so a stale call there is the most-copied stale call of all.
    instructions = [p for p in (root / "AGENTS.md",) if p.exists()]
    if scope == "instructions":
        return instructions
    if scope == "skills":
        return skills
    if scope == "wiki":
        return wiki_api + wiki_stack
    if scope == "scripts":
        return scripts
    if scope == "all":
        return instructions + skills + wiki_api + wiki_stack + scripts
    raise SystemExit(f"unknown scope: {scope!r}")


def select_idiom_files(root: Path) -> list[Path]:
    """Files the idiom lint scans: every `skills/` + `wiki/` Markdown page and every
    `scripts/` Python file.

    Deliberately broader than `select_files`' API-doc scope: a defunct idiom can sit
    in any prose page or README, not only the
    API tables under `wiki/core/api`+`stack`. This script's own tooling is excluded —
    it holds the deny-list regex strings as text, not as executed/ documented idioms."""
    tooling = {"audit_skill_apis.py", "refresh_api_docs.py", "test_api_gate.py"}
    md = [
        p
        for p in (root / "AGENTS.md", root / "README.md", root / "llms.txt")
        if p.exists()
    ]
    md += sorted((root / "skills").glob("*.md")) + sorted((root / "wiki").rglob("*.md"))
    py = [p for p in sorted((root / "scripts").rglob("*.py")) if p.name not in tooling]
    return md + py


def run_idiom_lint(root: Path) -> int:
    """Scan skills/ + wiki/ + scripts/ for deny-list idioms. Exit 1 on any hit.

    Self-contained — needs neither `sources.yaml` nor the installed stack, so it is
    safe to run in a packaged-install CI job that has no source checkout."""
    files = select_idiom_files(root)
    by_file: list[tuple[Path, list[IdiomHit]]] = []
    total = 0
    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        hits = lint_idioms(text, python=f.suffix == ".py")
        if hits:
            by_file.append((f, hits))
            total += len(hits)

    if total == 0:
        print(
            f"[idiom] clean — scanned {len(files)} files, no defunct idioms.",
            file=sys.stderr,
        )
        return 0

    print(
        f"[idiom] {total} defunct idiom(s) across {len(by_file)} file(s):",
        file=sys.stderr,
    )
    for f, hits in by_file:
        rel = f.relative_to(root)
        for hit in hits:
            print(f"  {rel}:{hit.line_no}  [{hit.rule.name}]  {hit.line}", file=sys.stderr)
            print(f"      why: {hit.rule.why_defunct}", file=sys.stderr)
            print(f"      use: {hit.rule.replacement}", file=sys.stderr)
            print(f"      ref: {hit.rule.citation}", file=sys.stderr)
    return 1


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
def render_report(
    *,
    versions: dict[str, str],
    occurrences_by_file: dict[Path, dict[Symbol, set[str]]],
    resolutions: dict[Symbol, Resolution],
    scope: str,
    root: Path,
    call_issues_by_file: Optional[dict[Path, list[CallIssue]]] = None,
) -> str:
    call_issues_by_file = call_issues_by_file or {}
    n_call = sum(len(v) for v in call_issues_by_file.values())
    today = dt.date.today().isoformat()
    total_symbols = sum(len(d) for d in occurrences_by_file.values())
    unique_symbols = len(resolutions)
    missing = [s for s, r in resolutions.items() if r.status != "ok"]
    files_with_misses = {
        f
        for f, d in occurrences_by_file.items()
        if any(resolutions[s].status != "ok" for s in d)
    }

    lines: list[str] = []
    lines.append(f"# Skill API audit — {today}")
    lines.append("")
    lines.append(f"Scope: `{scope}`. Root: `{root}`.")
    lines.append("")
    lines.append("## Installed versions")
    lines.append("")
    if versions:
        for name, ver in sorted(versions.items()):
            lines.append(f"- `{name}` = `{ver}`")
    else:
        lines.append(
            "_PyAutoReduce is not importable. Activate the venv (`source activate.sh`) and re-run._"
        )
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("| metric | value |")
    lines.append("|---|---|")
    lines.append(f"| files scanned | {len(occurrences_by_file)} |")
    lines.append(f"| symbol occurrences (file × symbol) | {total_symbols} |")
    lines.append(f"| unique symbols | {unique_symbols} |")
    lines.append(f"| ok | {unique_symbols - len(missing)} |")
    lines.append(f"| missing or import-failed | {len(missing)} |")
    lines.append(f"| files affected by misses | {len(files_with_misses)} |")
    lines.append(f"| call-argument mismatches | {n_call} |")
    lines.append("")

    if call_issues_by_file:
        lines.append("## Call-argument mismatches")
        lines.append("")
        lines.append(
            "Calls whose callee resolves but whose keyword or positional arguments the "
            "installed signature does not accept (a `TypeError` at run time)."
        )
        lines.append("")
        lines.append("| file:line | call | problem | hint |")
        lines.append("|---|---|---|---|")
        for f in sorted(call_issues_by_file):
            rel = f.relative_to(root)
            for issue in call_issues_by_file[f]:
                hint = issue.hint.replace("|", "\\|")
                lines.append(
                    f"| `{rel}:{issue.line_no}` | `{issue.call}` | {issue.problem} | {hint} |"
                )
        lines.append("")

    if not missing:
        lines.append(
            "All cited symbols resolve cleanly."
            + ("" if n_call else " No drift detected.")
        )
        lines.append("")
        return "\n".join(lines)

    lines.append("## Misses by file")
    lines.append("")
    for f in sorted(occurrences_by_file):
        bad = [
            (s, occurrences_by_file[f][s], resolutions[s])
            for s in occurrences_by_file[f]
            if resolutions[s].status != "ok"
        ]
        if not bad:
            continue
        rel = f.relative_to(root)
        lines.append(f"### `{rel}`")
        lines.append("")
        lines.append("| symbol | status | resolved up to | suggestions | seen in |")
        lines.append("|---|---|---|---|---|")
        for sym, contexts, res in sorted(bad, key=lambda x: x[0].text):
            ctx = "/".join(sorted(contexts))
            if res.status == "missing_attr":
                tail = ".".join(sym.chain[res.resolved_depth :])
                status = f"missing `.{tail}`" if tail else "no such module"
                parent = res.parent_repr
            elif res.status == "error":
                status = "error"
                parent = f"`{res.error}`"
            else:
                status = "import_failed"
                parent = f"`{res.error}`"
            suggestions = (
                ", ".join(f"`{c}`" for c in res.candidates)
                if res.candidates
                else "_(none found)_"
            )
            lines.append(
                f"| `{sym.text}` | {status} | `{parent}` | {suggestions} | {ctx} |"
            )
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def gather_versions() -> dict[str, str]:
    out: dict[str, str] = {}
    for name in VERSIONED_MODULES + OPTIONAL_MODULES:
        try:
            mod = importlib.import_module(name)
        except Exception as e:  # noqa: BLE001
            out[name] = f"NOT INSTALLED ({e!r})"
            continue
        ver = getattr(mod, "__version__", "(no __version__)")
        out[name] = str(ver)
    return out


# ---------------------------------------------------------------------------
# Installation preflight
# ---------------------------------------------------------------------------
def _prepare_import_caches() -> dict[str, str]:
    """Give import-time caches writable defaults without overriding user choices."""
    defaults = {
        "MPLCONFIGDIR": str(Path(tempfile.gettempdir()) / "matplotlib"),
    }
    applied: dict[str, str] = {}
    for name, value in defaults.items():
        if name not in os.environ:
            Path(value).mkdir(parents=True, exist_ok=True)
            os.environ[name] = value
            applied[name] = value
    return applied


def _installation_kind(module_locations: dict[str, str]) -> str:
    """Best-effort provenance; credentials and environment managers stay external."""
    try:
        distribution = importlib.metadata.distribution(DISTRIBUTION)
        direct_url_text = distribution.read_text("direct_url.json")
        if direct_url_text:
            direct_url = json.loads(direct_url_text)
            if direct_url.get("dir_info", {}).get("editable"):
                return "editable install"
            if str(direct_url.get("url", "")).startswith("file:"):
                return "local source install"
            if direct_url.get("vcs_info"):
                return f"source install from {direct_url.get('url')}"
    except (importlib.metadata.PackageNotFoundError, json.JSONDecodeError):
        pass

    location = module_locations.get("autoreduce", "")
    if "site-packages" in location or "dist-packages" in location:
        return "packaged install (pip/conda provenance not distinguishable)"
    if location:
        return "source checkout or PYTHONPATH install"
    return "unknown"


def inspect_installation() -> InstallationCheck:
    """Inspect the active interpreter without assuming the PyAutoReduce install works."""
    cache_defaults = _prepare_import_caches()
    versions: dict[str, str] = {}
    locations: dict[str, str] = {}
    missing: list[str] = []
    errors: dict[str, str] = {}

    for name in VERSIONED_MODULES:
        try:
            spec = importlib.util.find_spec(name)
        except (ImportError, AttributeError, ValueError):
            spec = None
        if spec is None:
            missing.append(name)
            continue
        try:
            module = importlib.import_module(name)
        except Exception as error:  # noqa: BLE001
            errors[name] = f"{type(error).__name__}: {error}"
            continue
        lacking = [n for n in IDENTITY_NAMES if not hasattr(module, n)]
        if name == "autoreduce" and lacking:
            errors[name] = (
                f"this is not PyAutoReduce (no {', '.join(lacking)}). The PyPI project "
                "called `autoreduce` is unrelated: uninstall it and install the "
                "`pyautoreduce` distribution from source."
            )
            continue
        versions[name] = str(getattr(module, "__version__", "(no __version__)"))
        module_file = getattr(module, "__file__", None)
        if module_file:
            locations[name] = str(Path(module_file).resolve())

    if errors:
        status = "import_failed"
    elif missing:
        status = "not_installed"
    else:
        status = "ready"

    return InstallationCheck(
        status=status,
        python=sys.executable,
        prefix=sys.prefix,
        versions=versions,
        locations=locations,
        missing=missing,
        errors=errors,
        install_kind=_installation_kind(locations),
        cache_defaults=cache_defaults,
    )


def render_installation_check(check: InstallationCheck) -> str:
    lines = [
        f"[install] {check.status.replace('_', ' ').upper()}",
        f"  python: {check.python}",
        f"  environment: {check.prefix}",
    ]
    if check.versions:
        versions = ", ".join(
            f"{name}={version}" for name, version in check.versions.items()
        )
        lines.append(f"  versions: {versions}")
    if check.locations.get("autoreduce"):
        lines.append(f"  autoreduce: {check.locations['autoreduce']}")
        lines.append(f"  install type: {check.install_kind}")
    if check.missing:
        lines.append(f"  missing from this interpreter: {', '.join(check.missing)}")
    # Group identical errors: print each once, naming every module it applies to.
    grouped: dict[str, list[str]] = {}
    for name, error in check.errors.items():
        grouped.setdefault(error, []).append(name)
    for error, names in grouped.items():
        lines.append(f"  {', '.join(names)} import failed: {error}")
    if check.cache_defaults:
        defaults = ", ".join(
            f"{name}={value}" for name, value in check.cache_defaults.items()
        )
        lines.append(f"  temporary cache defaults: {defaults}")

    if check.status != "ready":
        lines.extend(
            [
                "  Activate the project's environment (`source activate.sh`) if it exists.",
                "  Otherwise use `skills/ar_setup_environment.md`; do not install into an",
                "  unrelated system Python environment.",
            ]
        )
    return "\n".join(lines)


def check_installation(*, verbose_ready: bool = True) -> int:
    check = inspect_installation()
    if check.status != "ready" or verbose_ready:
        stream = sys.stdout if check.status == "ready" else sys.stderr
        print(render_installation_check(check), file=stream)
    return {
        "ready": INSTALL_READY,
        "not_installed": INSTALL_NOT_FOUND,
        "import_failed": INSTALL_IMPORT_FAILED,
    }[check.status]


# ---------------------------------------------------------------------------
# API baseline — version pin + public-surface hash
# ---------------------------------------------------------------------------
def _is_foreign(obj: object, package: str) -> bool:
    """True for something a module merely imported (`np`, `Path`, `Optional`)."""
    if isinstance(obj, ModuleType):
        return obj.__name__.split(".")[0] != package
    if inspect.isclass(obj) or inspect.isroutine(obj) or type(obj).__module__ == "typing":
        return str(getattr(obj, "__module__", None) or "").split(".")[0] != package
    return False


def _public_names(mod: ModuleType) -> list[str]:
    """The names `mod` defines or re-exports from its own package, sorted.

    Without the filter, dropping an unused `import numpy as np` upstream would read as
    a removed symbol and fail the check."""
    package = mod.__name__.split(".")[0]
    return sorted(
        n
        for n in dir(mod)
        if not n.startswith("_") and not _is_foreign(getattr(mod, n, None), package)
    )


def _api_hash_from_names(names: Iterable[str]) -> str:
    """Hash a public-name list. Split out from :func:`_api_hash` so the baseline's
    ``hash`` and ``symbols`` provably describe the same list — a test can verify
    the shipped baseline is internally consistent without importing the stack."""
    return hashlib.sha256("\n".join(names).encode("utf-8")).hexdigest()


def _api_hash(mod: ModuleType) -> str:
    return _api_hash_from_names(_public_names(mod))


def compute_baseline() -> dict:
    """Snapshot the installed stack: per-module version + public-API-surface hash.

    Raises SystemExit if any library is missing — a baseline must only ever be
    written against a fully installed stack, or it would bake in `import_failed`
    placeholders that the drift-check would then read as real drift.
    """
    versions: dict[str, str] = {}
    for name in VERSIONED_MODULES:
        try:
            mod = importlib.import_module(name)
        except Exception as e:  # noqa: BLE001
            sys.exit(
                f"cannot write baseline: {name} not importable ({e!r}). "
                f"Activate the venv (source activate.sh) and retry."
            )
        versions[name] = str(getattr(mod, "__version__", "(no __version__)"))

    api_surface: dict[str, dict] = {}
    for name in BASELINE_MODULES:
        mod = importlib.import_module(
            name
        )
        names = _public_names(mod)
        # `symbols` is what makes a red diagnosable. Without it a drift report
        # can only say "the surface changed", and reconstructing *what* changed
        # means checking out the baseline's own commits, installing the
        # libraries from them and diffing by hand — which is exactly what the
        # 2026-08-24 investigation had to do. It is also what lets the gate
        # distinguish an addition (harmless to a doc) from a removal (not).
        #
        # `_api_hash` hashes this same sorted list, so the two cannot disagree.
        api_surface[name] = {
            "hash": _api_hash(mod),
            "n_symbols": len(names),
            "symbols": names,
        }

    return {
        "_comment": "API baseline for autoreduce_assistant - see autoassistant/audit_skill_apis.py "
        "and skills/ar_audit_skill_apis.md. Regenerate with --write-baseline.",
        "generated": dt.date.today().isoformat(),
        "versions": versions,
        "api_surface": api_surface,
    }


def write_baseline(root: Path) -> Path:
    baseline = compute_baseline()
    path = root / BASELINE_REL_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(baseline, indent=2) + "\n", encoding="utf-8")
    return path


def render_symbol_dump() -> str:
    """Render the installed stack's public API surface as Markdown.

    A generated page an agent on a harness without the PreToolUse code gate can
    grep to check that a symbol exists, rather than trusting prose that has to
    be hand-maintained. The baseline JSON records only a hash and a count; this
    renders the names themselves.

    Raises SystemExit if the stack is not importable — a symbol dump must never
    be written from a partial import, or it would advertise a truncated API
    surface as complete.
    """
    versions: dict[str, str] = {}
    for name in VERSIONED_MODULES:
        try:
            mod = importlib.import_module(name)
        except Exception as e:  # noqa: BLE001
            sys.exit(
                f"cannot dump symbols: {name} not importable ({e!r}). "
                f"Activate the venv (source activate.sh) and retry."
            )
        versions[name] = str(getattr(mod, "__version__", "(no __version__)"))

    lines: list[str] = [
        "# PyAutoReduce public API surface (generated)",
        "",
        "Generated by `python autoassistant/audit_skill_apis.py --dump-symbols`.",
        "**Do not hand-edit.** This is the public `dir()` surface of the exact stack",
        "the assistant content was validated against — use it to check whether a symbol",
        "you are about to write actually exists.",
        "",
        # Deliberately no generation date: if this page is committed and diffed,
        # a rendered-on date would make it differ every day after it was written.
        # The stack version below is the provenance that actually matters — it
        # changes when the surface changes, and not otherwise.
        "- Stack versions: "
        + ", ".join(f"`{k}` {v}" for k, v in sorted(versions.items())),
        "",
        "> A name appearing here means the symbol exists; it does **not** document its",
        "> signature. For call syntax, mirror the matching `skills/` example.",
        "",
    ]

    total = 0
    for name in BASELINE_MODULES:
        mod = importlib.import_module(name)
        names = _public_names(mod)
        total += len(names)
        lines += [f"## `{name}`", "", f"{len(names)} public symbols.", ""]
        lines += [", ".join(f"`{n}`" for n in names), ""]

    lines += [f"**Total: {total} public symbols across {len(BASELINE_MODULES)} modules.**", ""]
    return "\n".join(lines)


def dump_symbols(out: Optional[str]) -> int:
    """Write (or print) the public-API-surface Markdown page."""
    text = render_symbol_dump()
    if out:
        path = Path(out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"wrote {path}")
    else:
        print(text)
    return 0


def _surface_diff(
    baseline: Mapping, current: Mapping
) -> tuple[dict[str, tuple[list[str], list[str]]], bool]:
    """Per-module (added, removed) symbol lists, plus whether names were usable.

    Returns ``({module: (added, removed)}, True)`` when every drifting module in
    the baseline recorded its ``symbols`` list. A baseline written before symbol
    recording carries only a hash, so no diff is possible; that case returns
    ``({}, False)`` and the caller falls back to hash-only reporting rather than
    pretending the change was additive.
    """
    diffs: dict[str, tuple[list[str], list[str]]] = {}
    for name in BASELINE_MODULES:
        old_entry = baseline["api_surface"].get(name, {})
        new_entry = current["api_surface"][name]
        if old_entry.get("hash") == new_entry["hash"]:
            continue
        old_symbols = old_entry.get("symbols")
        if old_symbols is None:
            return {}, False
        old_set, new_set = set(old_symbols), set(new_entry["symbols"])
        diffs[name] = (sorted(new_set - old_set), sorted(old_set - new_set))
    return diffs, True


def check_version(root: Path) -> int:
    """Compare the installed package's public API surface against the committed baseline.

    Returns 0 when nothing was **removed** from the surface, 1 on any removal, and
    BASELINE_MISSING when there is no baseline to compare with. Cheap (no Markdown
    scan), so it is safe to run at session start.

    A symbol *appearing* cannot break a doc; a symbol *disappearing* can. PyAutoReduce is
    installed from its `main` branch, so gating on additions would turn every upstream
    export into a red check. Additions are reported and pass. Whether a removed symbol
    is actually cited is the question `--scope all` answers.

    The package's ``__version__`` is shown for context and never gated: PyAutoReduce has
    no release yet, so the stamp of a source install says nothing about its API.
    """
    path = root / BASELINE_REL_PATH
    if not path.exists():
        print(
            f"[drift] NOT CHECKED: {', '.join(VERSIONED_MODULES)} is installed and imports, "
            f"but this assistant has no API baseline ({BASELINE_REL_PATH.as_posix()}). "
            "That is a gap in the assistant, not a problem with the install. A maintainer "
            "creates it with `--write-baseline`; `--scope all` still checks every cited "
            "symbol.",
            file=sys.stderr,
        )
        return BASELINE_MISSING

    baseline = json.loads(path.read_text(encoding="utf-8"))
    current = compute_baseline()

    # Informational only — a version-stamp difference no longer gates (frozen
    # source stamps vs a wheel-derived baseline false-positive; the API surface
    # is the real signal).
    version_changes = [
        (m, baseline["versions"].get(m, "(absent)"), current["versions"][m])
        for m in VERSIONED_MODULES
        if baseline["versions"].get(m) != current["versions"][m]
    ]
    hash_drift = [
        m
        for m in BASELINE_MODULES
        if baseline["api_surface"].get(m, {}).get("hash")
        != current["api_surface"][m]["hash"]
    ]

    version_note = ""
    if version_changes:
        version_note = (
            " (version stamp differs but is not gated: "
            + ", ".join(f"{m} {old}->{new}" for m, old, new in version_changes)
            + ")"
        )

    if not hash_drift:
        print(
            f"[drift] clean — installed public API surface matches baseline "
            f"(autoreduce {current['versions']['autoreduce']}, "
            f"generated {baseline.get('generated')}){version_note}."
        )
        return 0

    diffs, have_symbols = _surface_diff(baseline, current)

    if not have_symbols:
        # A pre-#25 baseline records only a hash, so additions and removals are
        # indistinguishable. Fail — the old, noisy behaviour — rather than guess
        # the change was additive and wave through a real removal.
        print(
            "[drift] API DRIFT vs baseline "
            f"(baseline generated {baseline.get('generated')}):",
            file=sys.stderr,
        )
        print(
            f"  - public API surface changed: {', '.join(hash_drift)}",
            file=sys.stderr,
        )
        absent = [m for m in hash_drift if m not in baseline["api_surface"]]
        if absent:
            print(
                f"  - not in the baseline at all: {', '.join(absent)} "
                "(a module was added to BASELINE_MODULES after it was written)",
                file=sys.stderr,
            )
        print(
            "  This baseline cannot support a symbol diff, so added vs removed "
            "cannot be told apart and the whole change is treated as gating — "
            "assuming it additive would wave a real removal through. Run "
            "`--write-baseline` to upgrade it; future reports will name the "
            "symbols.",
            file=sys.stderr,
        )
        return 1

    removed_modules = [m for m, (_, removed) in diffs.items() if removed]
    stream = sys.stderr if removed_modules else sys.stdout

    header = "REMOVALS" if removed_modules else "additions only (not gated)"
    print(
        f"[drift] public API surface moved — {header} "
        f"(baseline generated {baseline.get('generated')}):",
        file=stream,
    )
    for module in sorted(diffs):
        added, removed = diffs[module]
        counts = (
            f"{baseline['api_surface'][module]['n_symbols']} -> "
            f"{current['api_surface'][module]['n_symbols']}"
        )
        print(f"  {module}  {counts}", file=stream)
        if removed:
            print(f"    - removed: {', '.join(removed)}", file=stream)
        if added:
            print(f"    + added:   {', '.join(added)}", file=stream)
    if version_note:
        print(f" {version_note.strip()}", file=stream)

    if not removed_modules:
        # Nothing left the surface, so no documented symbol can have stopped
        # resolving. `--scope all` remains the check that proves the cited
        # symbols are fine.
        print(
            "  Nothing was removed, so no cited symbol can have stopped "
            "resolving. Not gating. Run `--write-baseline` to re-pin when "
            "convenient — the baseline is stale, not wrong.",
            file=stream,
        )
        return 0

    print(
        "  A removed symbol can break a doc that cites it. Run `--scope all` to "
        "find out whether any of the above is actually cited, fix or re-word "
        "what is, then `--write-baseline` to re-pin.",
        file=sys.stderr,
    )
    return 1


# ---------------------------------------------------------------------------
# Provenance enforcement — bind content to the version it was validated against.
#
# The version baseline hashes the *public API surface*; the idiom lint catches dead
# *constructions*. Neither verifies that a wiki/core page's `pinned_commit` is honest.
# The original drift shipped precisely because pins were bumped without re-validating
# content: a freshly stamped page carried a dead construction. This check closes that gap with
# two independent signals:
#
#   (a) Commit reachability (git mode) — when a git checkout of the cited project is
#       resolvable, every sha-shaped `pinned_commit` must be a real commit object AND an
#       ancestor of (or equal to) HEAD. A forged sha, or one rewritten out of history,
#       FAILS. Pins to a moving ref (`main`) are flagged but not failed — they are
#       "unpinned", a nudge to re-pin, not a forgery.
#
#   (b) Content binding (git-free, CI-safe) — a `content_sha256` frontmatter field that
#       the refresh (`--write-provenance`) stamps with a hash of the page body at
#       validation time. If a page declares it and the body no longer matches, the page
#       was edited after stamping without re-validation → FAIL. Missing field → "not
#       provenance-stamped" warning. This needs no source checkout, so it is the arm that
#       runs in a packaged-install CI job where the git-mode checks are skipped.
#
# Severity: ERROR (exit 1) for a forged/divergent pin or a content_sha256 mismatch; WARN
# (exit 0 unless --strict) for an unpinned `main` ref or a missing stamp. This lets the
# release/PR check go red on genuine forgery/staleness without nuking the 50+ legacy
# `main`-pinned pages that predate the discipline.
# ---------------------------------------------------------------------------
PROJECT_IMPORT: dict[str, str] = {"PyAutoReduce": "autoreduce"}
_SHA_RE = re.compile(r"[0-9a-f]{7,40}\Z")
_MOVING_REFS = {"main", "master", "head"}
_FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n?(.*)\Z", re.DOTALL)

_repo_cache: dict[str, Optional[Path]] = {}


def split_frontmatter(text: str) -> tuple[Optional[str], str]:
    """Return (frontmatter_yaml, body). `(None, text)` when the file has no leading
    `---` frontmatter block. Only the *leading* block is treated as frontmatter — a
    fenced ```yaml example in the body (e.g. a page documenting the schema) is left in
    the body and never parsed as provenance."""
    m = _FRONTMATTER_RE.match(text)
    if not m:
        return None, text
    return m.group(1), m.group(2)


def _body_hash(body: str) -> str:
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        timeout=15,
    )


def _project_repo(project: str) -> Optional[Path]:
    """The git checkout enclosing the installed package of `project`, or None when it was
    installed from a wheel or a source copy (the caller then skips the commit checks, as in
    CI, where the clones are shallow and could not answer them)."""
    if project in _repo_cache:
        return _repo_cache[project]
    result: Optional[Path] = None
    imp = PROJECT_IMPORT.get(project)
    if imp:
        try:
            mod = importlib.import_module(imp)
            pkg_dir = Path(mod.__file__).resolve().parent
            proc = _git(pkg_dir, "rev-parse", "--show-toplevel")
            if proc.returncode == 0:
                result = Path(proc.stdout.strip())
        except Exception:  # noqa: BLE001
            result = None
    _repo_cache[project] = result
    return result


@dataclass
class ProvenanceIssue:
    page: Path
    severity: str  # "error" | "warn"
    message: str


def _check_page_provenance(page: Path, root: Path) -> list[ProvenanceIssue]:
    text = page.read_text(encoding="utf-8")
    fm_text, body = split_frontmatter(text)
    if fm_text is None:
        return []  # no frontmatter — not a provenance-bearing page
    try:
        meta = yaml.safe_load(fm_text) or {}
    except yaml.YAMLError as e:  # noqa: BLE001
        return [ProvenanceIssue(page, "error", f"unparseable frontmatter: {e}")]
    if not isinstance(meta, dict):
        return []

    issues: list[ProvenanceIssue] = []

    # (b) Content binding.
    declared = meta.get("content_sha256")
    if declared:
        actual = _body_hash(body)
        if declared != actual:
            issues.append(
                ProvenanceIssue(
                    page,
                    "error",
                    f"content_sha256 mismatch — body edited after stamping "
                    f"(declared {str(declared)[:12]}…, actual {actual[:12]}…). "
                    f"Re-validate against the pinned commit, then --write-provenance.",
                )
            )
    else:
        issues.append(
            ProvenanceIssue(
                page,
                "warn",
                "no content_sha256 — content not provenance-stamped "
                "(run --write-provenance after validating against the pinned commit).",
            )
        )

    # (a) Commit reachability.
    for source in meta.get("sources") or []:
        if not isinstance(source, dict):
            continue
        project = source.get("project")
        pin = str(source.get("pinned_commit", "")).strip()
        if not project or not pin:
            issues.append(
                ProvenanceIssue(page, "warn", f"source missing project/pinned_commit")
            )
            continue
        repo = _project_repo(project)
        if repo is None:
            issues.append(
                ProvenanceIssue(
                    page,
                    "warn",
                    f"{project}: no git checkout resolvable — commit checks skipped "
                    f"(packaged install?).",
                )
            )
            continue
        if pin.lower() in _MOVING_REFS:
            issues.append(
                ProvenanceIssue(
                    page,
                    "warn",
                    f"{project}: pinned to moving ref '{pin}', not a commit — re-pin to a sha.",
                )
            )
            continue
        if not _SHA_RE.match(pin):
            # A tag or other named ref: acceptable iff it resolves in the repo.
            if _git(repo, "rev-parse", "--verify", "--quiet", f"{pin}^{{commit}}").returncode != 0:
                issues.append(
                    ProvenanceIssue(
                        page, "error", f"{project}: pinned ref '{pin}' does not resolve."
                    )
                )
            continue
        if _git(repo, "cat-file", "-t", pin).stdout.strip() != "commit":
            issues.append(
                ProvenanceIssue(
                    page,
                    "error",
                    f"{project}: pinned_commit {pin[:12]}… is not a real commit "
                    f"(forged or unreachable).",
                )
            )
        elif _git(repo, "merge-base", "--is-ancestor", pin, "HEAD").returncode != 0:
            issues.append(
                ProvenanceIssue(
                    page,
                    "error",
                    f"{project}: pinned_commit {pin[:12]}… is not an ancestor of HEAD "
                    f"(stale or divergent pin).",
                )
            )
    return issues


def check_provenance(root: Path, *, strict: bool = False) -> int:
    """Verify every wiki/core page's provenance. Exit 1 on any ERROR (or, under
    --strict, any WARN); exit 0 otherwise."""
    if yaml is None:
        print("[provenance] PyYAML not importable — cannot parse frontmatter.", file=sys.stderr)
        return 1
    pages = sorted((root / "wiki" / "core").rglob("*.md"))
    all_issues: list[ProvenanceIssue] = []
    for page in pages:
        all_issues.extend(_check_page_provenance(page, root))

    errors = [i for i in all_issues if i.severity == "error"]
    warns = [i for i in all_issues if i.severity == "warn"]

    for issue in sorted(all_issues, key=lambda i: (i.severity != "error", str(i.page))):
        rel = issue.page.relative_to(root)
        tag = "ERROR" if issue.severity == "error" else "warn "
        print(f"[provenance] {tag} {rel}: {issue.message}", file=sys.stderr)

    print(
        f"[provenance] scanned {len(pages)} wiki/core pages — "
        f"{len(errors)} error(s), {len(warns)} warning(s).",
        file=sys.stderr,
    )
    if errors or (strict and warns):
        return 1
    return 0


def write_provenance(root: Path, only: Optional[list[Path]] = None) -> int:
    """Stamp `content_sha256` onto wiki/core pages that are *deliberately pinned* (at
    least one source on a real sha, not `main`). This is the signal check_provenance
    reads, so it asserts "this content was validated against its pinned commit" — only
    run it on pages you actually re-validated.

    `only` restricts stamping to an explicit page list (`--page`), the honest default for
    a targeted refresh. With no `--page`, every deliberately-pinned page is (re)stamped —
    a deliberate full re-pin after a validated sweep. Pages pinned to `main` are always
    skipped (they make no validation claim)."""
    if yaml is None:
        print("[provenance] PyYAML not importable — cannot parse frontmatter.", file=sys.stderr)
        return 1
    only_resolved = {p.resolve() for p in only} if only else None
    pages = sorted((root / "wiki" / "core").rglob("*.md"))
    stamped: list[Path] = []
    for page in pages:
        if only_resolved is not None and page.resolve() not in only_resolved:
            continue
        text = page.read_text(encoding="utf-8")
        fm_text, body = split_frontmatter(text)
        if fm_text is None:
            continue
        try:
            meta = yaml.safe_load(fm_text) or {}
        except yaml.YAMLError:
            continue
        if not isinstance(meta, dict):
            continue
        pins = [
            str(s.get("pinned_commit", "")).strip()
            for s in (meta.get("sources") or [])
            if isinstance(s, dict)
        ]
        if not any(_SHA_RE.match(p) for p in pins):
            continue  # not deliberately pinned — make no validation claim

        h = _body_hash(body)
        fm_lines = [ln for ln in fm_text.split("\n") if not ln.startswith("content_sha256:")]
        fm_lines.append(f"content_sha256: {h}")
        new_text = "---\n" + "\n".join(fm_lines) + "\n---\n" + body
        if new_text != text:
            page.write_text(new_text, encoding="utf-8")
            stamped.append(page)

    if stamped:
        for p in stamped:
            print(f"[provenance] stamped {p.relative_to(root)}", file=sys.stderr)
    print(f"[provenance] stamped {len(stamped)} deliberately-pinned page(s).", file=sys.stderr)
    return 0


# ---------------------------------------------------------------------------
# Citation-path check (--check-citations)
# ---------------------------------------------------------------------------
# The symbol audit and the citation paths are independent failure axes: a page can
# cite only live symbols while its `Project:relative/path` source citations
# point at a pre-refactor file layout (module → package moves, deleted files). This
# check resolves every citation — inline backticked `<project>:<path>` in the body
# and each `sources[].paths[]` entry in wiki frontmatter — against a real checkout.


def _sources_projects(root: Path) -> list[str]:
    """Project names from sources.yaml — the canonical set a citation may reference."""
    if yaml is None:
        return list(PROJECT_IMPORT)
    try:
        data = yaml.safe_load((root / "sources.yaml").read_text(encoding="utf-8")) or {}
        names = [p["name"] for p in data.get("projects", []) if isinstance(p, dict) and p.get("name")]
        return names or list(PROJECT_IMPORT)
    except Exception:  # noqa: BLE001
        return list(PROJECT_IMPORT)


def _project_tree(project: str, root: Path) -> Optional[tuple[Path, str]]:
    """A directory holding `project`'s source tree, tagged with how complete it is:

    - `("…", "repo")` — a full checkout: the installed package's enclosing git repo,
      a `sources/<project>/` clone, or a sibling clone. Every repo-relative path is
      checkable.
    - `("…", "package")` — a plain pip install (CI): the site-packages directory
      containing the imported package. Only paths under the package itself
      (`autoreduce/…`) are checkable; repo-level files (README.md, docs/) are not, and
      the caller must skip them rather than flag them.

    None when nothing is present — the caller downgrades to a warning."""
    repo = _project_repo(project)
    if repo is not None:
        return repo, "repo"
    for candidate in (root / "sources" / project, root.parent / project):
        if candidate.is_dir():
            return candidate, "repo"
    imp = PROJECT_IMPORT.get(project)
    if imp:
        try:
            mod = importlib.import_module(imp)
            return Path(mod.__file__).resolve().parent.parent, "package"
        except Exception:  # noqa: BLE001
            pass
    return None


def check_citations(root: Path) -> int:
    """Resolve every `Project:path` citation in skills/, wiki/core/, AGENTS.md and
    llms.txt against a checkout of the cited project. A path containing `...` is a
    deliberate abbreviation — only its concrete prefix is required to exist. Exit 1
    on any missing path; unresolvable project trees are warnings (packaged install
    with no clone), missing paths are errors."""
    projects = _sources_projects(root)
    cite_re = re.compile(
        r"`(" + "|".join(re.escape(p) for p in projects) + r"):([A-Za-z0-9_./\-]+?)`"
    )
    files = sorted((root / "skills").glob("*.md"))
    files += sorted((root / "wiki" / "core").rglob("*.md"))
    # Benchmark protocol docs + frozen prompt cards — but never runs/, whose
    # transcripts are historical data and may legitimately quote stale paths.
    files += sorted((root / "benchmarks").glob("*.md"))
    files += sorted((root / "benchmarks" / "prompts").glob("*.md"))
    files += [p for p in (root / "AGENTS.md", root / "llms.txt") if p.exists()]

    errors: list[str] = []
    warns: list[str] = []
    seen_missing_tree: set[str] = set()
    n_citations = 0
    n_skipped = 0

    def _check_one(rel_file: Path, project: str, cited: str) -> None:
        nonlocal n_citations, n_skipped
        n_citations += 1
        if project == "autoreduce_assistant":
            resolved: Optional[tuple[Path, str]] = (root, "repo")  # self-citations
        else:
            resolved = _project_tree(project, root)
        if resolved is None:
            if project not in seen_missing_tree:
                seen_missing_tree.add(project)
                warns.append(
                    f"{project}: no source tree resolvable (checkout or install) — "
                    f"its citations skipped."
                )
            n_skipped += 1
            return
        tree, kind = resolved
        concrete = cited.split("...")[0].rstrip("/")
        if not concrete:
            return
        if kind == "package":
            # Plain pip install: only package-internal paths exist on disk. Skip
            # repo-level citations (README.md, docs/) — a full checkout checks them.
            imp = PROJECT_IMPORT.get(project, "")
            if concrete.split("/")[0] != imp:
                n_skipped += 1
                return
        if not (tree / concrete).exists():
            errors.append(f"{rel_file}: `{project}:{cited}` — {concrete} not in {tree}")

    for f in files:
        text = f.read_text(encoding="utf-8")
        if IDIOM_SKIP_MARKER in text:
            continue
        rel = f.relative_to(root)
        fm_text, body = split_frontmatter(text)
        for m in cite_re.finditer(body if fm_text is not None else text):
            _check_one(rel, m.group(1), m.group(2))
        # Frontmatter sources[].paths[] make the same claim in structured form.
        if fm_text is not None and yaml is not None:
            try:
                meta = yaml.safe_load(fm_text) or {}
            except yaml.YAMLError:
                meta = {}
            if isinstance(meta, dict):
                for source in meta.get("sources") or []:
                    if not isinstance(source, dict):
                        continue
                    project = source.get("project")
                    if project not in projects:
                        continue
                    for path in source.get("paths") or []:
                        _check_one(rel, project, str(path))

    for w in warns:
        print(f"[citations] warn  {w}", file=sys.stderr)
    for e in errors:
        print(f"[citations] ERROR {e}", file=sys.stderr)
    print(
        f"[citations] scanned {len(files)} files, {n_citations} citation(s) "
        f"({n_skipped} skipped) — {len(errors)} missing path(s), {len(warns)} warning(s).",
        file=sys.stderr,
    )
    return 1 if errors else 0


# ---------------------------------------------------------------------------
# Code gate (--code / --file)
# ---------------------------------------------------------------------------
def validate_source(text: str) -> tuple[int, list[str], dict[str, str]]:
    """Resolve every alias-rooted symbol in raw Python `text` against the installed
    stack.

    Unlike the Markdown/scripts report (which writes a file and is keyed to a
    version baseline), this is a cheap, version-independent gate over a snippet or
    a single file the agent is *about to run* — the place a stale symbol
    actually crashes. Returns
    `(n_stale, report_lines, import_failed)`; `report_lines` is empty when every
    resolvable symbol resolves, and `import_failed` maps each root module that
    failed to import to a truncated first error — a broken/blocked stack is an
    environment problem, never counted as symbol staleness.
    """
    symbols = extract_symbols_code(text)
    lines: list[str] = []
    n_stale = 0
    import_failed: dict[str, str] = {}
    for sym in sorted(symbols, key=lambda s: s.text):
        res = resolve(sym)
        if res.status == "ok":
            continue
        if res.status == "import_failed":
            # The root module didn't import — an environment problem, not API
            # drift. Marking every symbol under it STALE conflates the two and
            # repeats the (often multi-paragraph) import error once per symbol.
            module = ALIAS_TO_MODULE[sym.alias]
            if module in OPTIONAL_MODULES:
                continue  # not installed, not required: nothing to judge against
            err = res.error or "import failed"
            if len(err) > 200:
                err = err[:200] + "…"
            import_failed.setdefault(module, err)
            continue
        n_stale += 1
        if res.status == "missing_attr":
            tail = ".".join(sym.chain[res.resolved_depth :])
            status = "not in the installed package " + (
                f"(missing `.{tail}`)" if tail else "(no such module)"
            )
        else:
            status = f"error ({res.error})"
        # `candidates` are fuzzy/cross-module name matches, NOT a verified rename map.
        # Present them as hints and point at the authoritative source.
        if res.candidates:
            hint = "closest live names: " + ", ".join(res.candidates) + " (verify)"
        else:
            hint = (
                "no close match — ground against skills/ or `dir()` of the live module"
            )
        lines.append(f"STALE  {sym.text}  —  {status}; {hint}")
    return n_stale, lines, import_failed


def run_code_gate(*, code: str | None, file: str | None) -> int:
    """Validate a snippet (`--code`) or a single `.py` file (`--file`) and return an
    exit code: 0 = all symbols resolve, 2 = at least one stale symbol (distinct from
    the report mode's 1), 3 (= INSTALL_IMPORT_FAILED) = the stack itself failed to
    import so no symbol judgement is possible. Self-contained — needs neither
    `sources.yaml` nor the baseline, only the installed library."""
    if code is not None:
        text, label = code, "<--code>"
    else:
        p = Path(file)  # type: ignore[arg-type]
        if not p.exists():
            print(f"[gate] file not found: {p}", file=sys.stderr)
            return 2
        text, label = p.read_text(encoding="utf-8"), str(p)

    text = mask_gate_off_regions(text)
    n_stale, report, import_failed = validate_source(text)

    # Idiom lint runs alongside symbol resolution: the gate must catch a wrong
    # *construction* as well as a dead *symbol*. Emit the
    # hits as `STALE-IDIOM` lines so the PreToolUse hook (which collects `STALE*`
    # stderr lines) surfaces them with the same deny path.
    idiom_hits = lint_idioms(text, python=not label.endswith(".md"))
    for hit in idiom_hits:
        report.append(
            f"STALE-IDIOM  {hit.rule.name}  —  {hit.rule.why_defunct}; "
            f"instead {hit.rule.replacement} ({hit.rule.citation})"
        )

    # Call-signature check: every symbol can resolve while a call still passes a
    # keyword the installed function does not take. Same `STALE*` prefix so the hook denies it too.
    call_issues = (
        check_call_signatures_markdown(text)
        if label.endswith(".md")
        else check_call_signatures(text)
    )
    for issue in call_issues:
        report.append(
            f"STALE-CALL  {issue.call}(...) line {issue.line_no}  —  {issue.problem}; "
            f"{issue.hint} (verify with inspect.signature)"
        )

    n_bad = n_stale + len(idiom_hits) + len(call_issues)
    if n_bad:
        print(
            f"[gate] {n_bad} stale PyAutoReduce reference(s) in {label} "
            f"({n_stale} symbol(s), {len(call_issues)} call(s), "
            f"{len(idiom_hits)} idiom(s)) — "
            f"fix against the live API before running:",
            file=sys.stderr,
        )
        for line in report:
            print("  " + line, file=sys.stderr)
        return 2
    if import_failed:
        print(
            f"[gate] cannot validate {label}: the PyAutoReduce install failed to import — "
            "an environment problem, not API drift:",
            file=sys.stderr,
        )
        for module, err in import_failed.items():
            print(f"  {module}: {err}", file=sys.stderr)
        print(
            "  Fix the environment first (skills/ar_setup_environment.md).",
            file=sys.stderr,
        )
        return INSTALL_IMPORT_FAILED
    print(
        f"[gate] {label}: all PyAutoReduce symbols, call arguments and idioms resolve.",
        file=sys.stderr,
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit PyAutoReduce API references in skills + wiki + scripts."
    )
    parser.add_argument(
        "--scope",
        choices=["instructions", "skills", "wiki", "scripts", "all"],
        default="all",
        help="instructions = AGENTS.md; all = instructions + skills + wiki + scripts.",
    )
    parser.add_argument("--out", default=None)
    parser.add_argument("--root", default=None)
    parser.add_argument(
        "--check-install",
        action="store_true",
        help="Check whether the PyAutoReduce install imports in the active interpreter and "
        "report its environment, versions, location, and likely install type.",
    )
    parser.add_argument(
        "--write-baseline",
        action="store_true",
        help="Snapshot the installed stack (versions + API-surface hash) to "
        "wiki/core/api_audit_baseline.json and exit. Re-pin after a deliberate upgrade.",
    )
    parser.add_argument(
        "--dump-symbols",
        action="store_true",
        help="Emit the installed stack's public API surface as Markdown (to --out, else "
        "stdout) and exit. Lets an agent on a harness without the code-gate hook check "
        "that a symbol exists; generated, never hand-maintained.",
    )
    parser.add_argument(
        "--check-version",
        action="store_true",
        help="Compare the installed stack against the committed baseline and exit "
        "(non-zero on drift). Cheap — no Markdown scan; safe at session start.",
    )
    parser.add_argument(
        "--lint-idioms",
        action="store_true",
        help="Scan skills/ + wiki/ + scripts/ for defunct API idioms from the deny-list "
        "(e.g. installing the unrelated PyPI `autoreduce`) and exit (0 clean, 1 hits). Self-contained; needs no "
        "installed stack. Catches dead constructions the symbol audit is blind to.",
    )
    parser.add_argument(
        "--check-provenance",
        action="store_true",
        help="Verify every wiki/core page's pinned_commit is a real, reachable commit "
        "(git mode) and that its content_sha256 still matches the body (git-free). Exit 1 "
        "on a forged/divergent pin or a stamped-but-edited page; 0 otherwise.",
    )
    parser.add_argument(
        "--write-provenance",
        action="store_true",
        help="Stamp content_sha256 onto deliberately-pinned wiki/core pages (run by the "
        "refresh after validating content against its pinned commit). Restrict to "
        "specific pages with --page; otherwise stamps every deliberately-pinned page.",
    )
    parser.add_argument(
        "--page",
        action="append",
        default=None,
        help="With --write-provenance, restrict stamping to this page (repeatable). The "
        "honest default for a targeted refresh — only stamp what you re-validated.",
    )
    parser.add_argument(
        "--check-citations",
        action="store_true",
        help="Resolve every `Project:path` source citation (inline + wiki frontmatter "
        "sources paths) against a checkout of the cited project and exit (0 ok, 1 "
        "missing). Catches pre-refactor path staleness the symbol audit is blind to.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="With --check-provenance, also fail on warnings (unpinned `main` refs, "
        "unstamped pages), not just errors.",
    )
    parser.add_argument(
        "--code",
        default=None,
        help="Validate a Python snippet's PyAutoReduce symbols against the installed stack "
        "and exit (0 ok, 2 stale). Version-independent gate for code about to run.",
    )
    parser.add_argument(
        "--file",
        default=None,
        help="Like --code, but validate a single .py file at any path (0 ok, 2 stale).",
    )
    args = parser.parse_args()

    if args.check_install:
        return check_installation()

    # Self-contained: reads the installed stack directly, needs no repo root.
    if args.dump_symbols:
        return dump_symbols(args.out)

    # Code-gate modes are self-contained: they resolve symbols straight against the
    # installed library, so they need neither `sources.yaml` nor the version baseline.
    if args.code is not None or args.file is not None:
        return run_code_gate(code=args.code, file=args.file)

    root = Path(args.root) if args.root else Path(__file__).resolve().parent.parent
    if not (root / "sources.yaml").exists():
        sys.exit(f"sources.yaml not found under {root}; pass --root.")

    # Idiom lint is self-contained (no installed stack, no Markdown symbol scan).
    if args.lint_idioms:
        return run_idiom_lint(root)

    # Provenance actions are self-contained too (frontmatter + optional git).
    if args.write_provenance:
        only = [Path(p) for p in args.page] if args.page else None
        return write_provenance(root, only=only)
    if args.check_provenance:
        return check_provenance(root, strict=args.strict)
    if args.check_citations:
        return check_citations(root)

    # Baseline actions short-circuit the (expensive) Markdown/script scan.
    if args.check_version:
        install_status = check_installation(verbose_ready=False)
        if install_status != INSTALL_READY:
            return install_status
        return check_version(root)
    if args.write_baseline:
        path = write_baseline(root)
        print(f"[baseline] wrote {path}", file=sys.stderr)
        return 0

    versions = gather_versions()

    files = select_files(root, args.scope)
    occurrences_by_file: dict[Path, dict[Symbol, set[str]]] = {}
    call_issues_by_file: dict[Path, list[CallIssue]] = {}
    all_symbols: set[Symbol] = set()
    skipped: list[Path] = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        # Opt-out parity with the code gate: a file that *documents* the API surface
        # (this skill's own meta-docs, intentional stale-symbol examples) carries the
        # `pyauto-api-gate: skip` marker so its examples aren't mistaken for real usage.
        if IDIOM_SKIP_MARKER in text:
            skipped.append(f)
            continue
        text = mask_gate_off_regions(text)
        # `.py` files (scripts scope) are code throughout; Markdown is split into
        # code/prose segments by extract_symbols.
        per_file = (
            extract_symbols_code(text) if f.suffix == ".py" else extract_symbols(text)
        )
        occurrences_by_file[f] = per_file
        all_symbols.update(per_file)
        file_call_issues = (
            check_call_signatures(text)
            if f.suffix == ".py"
            else check_call_signatures_markdown(text)
        )
        if file_call_issues:
            call_issues_by_file[f] = file_call_issues

    if skipped:
        print(
            f"[audit] skipped {len(skipped)} marker-opted-out file(s): "
            + ", ".join(str(p.relative_to(root)) for p in skipped),
            file=sys.stderr,
        )

    print(
        f"[audit] scanned {len(files)} files; {len(all_symbols)} unique symbols",
        file=sys.stderr,
    )

    resolutions: dict[Symbol, Resolution] = {
        sym: resolve(sym) for sym in sorted(all_symbols, key=lambda s: s.text)
    }

    # An optional package that is not installed leaves nothing to judge its symbols against.
    unjudged = {
        sym
        for sym, res in resolutions.items()
        if res.status == "import_failed" and ALIAS_TO_MODULE[sym.alias] in OPTIONAL_MODULES
    }
    if unjudged:
        print(
            f"[audit] {len(unjudged)} symbol(s) not checked, optional package not installed: "
            + ", ".join(sorted({ALIAS_TO_MODULE[s.alias] for s in unjudged})),
            file=sys.stderr,
        )
        resolutions = {s: r for s, r in resolutions.items() if s not in unjudged}
        for per_file in occurrences_by_file.values():
            for sym in unjudged:
                per_file.pop(sym, None)

    out_path = (
        Path(args.out)
        if args.out
        else (
            root
            / "autoassistant"
            / "audit"
            / f"skill_api_audit_{dt.date.today().isoformat()}.md"
        )
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    report = render_report(
        versions=versions,
        occurrences_by_file=occurrences_by_file,
        resolutions=resolutions,
        scope=args.scope,
        root=root,
        call_issues_by_file=call_issues_by_file,
    )
    out_path.write_text(report, encoding="utf-8")

    n_missing = sum(1 for r in resolutions.values() if r.status != "ok")
    n_call = sum(len(v) for v in call_issues_by_file.values())
    print(f"[audit] missing/broken: {n_missing}", file=sys.stderr)
    print(f"[audit] call-argument mismatches: {n_call}", file=sys.stderr)
    for f, issues in sorted(call_issues_by_file.items()):
        for issue in issues:
            print(
                f"  {f.relative_to(root)}:{issue.line_no}  {issue.call}  {issue.problem}",
                file=sys.stderr,
            )
    print(f"[audit] report written to {out_path}", file=sys.stderr)

    return 0 if n_missing == 0 and n_call == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

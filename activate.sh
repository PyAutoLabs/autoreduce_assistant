# Activate the Python environment that has PyAutoReduce installed.
#
# skills/ar_setup_environment.md creates a `.venv` inside this folder and installs
# PyAutoReduce into it from source. The distribution is `pyautoreduce`; the PyPI name
# `autoreduce` belongs to an unrelated project, so never install that.
#
# To use an environment that lives elsewhere, set AUTOREDUCE_VENV to its folder.
# Paths resolve relative to this file, so `source activate.sh` works from any directory.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
VENV="${AUTOREDUCE_VENV:-$HERE/.venv}"

if [ -f "$VENV/bin/activate" ]; then
    source "$VENV/bin/activate"
else
    echo "No environment found at $VENV." >&2
    echo "Create one with skills/ar_setup_environment.md, or set AUTOREDUCE_VENV." >&2
fi

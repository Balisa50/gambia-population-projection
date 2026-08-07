"""
Shared Matplotlib style, in two modes.

Default is dark and transparent, so figures blend into a dark site (the
portfolio) instead of showing as white blocks. Set the environment variable
``FIGSTYLE=print`` for the opposite: dark ink on an opaque white page, which is
what a PDF manuscript needs - the dark style is invisible on white paper.

Either way, import the module to apply the style globally and use ``FG`` for any
explicit foreground colour, so callers need not know which mode is active.
"""
import os

import matplotlib as mpl
from cycler import cycler

mpl.use("Agg")

PRINT = os.environ.get("FIGSTYLE", "").lower() == "print"

if PRINT:
    FG = "#111418"      # near-black ink
    MUTED = "#4a5259"
    GRID = "#d5dae0"
    EDGE = "#333a42"
    # Colour-blind-safe and legible in greyscale, for a printed page.
    CYCLE = ["#0072b2", "#d55e00", "#009e73", "#cc79a7", "#e69f00"]
    _PAPER = {
        "savefig.transparent": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "savefig.edgecolor": "white",
        "grid.alpha": 0.7,
        "savefig.bbox": "tight",
    }
else:
    FG = "#e6edf3"      # near-white foreground (text, key lines)
    MUTED = "#9aa4b2"
    GRID = "#262b36"
    EDGE = "#3a4150"
    # accent cycle matching the site: cyan, pink, violet, amber, green
    CYCLE = ["#22d3ee", "#f472b6", "#a78bfa", "#fbbf24", "#34d399"]
    _PAPER = {
        "savefig.transparent": True,
        "figure.facecolor": "none",
        "axes.facecolor": "none",
        "savefig.facecolor": "none",
        "savefig.edgecolor": "none",
        "grid.alpha": 0.5,
    }

mpl.rcParams.update({
    "text.color": FG,
    "axes.labelcolor": FG,
    "axes.titlecolor": FG,
    "axes.edgecolor": EDGE,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "legend.frameon": False,
    "legend.labelcolor": FG,
    "axes.prop_cycle": cycler(color=CYCLE),
    "font.size": 11,
    "axes.titlesize": 12,
    "figure.dpi": 130,
    **_PAPER,
})

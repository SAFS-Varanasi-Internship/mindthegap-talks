"""Build layout variants of poster.qmd that differ only in where the blocks go.

Splits the body of ../poster.qmd into its top-level blocks (by the {.section},
{.panel}, {.status} divs inside each column) and reassembles them into
alternative column arrangements, written next to poster.qmd as
poster-layout-<X>.qmd so they share _extensions/ and figures/.
Used to compare where the before/after centerpiece should sit.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "poster.qmd"
text = SRC.read_text()
yaml_end = text.index("\n---", 4) + 4
yaml, body = text[:yaml_end], text[yaml_end:]

lines = body.splitlines(keepends=True)
open_re = re.compile(r"^(:{3,})\s*\{")
close_re = re.compile(r"^(:{3,})\s*$")

# Collect top-level blocks inside each column of the outer row (depth 2).
blocks, depth, cur, in_code = [], 0, None, False
for ln in lines:
    if ln.startswith("```"):
        in_code = not in_code
    if not in_code and open_re.match(ln):
        depth += 1
        if depth == 3:
            cur = [ln]
            continue
    elif not in_code and close_re.match(ln):
        if depth == 3 and cur is not None:
            cur.append(ln)
            blocks.append("".join(cur))
            cur = None
            depth -= 1
            continue
        depth -= 1
    if cur is not None:
        cur.append(ln)


def key(b):
    m = re.search(r'title="([^"]+)"', b.splitlines()[0])
    return m.group(1) if m else b.splitlines()[0]


B = {}
names = {
    "Why it matters": "why", "Before:": "before", "After:": "after", "Not solved yet": "notsolved",
    "Next": "next", "An autoencoder": "ae", "Hide observed": "fourpanel", "Code & references": "refs",
    "A pipeline": "pipeline", "Store the data": "s1", "From bundle": "s5", "Fake clouds": "s2leak",
    "Which [train": "s2split", "How much": "s2data", "Tiles [at least": "s3", "Train the globe": "s4",
}
for b in blocks:
    k = key(b)
    for prefix, n in names.items():
        if k.startswith(prefix):
            B[n] = b
missing = set(names.values()) - set(B)
assert not missing, missing

GAP = "\n```{=typst}\n#v(0.35in)\n```\n\n"


def col(*parts):
    out = "::: {.col}\n\n"
    for p in parts:
        out += (GAP if p == "|" else B[p] + "\n")
    return out + ":::\n\n"


def row(widths, *cols, gutter="0.8in"):
    return f':::: {{.row widths="{widths}" gutter="{gutter}"}}\n\n' + "".join(cols) + "::::\n"


def pair(a, b, widths="1,1", gutter="0.6in"):
    """Two blocks side by side (for the before/after band)."""
    return f':::: {{.row widths="{widths}" gutter="{gutter}"}}\n::: {{.col}}\n{B[a]}:::\n::: {{.col}}\n{B[b]}:::\n::::\n\n'


layouts = {
    "A-left": row("16,12,12,12,12",
                  col("why", "before", "after", "notsolved", "|", "next"),
                  col("ae", "fourpanel", "refs"),
                  col("pipeline", "s1", "s5"),
                  col("s2leak", "s2split"),
                  col("s2data", "s3", "s4")),
    "B-center": row("12,12,16,12,12",
                    col("why", "ae", "fourpanel"),
                    col("pipeline", "s1", "s5"),
                    col("before", "after", "notsolved", "|", "next"),
                    col("s2leak", "s2split"),
                    col("s2data", "s3", "s4", "refs")),
    "C-right": row("12,12,12,12,16",
                   col("why", "ae", "fourpanel"),
                   col("pipeline", "s1", "s5"),
                   col("s2leak", "s2split"),
                   col("s2data", "s3", "s4"),
                   col("before", "after", "notsolved", "|", "next", "|", "refs")),
}
# D: before/after side by side as a wide band over the first two columns.
band = pair("before", "after")
layouts["D-band"] = row("28,12,12,12",
                        "::: {.col}\n\n" + band
                        + row("1,1", col("why", "notsolved", "|", "next", "|", "refs"), col("ae", "fourpanel"))
                        + ":::\n\n",
                        col("pipeline", "s1", "s5"),
                        col("s2leak", "s2split"),
                        col("s2data", "s3", "s4"))

for name, b in layouts.items():
    (HERE.parent / f"poster-layout-{name}.qmd").write_text(yaml + "\n" + b)
    print("wrote", f"poster-layout-{name}.qmd")

"""Charts for the README."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pipeline.config import REPORTS

INK, MUTED, GRID, GREY = "#191919", "#666666", "#e7e7e7", "#b0b0b0"
MIX = [  # source, label, colour (bottom of the stack first)
    ("nuclear", "Nuclear", "#257de0"),
    ("wind", "Wind", "#f47230"),
    ("hydro", "Hydro", "#00b894"),
    ("bioenergy_other", "Bioenergy, solar, other", "#f2a600"),
    ("fossil", "Fossil", "#ee7fac"),
]


def _axes(title, subtitle):
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    fig.subplots_adjust(left=0.07, right=0.77, top=0.82, bottom=0.12)
    fig.text(0.07, 0.94, title, fontsize=14, fontweight="bold", color=INK)
    fig.text(0.07, 0.88, subtitle, fontsize=10, color=MUTED)
    fig.text(0.07, 0.02, "Data: Our World in Data (Ember, Energy Institute)", fontsize=8, color=MUTED)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=MUTED, labelsize=9)
    return fig, ax


def _spread(values, gap):
    """Move labels apart so that they never overlap."""
    placed = {}
    last = float("-inf")
    for key, value in sorted(values.items(), key=lambda kv: kv[1]):
        last = max(value, last + gap)
        placed[key] = last
    return placed


def intensity_chart(yearly):
    fig, ax = _axes("Finland's electricity is now far cleaner than in 2000",
                    "Carbon intensity of electricity generation, g CO₂-equivalent per kWh")
    wide = yearly.pivot(index="year", columns="country", values="carbon_intensity")
    for country in wide:
        focus = country == "Finland"
        ax.plot(wide.index, wide[country], color="#257de0" if focus else GREY,
                linewidth=2.4 if focus else 1.5, zorder=3 if focus else 2)
    top = wide.max().max() * 1.05
    # Norway and Iceland end at almost the same value, so they share one label.
    ends = {"Norway, Iceland": wide["Norway"].iloc[-1]}
    ends.update({c: wide[c].iloc[-1] for c in ("Sweden", "Finland", "Denmark")})
    for label, y in _spread(ends, top * 0.05).items():
        focus = label == "Finland"
        ax.text(wide.index.max() + 0.6, y - top * 0.02, f"{label} {ends[label]:.0f}", va="center",
                fontsize=9.5, color=INK if focus else MUTED, fontweight="bold" if focus else "normal")
    ax.set_ylim(0, top)
    ax.set_xlim(wide.index.min(), wide.index.max() + 0.3)
    fig.savefig(REPORTS / "carbon_intensity.png")
    plt.close(fig)


def finland_mix_chart(generation):
    fig, ax = _axes("Wind and nuclear replaced fossil power in Finland",
                    "Electricity generation in Finland by source, TWh")
    fin = generation[generation["country"] == "Finland"]
    wide = fin.pivot(index="year", columns="source", values="twh")
    wide["bioenergy_other"] += wide["solar"]  # solar is about 1 TWh: too thin to draw
    series = [wide[key] for key, _, _ in MIX]
    ax.stackplot(wide.index, series, colors=[c for _, _, c in MIX],
                 edgecolor="white", linewidth=1.2)
    base, middles = 0, {}
    for (key, _, _), values in zip(MIX, series):
        middles[key] = base + values.iloc[-1] / 2
        base += values.iloc[-1]
    places = _spread(middles, 5)
    for key, label, colour in MIX:
        ax.plot([wide.index.max() + 0.7], [places[key]], "s", color=colour, markersize=7, clip_on=False)
        ax.text(wide.index.max() + 1.2, places[key], f"{label} {wide[key].iloc[-1]:.0f}",
                va="center", fontsize=9.5, color=INK)
    ax.set_xlim(wide.index.min(), wide.index.max())
    ax.set_ylim(0, 95)
    fig.savefig(REPORTS / "finland_mix.png")
    plt.close(fig)

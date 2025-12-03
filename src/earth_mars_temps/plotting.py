from __future__ import annotations

import datetime as dt
from typing import Optional, Tuple, Dict, Any

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import gaussian_kde


def c_to_f(c: float) -> float:
    return c * 9.0 / 5.0 + 32.0


def generate_synthetic_distributions(
    n_samples: int = 10000,
    earth_mean_c: float = 15.0,
    earth_std_c: float = 25.0,
    mars_mean_c: float = -63.0,
    mars_std_c: float = 30.0,
) -> Tuple[np.ndarray, np.ndarray]:
    earth = np.clip(
        np.random.normal(earth_mean_c, earth_std_c, n_samples),
        -89.2,
        56.7,
    )
    mars = np.clip(
        np.random.normal(mars_mean_c, mars_std_c, n_samples),
        -143.0,
        20.0,
    )
    return earth, mars


def _add_secondary_f_axis(ax: plt.Axes) -> None:
    def c_to_f_axis(x):
        return c_to_f(x)

    def f_to_c_axis(x):
        return (x - 32.0) * 5.0 / 9.0

    secax = ax.secondary_xaxis("top", functions=(c_to_f_axis, f_to_c_axis))
    secax.set_xlabel("Temperature (°F)")


def _overlay_kde(ax: plt.Axes, data: np.ndarray, color: str, label: str) -> None:
    try:
        kde = gaussian_kde(data)
        xs = np.linspace(data.min(), data.max(), 300)
        ax.plot(xs, kde(xs), color=color, linewidth=1.2, alpha=0.9, label=f"{label} KDE")
    except Exception:
        # KDE is optional; if it fails, skip silently
        pass


def plot_distributions_with_observations(
    earth: np.ndarray,
    mars: np.ndarray,
    earth_mean_c: float,
    mars_mean_c: float,
    mpls_obs: Dict[str, Any],
    mars_obs: Dict[str, Any],
    output_path: str,
    now_utc_iso: str,
) -> None:
    fig, ax = plt.subplots(figsize=(10, 6), dpi=144)

    bins = 50
    ax.hist(earth, bins=bins, color="skyblue", alpha=0.6, label="Earth (synthetic)", density=True, edgecolor="black")
    ax.hist(mars, bins=bins, color="indianred", alpha=0.6, label="Mars (synthetic)", density=True, edgecolor="black")

    # Means
    ax.axvline(earth_mean_c, color="blue", linestyle="--", linewidth=1.8, label=f"Earth mean ({earth_mean_c:.0f}°C)")
    ax.axvline(mars_mean_c, color="red", linestyle="--", linewidth=1.8, label=f"Mars mean ({mars_mean_c:.0f}°C)")

    # Optional KDE overlays
    _overlay_kde(ax, earth, color="blue", label="Earth")
    _overlay_kde(ax, mars, color="red", label="Mars")

    # Real observations: Minneapolis
    m_high = mpls_obs.get("high_c")
    m_low = mpls_obs.get("low_c")
    if m_high is not None:
        ax.axvline(m_high, color="#005f73", linestyle="-.", linewidth=2.0, label=f"MPLS high ({m_high:.1f}°C)")
    if m_low is not None:
        ax.axvline(m_low, color="#0a9396", linestyle=":", linewidth=2.0, label=f"MPLS low ({m_low:.1f}°C)")

    # Real observations: Curiosity
    c_high = mars_obs.get("high_c")
    c_low = mars_obs.get("low_c")
    if c_high is not None:
        ax.axvline(c_high, color="#9b2226", linestyle="-.", linewidth=2.0, label=f"Curiosity high ({c_high:.1f}°C)")
    if c_low is not None:
        ax.axvline(c_low, color="#ae2012", linestyle=":", linewidth=2.0, label=f"Curiosity low ({c_low:.1f}°C)")

    ax.set_title("Overlapping Temperature Distributions: Earth vs. Mars")
    ax.set_xlabel("Temperature (°C)")
    ax.set_ylabel("Probability Density")
    ax.set_xlim(-150, 60)
    ax.grid(True, axis="y", linestyle="--", alpha=0.7)

    # Citations caption inside the figure
    caption = "Data: NWS KMSP; NASA MSL/REMS. See README for details."
    ax.text(
        0.01,
        -0.14,
        caption,
        transform=ax.transAxes,
        fontsize=9,
        color="#333333",
        va="top",
        ha="left",
    )

    # Legend
    ax.legend(loc="upper left", fontsize=9, ncols=2)

    # Secondary °F axis
    _add_secondary_f_axis(ax)

    # Embed metadata (citations and timestamps)
    description_lines = [
        "Citations:",
        f"Minneapolis source: {mpls_obs.get('source_url')} (label: {mpls_obs.get('source_label')})",
        f"Curiosity source: {mars_obs.get('source_url')} (label: {mars_obs.get('source_label')})",
        f"Generated at (UTC): {now_utc_iso}",
        f"Minneapolis fallback: {mpls_obs.get('used_fallback')}",
        f"Curiosity fallback: {mars_obs.get('used_fallback')}",
    ]
    metadata = {
        "Description": " | ".join(description_lines),
        "Title": "Earth vs. Mars Temperature Distributions (with real observations)",
        "Author": "nkllon",
        "Source": "NWS KMSP; NASA MSL/REMS",
        "CreationTime": now_utc_iso,
    }

    fig.tight_layout()
    fig.savefig(output_path, metadata=metadata)
    plt.close(fig)



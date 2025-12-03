from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Dict, Any

import numpy as np
import typer

from .data_sources import fetch_minneapolis_high_low, fetch_curiosity_high_low
from .plotting import generate_synthetic_distributions, plot_distributions_with_observations
from .ontology import write_static_ontology, write_run_provenance


app = typer.Typer(add_completion=False)


@app.command()
def run(
    output_dir: str = "figures",
    ontology_dir: str = "ontology",
    seed: int = 42,
    n_samples: int = 10000,
):
    np.random.seed(seed)

    # Synthetic parameters
    earth_mean = 15.0
    earth_std = 25.0
    mars_mean = -63.0
    mars_std = 30.0

    earth, mars = generate_synthetic_distributions(
        n_samples=n_samples,
        earth_mean_c=earth_mean,
        earth_std_c=earth_std,
        mars_mean_c=mars_mean,
        mars_std_c=mars_std,
    )

    now_utc_iso = dt.datetime.utcnow().replace(tzinfo=dt.timezone.utc).isoformat()

    # Fetch real observations
    mpls = fetch_minneapolis_high_low()
    mars_obs = fetch_curiosity_high_low()

    mpls_dict: Dict[str, Any] = {
        "high_c": mpls.high_c,
        "low_c": mpls.low_c,
        "high_time": mpls.high_time,
        "low_time": mpls.low_time,
        "source_url": mpls.source_url,
        "source_label": mpls.source_label,
        "used_fallback": mpls.used_fallback,
    }
    mars_dict: Dict[str, Any] = {
        "high_c": mars_obs.high_c,
        "low_c": mars_obs.low_c,
        "high_time": mars_obs.high_time,
        "low_time": mars_obs.low_time,
        "source_url": mars_obs.source_url,
        "source_label": mars_obs.source_label,
        "used_fallback": mars_obs.used_fallback,
    }

    # Plot
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    figure_path = str(Path(output_dir) / "earth_mars_temps.png")
    plot_distributions_with_observations(
        earth=earth,
        mars=mars,
        earth_mean_c=earth_mean,
        mars_mean_c=mars_mean,
        mpls_obs=mpls_dict,
        mars_obs=mars_dict,
        output_path=figure_path,
        now_utc_iso=now_utc_iso,
    )

    # Ontology and provenance
    Path(ontology_dir).mkdir(parents=True, exist_ok=True)
    write_static_ontology(Path(ontology_dir) / "earth_mars_temperature.ttl")
    write_run_provenance(
        path=Path(ontology_dir) / "provenance-run.ttl",
        now_utc_iso=now_utc_iso,
        mpls_obs=mpls_dict,
        mars_obs=mars_dict,
        figure_path=figure_path,
    )

    typer.echo("Figure written to: " + figure_path)
    typer.echo("Ontology written to: " + str(Path(ontology_dir) / "earth_mars_temperature.ttl"))
    typer.echo("Provenance written to: " + str(Path(ontology_dir) / "provenance-run.ttl"))


if __name__ == "__main__":
    app()



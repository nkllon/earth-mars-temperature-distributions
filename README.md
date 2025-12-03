### Earth vs. Mars Temperature Distributions

Synthetic distributions for Earth and Mars overlaid with recent real observations (Minneapolis via NWS KMSP; Mars via Curiosity MSL/REMS). The figure includes visible citations and embedded metadata. A TTL ontology and run-specific provenance are written describing sources and derivations.

#### Data sources
- Minneapolis observations: `https://api.weather.gov/stations/KMSP/observations?limit=48` (NWS). We compute a recent high and low from the latest ~24–48 hours. A `User-Agent` header is provided per API guidance.
- Mars Curiosity (MSL/REMS) weather: `https://mars.nasa.gov/rss/api/?feed=weather&category=msl&feedtype=json`. If this feed is unavailable, we fall back to narrative values for demonstration: 30°F high and −100°F low (converted to °C), recorded in provenance.

#### What gets generated
- `figures/earth_mars_temps.png` — Histograms of synthetic Earth/Mars distributions with:
  - Real vertical markers for Minneapolis high/low and Curiosity high/low
  - Caption inside the figure: “Data: NWS KMSP; NASA MSL/REMS. See README for details.”
  - Embedded PNG metadata including precise citation URLs and access timestamps
- `ontology/earth_mars_temperature.ttl` — Static ontology (classes, properties, prefixes)
- `ontology/provenance-run.ttl` — Run-specific provenance linking datasets, computed observations, and figure output

#### Requirements
- Python 3.10+
- [uv](https://github.com/astral-sh/uv) for dependency management
- Internet access (for fetching data)

#### Setup and run (uv)
```bash
cd /Users/lou/earth-mars-temps
uv sync
uv run earth-mars-temps
```
This will fetch recent observations (with graceful fallback if feeds are unavailable), generate the figure with citations, and write TTL files.

#### Development
Key modules:
- `src/earth_mars_temps/data_sources.py` — Fetchers for NWS (KMSP) and Curiosity (MSL/REMS) with conversions and fallbacks.
- `src/earth_mars_temps/plotting.py` — Synthetic distributions, overlays, labels, caption, and PNG metadata.
- `src/earth_mars_temps/ontology.py` — Static ontology + run-specific provenance TTL.
- `src/earth_mars_temps/main.py` — Orchestration CLI (`typer`).

#### License
MIT — see `LICENSE`.



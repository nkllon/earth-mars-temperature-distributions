from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass
from typing import Optional, Tuple, Dict, Any, List

import pandas as pd
import requests


NWS_KMSP_URL = "https://api.weather.gov/stations/KMSP/observations?limit=48"
MSL_REMS_URL = "https://mars.nasa.gov/rss/api/?feed=weather&category=msl&feedtype=json"

NWS_USER_AGENT = "nkllon-earth-mars-temps (github.com/nkllon/earth-mars-temperature-distributions)"


def fahrenheit_to_celsius(f: float) -> float:
    return (f - 32.0) * 5.0 / 9.0


@dataclass
class RealObservation:
    high_c: Optional[float]
    low_c: Optional[float]
    high_time: Optional[str]
    low_time: Optional[str]
    source_url: str
    source_label: str
    used_fallback: bool


def _safe_float(value: Any) -> Optional[float]:
    try:
        if value is None:
            return None
        return float(value)
    except Exception:
        return None


def fetch_minneapolis_high_low() -> RealObservation:
    """
    Fetch recent Minneapolis (KMSP) observations and compute a recent high/low (approx last 24–48h).
    Returns temperatures in °C with timestamps. Gracefully handles API issues.
    """
    headers = {"User-Agent": NWS_USER_AGENT, "Accept": "application/geo+json"}
    try:
        resp = requests.get(NWS_KMSP_URL, headers=headers, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        features: List[Dict[str, Any]] = data.get("features", [])
        records: List[Tuple[pd.Timestamp, Optional[float]]] = []
        for feat in features:
            props = feat.get("properties", {}) or {}
            ts = props.get("timestamp")
            temp_obj = props.get("temperature") or {}
            temp_c = _safe_float(temp_obj.get("value"))
            if ts is None:
                continue
            try:
                t = pd.to_datetime(ts, utc=True)
            except Exception:
                continue
            records.append((t, temp_c))

        if not records:
            raise ValueError("No observations parsed")

        df = pd.DataFrame(records, columns=["time", "temp_c"]).dropna(subset=["temp_c"])
        if df.empty:
            raise ValueError("No temperature values available")

        # Keep last 48 hours; compute recent high/low
        now = pd.Timestamp.utcnow()
        window_start = now - pd.Timedelta(hours=48)
        df_recent = df[df["time"] >= window_start]
        if df_recent.empty:
            df_recent = df

        idx_max = df_recent["temp_c"].idxmax()
        idx_min = df_recent["temp_c"].idxmin()

        high_c = float(df_recent.loc[idx_max, "temp_c"])
        low_c = float(df_recent.loc[idx_min, "temp_c"])
        high_time = df_recent.loc[idx_max, "time"].isoformat()
        low_time = df_recent.loc[idx_min, "time"].isoformat()

        return RealObservation(
            high_c=high_c,
            low_c=low_c,
            high_time=high_time,
            low_time=low_time,
            source_url=NWS_KMSP_URL,
            source_label="NWS KMSP observations",
            used_fallback=False,
        )
    except Exception:
        # Fallback to narrative-like values as None (we only fallback to narrative for Mars)
        return RealObservation(
            high_c=None,
            low_c=None,
            high_time=None,
            low_time=None,
            source_url=NWS_KMSP_URL,
            source_label="NWS KMSP observations",
            used_fallback=True,
        )


def fetch_curiosity_high_low() -> RealObservation:
    """
    Fetch recent Curiosity (MSL/REMS) weather. If unavailable, fallback to narrative:
    High ~ 30°F, Low ~ -100°F (converted to °C).
    """
    try:
        resp = requests.get(MSL_REMS_URL, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        # API shape historically includes "soles" (list of dicts) with "max_temp" and "min_temp"
        soles = data.get("soles") or data.get("sols") or []
        highs: List[Tuple[pd.Timestamp, float]] = []
        lows: List[Tuple[pd.Timestamp, float]] = []
        for s in soles:
            # Some feeds provide temps in °C as "max_temp", "min_temp"
            max_c = _safe_float(s.get("max_temp"))
            min_c = _safe_float(s.get("min_temp"))
            # Parse terrestrial_date if present
            date_str = s.get("terrestrial_date") or s.get("First_UTC") or s.get("UTC")
            try:
                t = pd.to_datetime(date_str, utc=True) if date_str else pd.Timestamp.utcnow()
            except Exception:
                t = pd.Timestamp.utcnow()
            if max_c is not None:
                highs.append((t, float(max_c)))
            if min_c is not None:
                lows.append((t, float(min_c)))

        if not highs and not lows:
            raise ValueError("No Curiosity temps found")

        high_c = max(highs, key=lambda x: x[1])[1] if highs else None
        low_c = min(lows, key=lambda x: x[1])[1] if lows else None
        high_time = max(highs, key=lambda x: x[1])[0].isoformat() if highs else None
        low_time = min(lows, key=lambda x: x[1])[0].isoformat() if lows else None

        return RealObservation(
            high_c=high_c,
            low_c=low_c,
            high_time=high_time,
            low_time=low_time,
            source_url=MSL_REMS_URL,
            source_label="NASA MSL/REMS",
            used_fallback=False,
        )
    except Exception:
        high_f = 30.0
        low_f = -100.0
        return RealObservation(
            high_c=fahrenheit_to_celsius(high_f),
            low_c=fahrenheit_to_celsius(low_f),
            high_time=None,
            low_time=None,
            source_url=MSL_REMS_URL,
            source_label="NASA MSL/REMS (fallback narrative values)",
            used_fallback=True,
        )



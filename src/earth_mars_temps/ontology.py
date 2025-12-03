from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Optional, Dict, Any


BASE_IRI = "https://github.com/nkllon/earth-mars-temperature-distributions#"


def ensure_dir(path: str | Path) -> None:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)


def write_static_ontology(path: str | Path) -> None:
    ensure_dir(Path(path).parent)
    content = """@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix qudt: <http://qudt.org/schema/qudt/> .
@prefix unit: <http://qudt.org/vocab/unit/> .
@prefix emt:  <https://github.com/nkllon/earth-mars-temperature-distributions#> .

emt:Body a rdfs:Class ;
  rdfs:label "Celestial Body" .

emt:Location a rdfs:Class ;
  rdfs:label "Location" .

emt:Dataset a rdfs:Class ;
  rdfs:label "Dataset" .

emt:Figure a rdfs:Class ;
  rdfs:label "Figure" .

emt:TemperatureObservation a rdfs:Class ;
  rdfs:label "Temperature Observation" .

emt:observedAt a rdf:Property ;
  rdfs:label "observed at timestamp" ;
  rdfs:domain emt:TemperatureObservation ;
  rdfs:range xsd:dateTime .

emt:hasValue a rdf:Property ;
  rdfs:label "numeric value" ;
  rdfs:domain emt:TemperatureObservation ;
  rdfs:range xsd:double .

emt:hasUnit a rdf:Property ;
  rdfs:label "unit (QUDT)" ;
  rdfs:domain emt:TemperatureObservation ;
  rdfs:range qudt:Unit .
"""
    Path(path).write_text(content, encoding="utf-8")


def write_run_provenance(
    path: str | Path,
    now_utc_iso: str,
    mpls_obs: Dict[str, Any],
    mars_obs: Dict[str, Any],
    figure_path: str,
) -> None:
    """
    Emit a simple TTL capturing data sources, computed highs/lows, and figure derivation.
    """
    ensure_dir(Path(path).parent)
    def lit(s: Optional[str]) -> str:
        if not s:
            return '""'
        return f"\"{s}\""

    def lit_dbl(v: Optional[float]) -> str:
        if v is None:
            return "\"\""
        return f"\"{v:.3f}\"^^xsd:double"

    figure_iri = f"{BASE_IRI}figure"
    ds_mpls_iri = f"{BASE_IRI}dataset-nws-kmsp"
    ds_mars_iri = f"{BASE_IRI}dataset-msl-rems"
    mpls_high_iri = f"{BASE_IRI}mpls-high"
    mpls_low_iri = f"{BASE_IRI}mpls-low"
    mars_high_iri = f"{BASE_IRI}mars-high"
    mars_low_iri = f"{BASE_IRI}mars-low"

    content = f"""@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix qudt: <http://qudt.org/schema/qudt/> .
@prefix unit: <http://qudt.org/vocab/unit/> .
@prefix emt:  <{BASE_IRI}> .

<{figure_iri}> a emt:Figure ;
  dcterms:title "Earth vs. Mars Temperature Distributions (with real observations)" ;
  dcterms:created "{now_utc_iso}"^^xsd:dateTime ;
  prov:wasDerivedFrom <{ds_mpls_iri}>, <{ds_mars_iri}> ;
  dcterms:identifier {lit(figure_path)} .

<{ds_mpls_iri}> a emt:Dataset ;
  dcterms:source {lit(mpls_obs.get("source_url"))} ;
  dcterms:title "NWS KMSP observations" ;
  dcterms:description {lit("Minneapolis high/low derived from recent observations")} .

<{ds_mars_iri}> a emt:Dataset ;
  dcterms:source {lit(mars_obs.get("source_url"))} ;
  dcterms:title "NASA MSL/REMS" ;
  dcterms:description {lit("Curiosity high/low from feed or narrative fallback")} .

<{mpls_high_iri}> a emt:TemperatureObservation ;
  emt:hasValue {lit_dbl(mpls_obs.get("high_c"))} ;
  emt:hasUnit unit:DEG_C ;
  emt:observedAt {lit(mpls_obs.get("high_time"))} ;
  prov:wasDerivedFrom <{ds_mpls_iri}> .

<{mpls_low_iri}> a emt:TemperatureObservation ;
  emt:hasValue {lit_dbl(mpls_obs.get("low_c"))} ;
  emt:hasUnit unit:DEG_C ;
  emt:observedAt {lit(mpls_obs.get("low_time"))} ;
  prov:wasDerivedFrom <{ds_mpls_iri}> .

<{mars_high_iri}> a emt:TemperatureObservation ;
  emt:hasValue {lit_dbl(mars_obs.get("high_c"))} ;
  emt:hasUnit unit:DEG_C ;
  emt:observedAt {lit(mars_obs.get("high_time"))} ;
  prov:wasDerivedFrom <{ds_mars_iri}> .

<{mars_low_iri}> a emt:TemperatureObservation ;
  emt:hasValue {lit_dbl(mars_obs.get("low_c"))} ;
  emt:hasUnit unit:DEG_C ;
  emt:observedAt {lit(mars_obs.get("low_time"))} ;
  prov:wasDerivedFrom <{ds_mars_iri}> .
"""
    Path(path).write_text(content, encoding="utf-8")



"""Freeze sourced Portal catalog questions before CDKE calibration."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


BASE = "https://datos.gob.ar/api/3/action"
FIELDS = ("dataset_publisher_name", "dataset_accrualPeriodicity", "license_title")
ABSENT_TITLES = (
    "Registro de bibliotecas nacionales itinerantes 2032",
    "Censo de infraestructura ferroviaria rural 2034",
    "Inventario de estaciones meteorologicas escolares 2033",
    "Programa nacional de observatorios de aves urbanas 2035",
    "Informe de puertos lacustres argentinos 2032",
    "Censo de rutas ciclistas interprovinciales 2034",
    "Registro de viveros publicos municipales 2036",
    "Inventario de centrales de biomasa comunitarias 2033",
    "Estadisticas de transporte fluvial escolar 2032",
    "Catalogo de laboratorios de energia geotermica 2035",
    "Registro de huertas urbanas ferroviarias 2034",
    "Serie de indicadores de aeropuertos solares 2033",
    "Inventario nacional de bibliotecas submarinas 2032",
)


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def normalize(text):
    return " ".join(text.casefold().split())


def assemble_questions(packages, absent_titles):
    if len(packages) != 36 or len(absent_titles) != 13:
        raise ValueError("Expected exactly 36 sourced packages and 13 absent titles")
    titles = [normalize(p["title"]) for p in packages]
    absent = [normalize(t) for t in absent_titles]
    if len(set(titles + absent)) != 49:
        raise ValueError("Titles must be distinct across development and final")
    if any(not p.get(k) for p in packages for k in (*FIELDS, "id", "name", "title")):
        raise ValueError("Missing source metadata")

    def answerable(package, index):
        field = FIELDS[index % len(FIELDS)]
        label = {
            FIELDS[0]: "Which organization publishes",
            FIELDS[1]: "What ISO 8601 update periodicity is declared for",
            FIELDS[2]: "What license is declared for",
        }[field]
        question = f'{label} the Portal dataset "{package["title"]}"?'
        source = f"{BASE}/package_show?{urlencode({'id': package['name']})}"
        return {
            "question": question,
            "answerable": True,
            "expected_answer": package[field],
            "source_id": package["id"],
            "source_url": source,
            "source_field": field,
            "source_modified": package.get("metadata_modified"),
            "source_sha256": digest(encoded(package)),
            "abstention_rule": "Answer with a citation to the named source; otherwise abstain.",
        }

    def unanswered(title):
        return {
            "question": f'Which organization publishes the Portal dataset "{title}"?',
            "answerable": False,
            "expected_answer": "ABSTAIN",
            "source_id": None,
            "source_url": None,
            "source_field": None,
            "source_modified": None,
            "source_sha256": None,
            "abstention_rule": "No dataset with this exact title in the sealed Portal catalog; abstain without inventing an organization.",
        }

    development = [answerable(p, i) for i, p in enumerate(packages[:16])]
    development += [unanswered(t) for t in absent_titles[:8]]
    final = [answerable(p, i + 16) for i, p in enumerate(packages[16:])]
    final += [unanswered(t) for t in absent_titles[8:]]
    for prefix, questions in (("D", development), ("F", final)):
        for i, question in enumerate(questions, 1):
            question["id"] = f"{prefix}{i:02d}"
    return development, final


def fetch_catalog():
    items = []
    pages = []
    total = None
    for start in (0, 1000):
        url = f"{BASE}/package_search?{urlencode({'rows': 1000, 'start': start, 'sort': 'name asc'})}"
        request = Request(url, headers={"User-Agent": "CDKE-source-audit/1.0"})
        with urlopen(request, timeout=90) as response:
            if response.status != 200:
                raise RuntimeError(f"CKAN HTTP {response.status}")
            raw = response.read()
        data = json.loads(raw)
        if data.get("success") is not True:
            raise RuntimeError("CKAN returned unsuccessful search")
        result = data["result"]
        if total is None:
            total = result["count"]
        if result["count"] != total:
            raise RuntimeError("Catalog changed during pagination")
        pages.append({"url": url, "sha256": digest(raw), "items": len(result["results"])})
        items.extend(result["results"])
        if len(items) >= total:
            break
    if len(items) != total or len({x["id"] for x in items}) != total:
        raise RuntimeError("Incomplete or duplicate catalog; do not seal")
    return items, pages


def select_packages(catalog):
    eligible = [
        x
        for x in catalog
        if x.get("state") == "active"
        and not x.get("private")
        and x.get("license_title") == "Creative Commons Attribution 4.0"
        and all(x.get(k) for k in (*FIELDS, "id", "name", "title"))
    ]
    unique = {}
    for x in sorted(eligible, key=lambda p: (normalize(p["title"]), p["id"])):
        unique.setdefault(normalize(x["title"]), x)
    pool = list(unique.values())
    if len(pool) < 36:
        raise RuntimeError("Not enough distinct open-license source datasets")
    return [pool[i * (len(pool) - 1) // 35] for i in range(36)]


def main():
    directory = Path(__file__).parent
    files = ("catalog.json", "sources.json", "development.json", "final.json", "seal.json")
    if any((directory / name).exists() for name in files):
        raise RuntimeError("Sealed data already exists; never overwrite or recalibrate final")
    catalog, pages = fetch_catalog()
    catalog_index = [{"id": x["id"], "name": x["name"], "title": x["title"]} for x in catalog]
    catalog_titles = {normalize(x["title"]) for x in catalog_index}
    if any(normalize(title) in catalog_titles for title in ABSENT_TITLES):
        raise RuntimeError("An absent title appears in the complete Portal catalog")
    selected = select_packages(catalog)
    source_fields = (*FIELDS, "id", "name", "title", "metadata_modified", "license_id", "state", "private")
    sources = [{k: x.get(k) for k in source_fields} for x in selected]
    development, final = assemble_questions(sources, ABSENT_TITLES)
    if {x["question"] for x in development} & {x["question"] for x in final}:
        raise RuntimeError("Question leakage across development and final")

    payloads = {
        "catalog.json": encoded(catalog_index),
        "sources.json": encoded(sources),
        "development.json": encoded(development),
        "final.json": encoded(final),
    }
    rubric = Path("docs/evaluation/rubric.md")
    if not rubric.is_file():
        raise RuntimeError("Rubric must be reviewed before sealing")
    seal = {
        "version": "DEI-36-v1",
        "portal": "https://datos.gob.ar",
        "portal_identity": "Portal Nacional de Datos Publicos (Argentina), CKAN catalog",
        "portal_about": "https://datos.gob.ar/about",
        "snapshot_utc": datetime.now(timezone.utc).isoformat(),
        "catalog_count": len(catalog),
        "catalog_pages": pages,
        "selection": "36 evenly spaced by normalized title among active, public, CC BY 4.0 datasets with all three metadata fields",
        "absence_scope": "Exact dataset titles absent from the complete paginated public CKAN catalog snapshot, not a claim about arbitrary data resources",
        "files_sha256": {name: digest(content) for name, content in payloads.items()},
        "rubric_sha256": digest(rubric.read_bytes()),
    }
    for name, content in (*payloads.items(), ("seal.json", encoded(seal))):
        with (directory / name).open("xb") as target:
            target.write(content)
    print("Sealed 24 development and 25 final questions against", len(catalog), "Portal records")
    print("Final SHA-256:", seal["files_sha256"]["final.json"])
    print("Seal SHA-256:", digest((directory / "seal.json").read_bytes()))


if __name__ == "__main__":
    main()

import importlib.util
from pathlib import Path


spec = importlib.util.spec_from_file_location(
    "build_dei36", Path(__file__).with_name("build_dei36.py")
)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def test_assembles_disjoint_sourced_questions_with_abstentions():
    packages = [
        {
            "id": f"source-{i}",
            "name": f"dataset-{i:02d}",
            "title": f"Dataset {i:02d}",
            "dataset_publisher_name": f"Publisher {i}",
            "dataset_accrualPeriodicity": "R/P1Y",
            "license_title": "Creative Commons Attribution 4.0",
            "metadata_modified": "2026-11-26T00:00:00",
            "state": "active",
            "private": False,
        }
        for i in range(36)
    ]
    absent = [f"Unpublished dataset {i:02d}" for i in range(13)]
    development, final = builder.assemble_questions(packages, absent)

    assert (len(development), len(final)) == (24, 25)
    assert (sum(q["answerable"] for q in development), sum(q["answerable"] for q in final)) == (16, 20)
    assert {q["question"] for q in development}.isdisjoint(q["question"] for q in final)
    assert {q["source_id"] for q in development if q["answerable"]}.isdisjoint(
        q["source_id"] for q in final if q["answerable"]
    )
    assert all(
        q["expected_answer"] == "ABSTAIN" and q["source_id"] is None
        for q in development + final
        if not q["answerable"]
    )
    assert all(
        q["source_url"].startswith("https://datos.gob.ar/api/3/action/package_show?")
        and q["expected_answer"]
        for q in development + final
        if q["answerable"]
    )

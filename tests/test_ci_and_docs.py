from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_required_docs_and_mcp_config_exist():
    for path in ["README.md", "AGENTS.md", "mcp.json", "docs/GOVERNANCE.md", "docs/EVAL.md", "docs/AI_USAGE.md", "CONTRIBUTIONS.md", "docs/evidence/validation.md"]:
        assert (ROOT / path).is_file(), path


def test_readme_maps_each_course_rubric_item_to_artifacts():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for item in ["S1", "S2", "S3", "S4", "S5", "S6"]:
        assert item in readme
    for artifact in ["app/mcp_server.py", "app/retrieval.py", "reports/comparison.md", ".github/workflows/ci.yml", "docs/GOVERNANCE.md"]:
        assert artifact in readme


def test_ci_builds_project_image_and_runs_pytest():
    workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert "uv run python -m pytest -q" in workflow
    assert "docker build -t fitness-sandbox -f sandbox/Dockerfile ." in workflow


def test_both_compose_files_use_same_project_image_and_healthcheck():
    compose = (ROOT / "compose.yaml").read_text(encoding="utf-8")
    legacy = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    for content in (compose, legacy):
        assert "image: fitness-sandbox" in content
        assert "context: ." in content
        assert "dockerfile: sandbox/Dockerfile" in content
        assert "/health" in content
        assert "QDRANT_URL" in content

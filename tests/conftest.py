import pytest

from pathlib import Path


@pytest.fixture
def test_files() -> list[str]:
    p = Path("./tests/fixtures/files")
    files = [str(file) for file in p.rglob("*") if file.is_file()]

    return files

"""Tests for license keygen helper."""

from pathlib import Path


def test_cmd_keygen_creates_parent_directory(tmp_path: Path) -> None:
    from app.packaging.generate_license import cmd_keygen

    key_path = tmp_path / "secrets" / "private_license_key.pem"
    cmd_keygen(key_path)
    assert key_path.exists()

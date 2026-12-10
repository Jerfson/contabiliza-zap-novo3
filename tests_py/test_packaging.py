"""Tests for desktop packaging script configuration."""

from pathlib import Path


def test_instalar_bat_ignores_third_party_venvs_and_validates_python_execution() -> None:
    script = Path("scripts/instalar.bat").read_text(encoding="utf-8")
    assert "\\venv\\" in script
    assert "\\.venv\\" in script
    assert "WindowsApps" in script
    assert '-c "import sys, venv"' in script


def test_instalar_bat_checks_official_python_fallback_paths() -> None:
    script = Path("scripts/instalar.bat").read_text(encoding="utf-8")
    for version in ("Python311", "Python312", "Python313"):
        assert rf"%LocalAppData%\Programs\Python\{version}\python.exe" in script


def test_instalar_bat_uses_python_module_pip_instead_of_pip_exe() -> None:
    script = Path("scripts/instalar.bat").read_text(encoding="utf-8")
    assert "pip.exe" not in script
    assert '"%ROOT%\\.venv\\Scripts\\python.exe" -m pip install -r "%ROOT%\\requirements.txt"' in script


def test_cmd_keygen_creates_parent_directory(tmp_path: Path) -> None:
    from app.packaging.generate_license import cmd_keygen

    key_path = tmp_path / "secrets" / "private_license_key.pem"
    cmd_keygen(key_path)
    assert key_path.exists()


def test_gerar_licenca_ps1_offers_keygen_when_missing() -> None:
    script = Path("scripts/gerar_licenca.ps1").read_text(encoding="utf-8")
    assert "app.packaging.generate_license" in script
    assert "keygen" in script
    assert "Read-Host" in script

"""Tests de résolution des navigateurs sans lancer de WebDriver réel."""

import pytest

from automation.utils import driver_factory


@pytest.mark.unit
def test_un_binaire_edge_ne_peut_pas_etre_pris_pour_firefox(tmp_path, monkeypatch):
    wrong_binary = tmp_path / "msedge.exe"
    wrong_binary.write_bytes(b"fake browser binary")
    monkeypatch.setenv("FIREFOX_BINARY", str(wrong_binary))
    monkeypatch.setattr(driver_factory.shutil, "which", lambda _name: None)
    monkeypatch.setattr(driver_factory, "_windows_browser_paths", lambda _browser: [])

    assert driver_factory._find_browser("firefox") is None


@pytest.mark.unit
def test_binaire_firefox_configure_est_utilise_si_son_nom_est_correct(tmp_path, monkeypatch):
    firefox_binary = tmp_path / "firefox.exe"
    firefox_binary.write_bytes(b"fake browser binary")
    monkeypatch.setenv("FIREFOX_BINARY", str(firefox_binary))
    monkeypatch.setattr(driver_factory.shutil, "which", lambda _name: None)
    monkeypatch.setattr(driver_factory, "_windows_browser_paths", lambda _browser: [])

    assert driver_factory._find_browser("firefox") == str(firefox_binary)


@pytest.mark.unit
def test_erreur_navigateur_explique_un_binaire_configure_invalide(tmp_path, monkeypatch):
    wrong_binary = tmp_path / "geckodriver.exe"
    wrong_binary.write_bytes(b"fake driver binary")
    monkeypatch.setenv("FIREFOX_BINARY", str(wrong_binary))

    message = driver_factory._browser_not_found_message("firefox")

    assert "FIREFOX_BINARY" in message
    assert "geckodriver.exe" in message
    assert "firefox.exe" in message

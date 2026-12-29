"""Tests for the system information service."""

from ai_toolkit.system_info import SystemInfo, SystemInfoService


def test_get_info_returns_dataclass() -> None:
    info = SystemInfoService().get_info()
    assert isinstance(info, SystemInfo)


def test_get_info_has_non_empty_fields() -> None:
    info = SystemInfoService().get_info()
    assert info.python_version
    assert info.os_name
    assert info.machine


def test_format_info_with_explicit_data() -> None:
    svc = SystemInfoService()
    info = SystemInfo(
        python_version="3.11.0",
        os_name="Linux",
        os_version="5.15",
        machine="x86_64",
        processor="Intel",
        platform_string="Linux-5.15",
    )
    output = svc.format_info(info)
    assert "3.11.0" in output
    assert "Linux" in output
    assert "Intel" in output


def test_format_info_defaults_to_current_system() -> None:
    output = SystemInfoService().format_info()
    assert "Python:" in output
    assert "OS:" in output
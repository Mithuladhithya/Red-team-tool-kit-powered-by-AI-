
import pytest
from main import validate_target


def test_validate_target_ipv4():
    """Tests validation of a valid IPv4 address."""
    result = validate_target("192.168.1.1")
    assert result["status"] == "success"
    assert result["type"] == "ip"


def test_validate_target_ipv6():
    """Tests validation of a valid IPv6 address."""
    result = validate_target("2001:0db8:85a3:0000:0000:8a2e:0370:7334")
    assert result["status"] == "success"
    assert result["type"] == "ip"


def test_validate_target_url():
    """Tests validation of a valid URL."""
    result = validate_target("https://www.google.com")
    assert result["status"] == "success"
    assert result["type"] == "url"


def test_validate_target_invalid():
    """Tests validation of an invalid target."""
    result = validate_target("invalid-target")
    assert result["status"] == "error"

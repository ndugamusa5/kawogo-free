from catalog import _license_is_open


def test_creative_commons_license_is_detected():
    ok, value = _license_is_open({"metadata": {"licenseurl": "https://creativecommons.org/licenses/by/4.0/"}})
    assert ok is True
    assert "creativecommons" in value


def test_public_domain_rights_are_detected():
    ok, _ = _license_is_open({"metadata": {"rights": "Public domain"}})
    assert ok is True


def test_missing_rights_are_rejected():
    ok, value = _license_is_open({"metadata": {}})
    assert ok is False
    assert value == "Not stated"


def test_all_rights_reserved_is_rejected():
    ok, _ = _license_is_open({"metadata": {"rights": "All rights reserved"}})
    assert ok is False


def test_unrelated_url_is_rejected():
    ok, _ = _license_is_open({"metadata": {"licenseurl": "https://example.com/license"}})
    assert ok is False

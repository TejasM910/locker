import pytest

from app.db import normalize_mysql_url


def test_normalize_mysql_url_adds_driver_and_removes_required_ssl_mode():
    url = normalize_mysql_url(
        "mysql://avnadmin:password@db.example:19867/defaultdb"
        "?charset=utf8mb4&ssl-mode=REQUIRED",
        "mysql+asyncmy",
    )

    assert url.drivername == "mysql+asyncmy"
    assert url.query == {"charset": "utf8mb4"}


def test_normalize_mysql_url_rejects_non_required_ssl_mode():
    with pytest.raises(ValueError, match="ssl-mode=REQUIRED"):
        normalize_mysql_url(
            "mysql://avnadmin:password@db.example/defaultdb?ssl-mode=DISABLED",
            "mysql+asyncmy",
        )

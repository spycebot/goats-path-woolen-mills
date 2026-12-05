from datetime import datetime, timezone

import pytest


@pytest.mark.parametrize(
    "path",
    ["/", "/about", "/contact", "/terms", "/privacy"],
)
def test_page_returns_200(client, path):
    response = client.get(path)
    assert response.status_code == 200


def test_unknown_path_returns_custom_404(client):
    response = client.get("/this-page-does-not-exist")
    assert response.status_code == 404


def test_footer_copyright_year_is_current(client):
    response = client.get("/")
    current_year = str(datetime.now(timezone.utc).year)
    assert current_year.encode() in response.data

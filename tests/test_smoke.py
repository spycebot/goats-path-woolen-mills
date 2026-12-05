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

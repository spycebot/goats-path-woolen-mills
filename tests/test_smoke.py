import pytest

from app import app


@pytest.fixture
def client():
    app.config.update(TESTING=True)
    with app.test_client() as client:
        yield client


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

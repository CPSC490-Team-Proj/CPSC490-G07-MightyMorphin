"""Shared navigation URLs must resolve under the documented FastAPI server."""
from fastapi.testclient import TestClient
from validation.app import create_app


def test_shared_shell_and_assets_are_served(tmp_path):
    with TestClient(create_app(tmp_path / "data")) as client:
        for url in ("/ui-tabs/upload.html", "/ui-tabs/review-queue.html",
                    "/ui-tabs/validation.html", "/ui-tabs/search-view.html",
                    "/ui-tabs/analysis.html"):
            response = client.get(url)
            assert response.status_code == 200, url
            assert 'data-app-navigation=' in response.text
            assert 'shared/theme.css' in response.text
            assert 'shared/navigation.js' in response.text
        for url in ("/ui-tabs/shared/theme.css", "/ui-tabs/shared/navigation.js", "/logo.jpeg"):
            assert client.get(url).status_code == 200, url

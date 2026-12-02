"""Boston CKAN: distinguir portal indisponivel (HTML) de JSON/zero linhas."""
from __future__ import annotations

import httpx
import pytest

import backend.main as main


def _client(handler):
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


@pytest.mark.asyncio
async def test_ckan_get_flags_html_status_page():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            text="<!DOCTYPE html><html><title>OpenGov Status</title></html>",
            headers={"content-type": "text/html; charset=utf-8"},
        )

    async with _client(handler) as client:
        with pytest.raises(RuntimeError) as exc:
            await main._ckan_get(client, "datastore_search", {})
    assert "portal_unavailable" in str(exc.value)


@pytest.mark.asyncio
async def test_ckan_get_flags_non_json_without_html_header():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="maintenance", headers={"content-type": "text/plain"})

    async with _client(handler) as client:
        with pytest.raises(RuntimeError) as exc:
            await main._ckan_get(client, "datastore_search", {})
    assert "portal_unavailable" in str(exc.value)


@pytest.mark.asyncio
async def test_ckan_get_accepts_valid_json():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"success": True, "result": {"records": [{"id": 1}]}},
            headers={"content-type": "application/json"},
        )

    async with _client(handler) as client:
        result = await main._ckan_get(client, "datastore_search", {})
    assert result["records"] == [{"id": 1}]

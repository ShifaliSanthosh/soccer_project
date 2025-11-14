import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from httpx import AsyncClient, ASGITransport
from jsonschema import validate
import json
from III_interface.backend.main import app

transport = ASGITransport(app=app)

with open("IV_testing/schemas/summary_schema.json") as f:
    SUMMARY_SCHEMA = json.load(f)
with open("IV_testing/schemas/teams_schema.json") as f:
    TEAMS_LIST_SCHEMA = json.load(f)
with open("IV_testing/schemas/team_id_schema.json") as f:
    TEAM_SCHEMA = json.load(f)
with open("IV_testing/schemas/players_schema.json") as f:
    PLAYERS_LIST_SCHEMA = json.load(f)
with open("IV_testing/schemas/player_name_schema.json") as f:
    PLAYER_SCHEMA = json.load(f)
with open("IV_testing/schemas/matches_schema.json") as f:
    MATCHES_LIST_SCHEMA = json.load(f)
with open("IV_testing/schemas/match_id_schema.json") as f:
    MATCH_SCHEMA = json.load(f)
with open("IV_testing/schemas/countries_schema.json") as f:
    COUNTRIES_SCHEMA = json.load(f)

@pytest.mark.asyncio
async def test_summary_endpoint():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/summary")
    assert response.status_code == 200
    validate(instance=response.json(), schema=SUMMARY_SCHEMA)

@pytest.mark.asyncio
async def test_get_all_teams():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/teams?page=1&page_size=5")
    assert response.status_code == 200
    validate(instance=response.json(), schema=TEAMS_LIST_SCHEMA)

@pytest.mark.asyncio
async def test_get_team_by_id_valid():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/teams/9999")
    assert response.status_code == 200
    validate(instance=response.json(), schema=TEAM_SCHEMA)

@pytest.mark.asyncio
async def test_get_team_by_id_invalid():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/teams/abc")
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_get_all_players():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/players?page=1&page_size=5")
    assert response.status_code == 200
    validate(instance=response.json(), schema=PLAYERS_LIST_SCHEMA)

@pytest.mark.asyncio
async def test_get_player_by_name_valid():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/players/Aaron Appindangoye")
    assert response.status_code == 200
    validate(instance=response.json(), schema=PLAYER_SCHEMA)

@pytest.mark.asyncio
async def test_get_all_matches():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/matches?page=1&page_size=5")
    assert response.status_code == 200
    validate(instance=response.json(), schema=MATCHES_LIST_SCHEMA)

@pytest.mark.asyncio
async def test_get_match_by_id_valid():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/matches/1")
    assert response.status_code == 200
    validate(instance=response.json(), schema=MATCH_SCHEMA)

@pytest.mark.asyncio
async def test_get_countries_with_leagues():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/countries-leagues")
    assert response.status_code == 200
    validate(instance=response.json(), schema=COUNTRIES_SCHEMA)

# Negative and Edge Cases

@pytest.mark.asyncio
async def test_get_team_by_id_invalid_type():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/teams/abc")
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_get_team_by_id_negative():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/teams/-5")
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_get_all_teams_invalid_pagination():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/teams?page=-1&page_size=200")
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_get_player_by_empty_name():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/players/ ")  # empty name
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_get_all_players_invalid_pagination():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/players?page=0&page_size=-10")
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_get_match_by_nonexistent_id():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/matches/999999")
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_get_all_matches_invalid_pagination():
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/matches?page=-5&page_size=500")
    assert response.status_code == 400
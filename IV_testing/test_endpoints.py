
import sys, os, json, pytest
from httpx import AsyncClient, ASGITransport
from jsonschema import validate
from III_interface.backend.main import app
from III_interface.backend.dependencies import db

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

transport = ASGITransport(app=app)
BASE_URL = "https://test"

def load_schema(schema_name: str):
  schema_path = os.path.join("IV_testing", "schemas", schema_name)
  with open(schema_path) as f:
    return json.load(f)

SCHEMAS = {
  "summary": load_schema("summary_schema.json"),
  "teams_list": load_schema("teams_schema.json"),
  "team": load_schema("team_name_schema.json"),
  "players_list": load_schema("players_schema.json"),
  "player": load_schema("player_name_schema.json"),
  "matches_list": load_schema("matches_schema.json"),
  "countries": load_schema("countries_schema.json"),
}

async def get_and_validate(endpoint: str, expected_status: int, schema_key: str = None):
  async with AsyncClient(transport=transport, base_url=BASE_URL) as ac:
    response = await ac.get(endpoint)
  assert response.status_code == expected_status
  if schema_key:
    validate(instance=response.json(), schema=SCHEMAS[schema_key])
  return response

@pytest.mark.asyncio
async def test_summary_endpoint():
  await get_and_validate("/summary", 200, "summary")

@pytest.mark.asyncio
async def test_get_countries_with_leagues():
  await get_and_validate("/countries-leagues", 200, "countries")

@pytest.mark.asyncio
async def test_get_all_teams():
  await get_and_validate("/teams?page=1&page_size=5", 200, "teams_list")

@pytest.mark.asyncio
async def test_get_team_by_name_valid():
  await get_and_validate("/teams/KOR", 200, "team")

@pytest.mark.asyncio
async def test_get_team_by_name_invalid_empty():
  await get_and_validate("/teams/ ", 400)

@pytest.mark.asyncio
async def test_get_all_players():
  await get_and_validate("/players?page=1&page_size=5", 200, "players_list")

@pytest.mark.asyncio
async def test_get_player_by_name_valid():
  await get_and_validate("/players/Aaron Hunt", 200, "player")

@pytest.mark.asyncio
async def test_get_player_by_empty_name():
  await get_and_validate("/players/ ", 400)

@pytest.mark.asyncio
async def test_get_all_matches():
  await get_and_validate("/matches?page=1&page_size=5", 200, "matches_list")

@pytest.mark.asyncio
async def test_match_search_valid():
  await get_and_validate("/matches/search?home_team=MEC&away_team=ROS", 200)

@pytest.mark.asyncio
async def test_match_search_missing_home_away_team():
  await get_and_validate("/matches/search?", 422)

@pytest.mark.asyncio
async def test_match_search_empty_strings():
  await get_and_validate("/matches/search?home_team=&away_team=", 422)

@pytest.mark.asyncio
async def test_match_search_spaces_only_both():
  await get_and_validate("/matches/search?home_team=%20&away_team=%20", 400)

@pytest.mark.asyncio
async def test_match_search_spaces_only_home_and_tabs_away():
  await get_and_validate("/matches/search?home_team=%20%20&away_team=%09", 400)

@pytest.mark.asyncio
async def test_get_team_by_name_invalid_name():
  await get_and_validate("/teams/GHI ", 404)

@pytest.mark.asyncio
async def test_get_player_by_name_invalid_name():
  await get_and_validate("/players/Jacob E", 404)

@pytest.mark.asyncio
async def test_get_all_teams_invalid_pagination():
  await get_and_validate("/teams?page=-1&page_size=200", 400)

@pytest.mark.asyncio
async def test_get_all_players_invalid_pagination():
  await get_and_validate("/players?page=0&page_size=-10", 400)

@pytest.mark.asyncio
async def test_get_all_matches_invalid_pagination():
  await get_and_validate("/matches?page=-5&page_size=500", 400)

@pytest.mark.asyncio
async def test_get_all_teams_empty_page():
  await get_and_validate("/teams?page=9999&page_size=10", 404)

@pytest.mark.asyncio
async def test_get_all_players_empty_page():
  await get_and_validate("/players?page=9999&page_size=10", 404)

@pytest.mark.asyncio
async def test_get_all_matches_empty_page():
  await get_and_validate("/matches?page=9999&page_size=10", 404)

@pytest.mark.asyncio
async def test_get_countries_leagues_invalid(monkeypatch):
    monkeypatch.setattr(db, "get_all_countries_with_leagues", lambda: None)
    await get_and_validate("/countries-leagues", 400)

@pytest.mark.asyncio
async def test_get_countries_leagues_empty(monkeypatch):
    monkeypatch.setattr(db, "get_all_countries_with_leagues", lambda: [])
    await get_and_validate("/countries-leagues", 404)

@pytest.mark.asyncio
async def test_get_summary_invalid(monkeypatch):
    monkeypatch.setattr(db, "get_summary", lambda: None)
    await get_and_validate("/summary", 400)

@pytest.mark.asyncio
async def test_get_summary_empty(monkeypatch):
    monkeypatch.setattr(db, "get_summary", lambda: [])
    await get_and_validate("/summary", 404)


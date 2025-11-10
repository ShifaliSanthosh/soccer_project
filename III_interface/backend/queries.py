QUERIES = {
    "summary": "MATCH (n) RETURN labels(n) AS labels, count(n) AS count",

    "all_teams": "MATCH (t:Team) RETURN t SKIP $skip LIMIT $limit",
    "team_by_id": "MATCH (t:Team {`Team API ID`: $team_api-id}) RETURN t",
    "team_with_attributes": """MATCH (t:Team {`Team API ID`: $team_id}) - [:HAS_TEAM_ATTRIBUTES] -> (ta: Team_Attributes)
                            RETURN t, ta""",

    "all_players": "MATCH (p:Player) RETURN p SKIP $skip LIMIT $limit",
    "player_by_id": "MATCH (p:Player {`Player API ID`: $player_id}) RETURN p",
    "player_with_attributes": """ MATCH (p:Player {`Player API ID`:$player_id}) - [:HAS_PLAYER_ATTRIBUTES] -> (pa: Player_Attributes)
                            RETURN p, pa""",

    "all_leagues": "MATCH (l: League) RETURN l SKIP $skip LIMIT $limit",
    "league_by_id": "MATCH (l : League {ID: $league_id}) RETURN l",

    "all_countries": "MATCH (c: Country) RETURN c SKIP $skip LIMIT $limit",
    "country_by_id": "MATCH(c: Country {ID: $country_id}) RETURN c",

    "all_matches": "MATCH (m:Match) RETURN m SKIP $skip LIMIT $limit",
    "match_by_id": "MATCH (m:Match {`Match ID`: $match_id}) RETURN m"
}
QUERIES = {
    "summary": "MATCH (n) RETURN labels(n) AS labels, count(n) AS count",

    "all_teams": "MATCH (t:Team) RETURN t SKIP $skip LIMIT $limit",
    "team_by_api_id": """MATCH(t: Team {`Team API ID`: $team_api_id})
        OPTIONAL MATCH(t) - [:HAS_TEAM_ATTRIBUTES]->(ta:TeamAttributes)
        RETURN t, collect(ta) AS team_attributes""",

    "all_players": "MATCH (p:Player) RETURN p SKIP $skip LIMIT $limit",
    "player_by_name": """ MATCH (p:Player {`Player Name`: $player_name})
        OPTIONAL MATCH (p)-[:HAS_PLAYER_ATTRIBUTES]->(pa:PlayerAttributes)
        RETURN p, collect(pa) AS player_attributes""",

    "all_leagues": "MATCH (l: League) RETURN l SKIP $skip LIMIT $limit",
    "league_by_id": """MATCH (l : League {ID: $league_id}) 
        OPTIONAL MATCH (l)-[:BELONGS_TO]->(c:Country)
        RETURN l, c""",

    "all_countries": "MATCH (c: Country) RETURN c SKIP $skip LIMIT $limit",

    "all_matches": "MATCH (m:Match) RETURN m SKIP $skip LIMIT $limit",

    "match_with_team_names": """
        MATCH (m:Match {ID: $match_id})
        OPTIONAL MATCH (home:Team)-[:PLAYED_HOME]->(m)
        OPTIONAL MATCH (away:Team)-[:PLAYED_AWAY]->(m)
        RETURN {
            match_id: m.ID,
            match_date: m.`Date`,
            home_team_name: home.`Team Long Name`,
            away_team_name: away.`Team Long Name`
        } AS result
    """
}
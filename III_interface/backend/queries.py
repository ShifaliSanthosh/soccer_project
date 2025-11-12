QUERIES = {
    "summary": """MATCH (t:Team)
    OPTIONAL MATCH (t)-[:PLAYED_HOME|PLAYED_AWAY]->(m:Match)
    OPTIONAL MATCH (m)-[:PART_OF]->(l:League)
    WITH t, count(DISTINCT m) AS matches_played, collect(DISTINCT l.Name) AS leagues
    RETURN {
        team_name: t.`Team Long Name`,
        team_short_name: t.`Team Short Name`,
        matches_played: matches_played,
        leagues: leagues
    } AS team_summary
    ORDER BY matches_played DESC""",

    "all_teams": "MATCH (t:Team) RETURN t SKIP $skip LIMIT $limit",
    "team_by_api_id": """MATCH(t: Team {`Team API ID`: $team_api_id})
        OPTIONAL MATCH(t) - [:HAS_TEAM_ATTRIBUTES]->(ta:TeamAttributes)
        RETURN t, collect(ta) AS team_attributes""",

    "all_players": "MATCH (p:Player) RETURN p SKIP $skip LIMIT $limit",
    "player_by_name": """ MATCH (p:Player {`Player Name`: $player_name})
        OPTIONAL MATCH (p)-[:HAS_PLAYER_ATTRIBUTES]->(pa:PlayerAttributes)
        RETURN p, collect(pa) AS player_attributes""",

    "countries_with_leagues": """
        MATCH (l:League)-[:IN_COUNTRY]->(c:Country)
        RETURN {
            id: c.ID,
            country: c.Name,
            league: l.Name
        } AS result
        ORDER BY c.ID""",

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
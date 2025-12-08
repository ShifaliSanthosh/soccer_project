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

    "team_by_name": """
        MATCH (t:Team)
        WHERE toLower(t.`Team Short Name`) = toLower($team_name)
        OPTIONAL MATCH (t)-[:HAS_TEAM_ATTRIBUTES]->(ta:TeamAttributes)
        RETURN t, collect(ta) AS team_attributes
    """,

    "all_players": "MATCH (p:Player) RETURN p SKIP $skip LIMIT $limit",

    "player_by_name": """MATCH (p:Player {`Player Name`: $player_name})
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

    "match_by_teams_with_details": """
    MATCH (home:Team)
    WHERE toLower(trim(home.`Team Short Name`)) = toLower(trim($home_team))
    OR toLower(trim(home.`Team Long Name`))  = toLower(trim($home_team))

    MATCH (away:Team)
    WHERE toLower(trim(away.`Team Short Name`)) = toLower(trim($away_team))
    OR toLower(trim(away.`Team Long Name`))  = toLower(trim($away_team))

    MATCH (m:Match)
    WHERE m.`Home Team API ID` = home.`Team API ID`
      AND m.`Away Team API ID` = away.`Team API ID`
    
    OPTIONAL MATCH (m)-[:PART_OF]->(l:League)
    OPTIONAL MATCH (l)-[:IN_COUNTRY]->(c:Country)
    
    WITH m, home, away, l, c
    ORDER BY m.`Date` DESC
    
    RETURN {
      match: properties(m),
      home_team: properties(home),
      away_team: properties(away),
      league: l.Name,
      country: c.Name
    } AS result
    """
}
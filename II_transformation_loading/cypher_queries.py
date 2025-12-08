
import pandas as pd
import os
import json

KEY_MAP = {
    "Team": "Team API ID",
    "TeamAttributes": "Team API ID",  # handled separately
    "Player": "Player API ID",
    "PlayerAttributes": "Player API ID",  # handled separately
    "League": "ID",
    "Country": "ID",
    "Match": "ID",
}

def generate_queries(logger):
    try:
        folders = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "cleaned"))
        output_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "queries.cql"))

        queries = []
        queries.extend(constraint_queries())

        for filename in os.listdir(folders):
            if filename.endswith('.csv'):
                filepath = os.path.join(folders, filename)
                named = get_node_name(filename)
                df = read_csv(filepath, logger)
                if df is not None and not df.empty:
                    queries.extend(generate_node_queries(df, named, logger))

        queries.extend(relationship_queries())
        write_queries_to_file(output_file, queries)
    except Exception as e:
        logger.error(f"Error generating queries: {e}")

def get_node_name(filename):
    return os.path.splitext(filename)[0].replace(" cleaned", "").replace(" ", "").replace("_", "")

def read_csv(filepath, logger):
    try:
        return pd.read_csv(filepath)
    except Exception as e:
        logger.error(f"Error reading file {filepath}: {e}")
        return None

def get_key_for_label(named, df):
    k = KEY_MAP.get(named)
    if k and k in df.columns:
        return k
    return df.columns[0]

def generate_node_queries(df, named, logger):
    queries = []
    key = get_key_for_label(named, df)

    for _, row in df.iterrows():
        try:
            props = {col: (None if pd.isna(row[col]) or row[col] == "" else row[col]) for col in df.columns}
            props_string = dict_to_cypher_map(props)

            # For TeamAttributes and PlayerAttributes, allow multiple rows per entity
            if named in ["PlayerAttributes", "TeamAttributes"]:
                query = f"CREATE (n:{named} {props_string});"
            else:
                # For others, keep MERGE logic
                value = row[key]
                merge_value = format_value(value)
                query = f"MERGE (n:{named} {{{escape_key(key)}: {merge_value}}}) SET n += {props_string};"

            queries.append(query)
        except Exception as e:
            logger.error(f"Error generating query for row: {e}")
    return queries

def escape_key(k):
    return f"`{k}`" if not k.isidentifier() else k

def format_value(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return "null"
    if isinstance(v, str):
        return json.dumps(v)
    return str(v)

def dict_to_cypher_map(d):
    items = []
    for k, v in d.items():
        if v is None or (isinstance(v, float) and pd.isna(v)):
            items.append(f"{escape_key(k)}: null")
        elif isinstance(v, str):
            items.append(f"{escape_key(k)}: {json.dumps(v)}")
        else:
            items.append(f"{escape_key(k)}: {v}")
    return "{" + ", ".join(items) + "}"

def constraint_queries():
    return [
        "CREATE CONSTRAINT country_id_unique IF NOT EXISTS FOR (c:Country) REQUIRE c.ID IS UNIQUE;",
        "CREATE CONSTRAINT league_id_unique IF NOT EXISTS FOR (l:League) REQUIRE l.ID IS UNIQUE;",
        "CREATE CONSTRAINT match_id_unique IF NOT EXISTS FOR (m:Match) REQUIRE m.ID IS UNIQUE;",
        "CREATE CONSTRAINT team_api_id_unique IF NOT EXISTS FOR (t:Team) REQUIRE t.`Team API ID` IS UNIQUE;",
        "CREATE CONSTRAINT player_api_id_unique IF NOT EXISTS FOR (p:Player) REQUIRE p.`Player API ID` IS UNIQUE;"
    ]

def relationship_queries():
    return [
        """
        MATCH (l:League), (c:Country)
        WHERE l.`Country ID` = c.ID
        MERGE (l)-[:IN_COUNTRY]->(c);
        """,
        """
        MATCH (m:Match), (l:League)
        WHERE m.`League ID` = l.ID
        MERGE (m)-[:PART_OF]->(l);
        """,
        """
        MATCH (m:Match), (t:Team)
        WHERE m.`Home Team API ID` = t.`Team API ID`
        MERGE (m)-[:PLAYED_IN {side:'home'}]->(t);
        """,
        """
        MATCH (m:Match), (t:Team)
        WHERE m.`Away Team API ID` = t.`Team API ID`
        MERGE (m)-[:PLAYED_IN {side:'away'}]->(t);
        """,
        """
        MATCH (t:Team), (ta:TeamAttributes)
        WHERE t.`Team API ID` = ta.`Team API ID`
        MERGE (t)-[:HAS_TEAM_ATTRIBUTES]->(ta);
        """,
        """
        MATCH (p:Player), (pa:PlayerAttributes)
        WHERE p.`Player API ID` = pa.`Player API ID`
        MERGE (p)-[:HAS_PLAYER_ATTRIBUTES]->(pa);
        """
    ]

def write_queries_to_file(output_file, queries):
    with open(output_file, 'w', encoding='utf-8') as f:
        for q in queries:
            f.write(q.strip() + '\n')

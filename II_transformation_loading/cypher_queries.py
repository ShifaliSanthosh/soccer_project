import pandas as pd
import os
import json

def generate_queries(logger):
    folders = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "cleaned"))
    output_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "queries.cql"))
    queries =[]

    #a function read through the files in cleaned data folder
    def json_string(props):
        return json.dumps(props).replace('"', '\\"')

    for filename in os.listdir(folders):
        if filename.endswith('.csv'):
            filepath = os.path.join(folders, filename)
            named = (os.path.splitext(filename)[0].replace(" ", "")
                     .replace("_", "").replace(" cleaned", ""))

            df = pd.read_csv(filepath)

            for _, row in df.iterrows():
                try:
                    props = {col: row[col] for col in df.columns}
                    props_string = json_string(props)

                    key = df.columns[0]
                    value = row[key]
                    value = f'"{value}"' if isinstance(value, str) else value

                    query = f'MERGE (n:{named} {{{key}: "{value}"}}) SET n += {props_string};'
                    queries.append(query)

                except Exception as e:
                    logger.error(f"Error generating query for row in {filename}: {e}")

    relationships = [
        # country & league
        """
        MATCH (l: League), (c:Country)
        WHERE l.`Country ID` = c.ID
        MERGE (l) - [:IN_COUNTRY] -> (c);
        """,

        # match & league (country - redundant)
        """
        MATCH (m: Match), (l: League)
        WHERE m.`League ID` = l.ID
        MERGE (m)-[:PART_OF]-> (l);
        """
        
        # team & match (1 - home)
        """
        MATCH (t:Team), (m:Match)
        WHERE m.`Home Team API ID` = t.`Team API ID`
        MERGE (t)-[:PLAYED_HOME]->(m);
        """,

        # team & match (2 - away)
        """
        MATCH (t:Team), (m:Match)
        WHERE m.`Away Team API ID` = t.`Team API ID`
        MERGE (t)-[:PLAYED_HOME]->(m);
        """,

        # player & player attributes
        """
        MATCH (p: Player), (pa: PlayerAttributes)
        WHERE p.`Player API ID` = pa.`Player API ID`
        MERGE (p)-[:HAS_ATTRIBUTES]->(pa)
        """,

        # team & team attributes
        """
        MATCH (t: Team), (ta: TeamAttributes)
        WHERE t.`Team API ID` = ta.`Team API ID`
        MERGE (t)-[:HAS_ATTRIBUTES]->(ta)
        """
    ]

    queries.extend(relationships)

    with open(output_file, 'w', encoding='utf-8') as f:
        for q in queries:
            f.write(q.strip() + '\n')


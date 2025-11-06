import pandas as pd
import os

def generate_queries(logger):
    folders = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "cleaned"))
    output_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "queries.cql"))
    queries = []

    # a function to convert dictionary to Cypher map string
    def dict_to_cypher_map(d):
        def format_key(k):
            # Escape keys with spaces or special characters
            return f"`{k}`" if not k.isidentifier() else k

        def format_value(v):
            if isinstance(v, str):
                return f'"{v}"'
            elif pd.isna(v) or v == "":
                return 'null'
            else:
                return str(v)

        return '{' + ', '.join(f'{format_key(k)}: {format_value(v)}' for k, v in d.items()) + '}'

    # read through the files in cleaned data folder
    for filename in os.listdir(folders):
        if filename.endswith('.csv'):
            filepath = os.path.join(folders, filename)
            named = (os.path.splitext(filename)[0]
                     .replace(" cleaned", "")
                     .replace(" ", "")
                     .replace("_", ""))

            df = pd.read_csv(filepath)

            for _, row in df.iterrows():
                try:
                    props = {col: row[col] for col in df.columns}
                    props = {k: ("" if pd.isna(v) else v) for k, v in props.items()}
                    props_string = dict_to_cypher_map(props)

                    key = df.columns[0]
                    value = row[key]
                    merge_value = f'"{value}"' if isinstance(value, str) else value

                    query = f'MERGE (n:{named} {{{key}: {merge_value}}}) SET n += {props_string};'
                    queries.append(query)

                except Exception as e:
                    logger.error(f"Error generating query for row in {filename}: {e}")

    relationships = [
        # country & league
        """
        MATCH (l:League), (c:Country)
        WHERE l.`Country ID` = c.ID
        MERGE (l)-[:IN_COUNTRY]->(c);
        """,

        # match & league (country - redundant)
        """
        MATCH (m:Match), (l:League)
        WHERE m.`League ID` = l.ID
        MERGE (m)-[:PART_OF]->(l);
        """,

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
        MERGE (t)-[:PLAYED_AWAY]->(m);
        """,

        # player & player attributes
        """
        MATCH (p:Player), (pa:PlayerAttributes)
        WHERE p.`Player API ID` = pa.`Player API ID`
        MERGE (p)-[:HAS_ATTRIBUTES]->(pa);
        """,

        # team & team attributes
        """
        MATCH (t:Team), (ta:TeamAttributes)
        WHERE t.`Team API ID` = ta.`Team API ID`
        MERGE (t)-[:HAS_ATTRIBUTES]->(ta);
        """
    ]

    queries.extend(relationships)

    with open(output_file, 'w', encoding='utf-8') as f:
        for q in queries:
            f.write(q.strip() + '\n')

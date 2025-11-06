import pandas as pd
import os
import json

folders = 'cleaned'
output_file = 'queries.cql'
queries =[]

#a function read through the files in cleaned data folder
def json_string(props):
    return json.dumps(props).replace('"', '\\"')

for filename in os.listdir(folders):
    if filename.endswith('.csv'):
        filepath = os.path.join(folders, filename)
        named = (os.path.splitext(filename)[0].replace(" ", "")
                 .replace("_", ""))

        df = pd.read_csv(filepath)

        for _, row in df.iterrows():
            props = {col: row[col] for col in df.columns}
            props_string = json_string(props)

            key = df.columns[0]
            value = row[key]
            value = f'"{value}"' if isinstance(value, str) else value

            query = f'MERGE (n:{named} {{{key}: "{value}"}}) SET n += {props_string};'
            queries.append(query)

import pandas as pd
import os

country = pd.read_csv("cleaned_data/Country cleaned.csv")
league = pd.read_csv("cleaned_data/League cleaned.csv")
match = pd.read_csv("cleaned_data/Match cleaned.csv")
player = pd.read_csv("cleaned_data/Player cleaned.csv")
player_attributes = pd.read_csv("cleaned_data/Player_Attributes cleaned.csv")
team = pd.read_csv("cleaned_data/Team cleaned.csv")
team_attributes = pd.read_csv("cleaned_data/Team_Attributes cleaned.csv")

queries =[]

for _, row in country.itterrows():
    queries.append(f"""
    MERGE (:Country {{id : {row['ID']}, name : '{row['Name']}'}}) ;
""")

for _, row in league.itterrows():
    queries.append(f"""
    MATCH (c:Country {{id : {row['Country ID']}}})
    MERGE (l: League {{id : {row['ID']}, name: '{row['Name']}'}})
    MERGE (l) - [:IN_COUNTRY] -> (c); """)

for _, row in match.iterrows():
    queries.append(f"""
    MATCH (c:League {{id : {row['League ID']}}})
    MERGE (m: Match {{id : {row['ID']}, date: '{row['Date']}'}})
    MERGE (l)-[:PART_OF]-> (l); 
""")
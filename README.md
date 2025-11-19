# SOCCER PROJECT

This project is for the European Soccer database on [kaggle](https://www.kaggle.com/datasets/hugomathien/soccer/data). The objective of the project is to clean, extract and save the data on a graph database, which is then exposed as FastAPI endpoints. 

## Phases of the Project
- Phase 1- Extraction: Extracted the data from sqlite to csv.
- Phase 2 - Transformation & Loading: Filtered out columns, cleaned the data, generated the cypher queries for relationships between node, connected and loaded on neo4j.
- Phase 3 - Interface: Created FastAPI endpoints for the users for each table and a simple UI to display.
- Phase 4 - Testing: Wrote basic test cases to test validate of endpoints.

## Database Features
- Huge database of 7 tables, 199 columns and 200,000+ rows.
- Tables are:
  - Country
  - League
  - Teams
  - Matches
  - Players
  - Team Attributes
  - Player Attributes 
  - Match Attributes
- Multiple empty rows in crucial player information of matches table.

## How To Run
1. Clone the repository or download the ZIP file.
2. Install requirements: `pip install -r requirements.txt`
2. Run the main functions of each phase sequentially.
3. Create neo4j database and run it with changes in .env for credentials.
4. Load all the nodes and their relationships.
5. Run the FastAPI:
   `uvicorn III_interface.backend.main:app --reload`   
6. Open soccer.html for UI
7. For testing use:` pytest --cov=. --cov-report xml` 
8. Connect SonarQube with login credentials: `pysonar --sonar-host-url=http://localhost:9100 --sonar-token= *** --sonar-project-key= *** --sonar-python-coverage-report-paths=coverage.xml`

## Future Improvements
- Cleaning the data based on time range.
- Optimising the load time for relationships & creation of nodes.
- Implementing pagination and search functionality in UI.
- More test cases on non-endpoints code.
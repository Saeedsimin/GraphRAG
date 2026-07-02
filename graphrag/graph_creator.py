import json
from neo4j import GraphDatabase
import dotenv
import os
import csv 

load_status = dotenv.load_dotenv("Neo4j-bad65ea6-Created-2026-07-02.txt")
if load_status is False:
    raise RuntimeError('Environment variables not loaded.')
URI = os.getenv("NEO4J_URI")
AUTH = (os.getenv("NEO4J_USERNAME"), os.getenv("NEO4J_PASSWORD"))
DATABASE = os.getenv("NEO4J_DATABASE")

# # 1. Load and parse the local JSON file
# with open(f"{os.getenv('JSON_FILE_PATH')}", "r", encoding="utf-8") as f:
#     data = json.load(f)

# nodes_list = data['graph'].get("nodes", [])
# rels_list = data['graph'].get("relationships", [])


DATA_DIR = os.getenv("CSV_FILES_PATH", "data")  # Default to 'data' if not set
def load_csv_to_neo4j():
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        
        # 2. Set up a unique constraint on ID to make merges fast and accurate
        # Modify "Node" to match your base label, or apply to multiple labels if needed
        driver.execute_query(
            "CREATE CONSTRAINT node_id_unique IF NOT EXISTS FOR (n:Node) REQUIRE n.id IS UNIQUE",
            database_=DATABASE
        )
        
        # 3. Batch upload the Nodes
        # Note: Cypher doesn't allow dynamic labels from variables easily, so if your JSON 
        # has varied labels, we can use a generic label first and add specific ones dynamically.
        node_query = """
        UNWIND $batch AS nodeData
        MERGE (n:Node {id: nodeData.id})
        SET n += nodeData.properties
        WITH n, nodeData
        CALL apoc.create.addLabels(n, [nodeData.label]) YIELD node
        RETURN count(node)
        """
        for filename in os.listdir(DATA_DIR):
            if "nodes" in filename.lower() and filename.endswith(".csv"):
                filepath = os.path.join(DATA_DIR, filename)
                print(f"Reading Node file: {filename}")
                
                nodes_batch = []
                with open(filepath, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        node_id = row.pop(":ID", None)
                        node_label = row.pop(":LABEL", "Node") # Fallback to generic 'Node' if label missing
                        
                        if node_id:
                            nodes_batch.append({
                                "id": node_id,
                                "label": node_label,
                                "properties": row # The remaining columns are treated as properties
                            })
                
                if nodes_batch:
                    print(f"Importing {len(nodes_batch)} nodes from {filename}...")
                    driver.execute_query(node_query, batch=nodes_batch, database_=DATABASE)

        # 3. Process all Relationship CSV files
        # Expects headers to include 'from', 'to', and 'type', and any other properties
        rel_query = """
        UNWIND $batch AS relData
        MATCH (source:Node {id: relData.from})
        MATCH (target:Node {id: relData.to})
        CALL apoc.create.relationship(source, relData.type, relData.properties, target) YIELD rel
        RETURN count(rel)
        """
        
        for filename in os.listdir(DATA_DIR):
            if "relationships" in filename.lower() and filename.endswith(".csv"):
                filepath = os.path.join(DATA_DIR, filename)
                print(f"Reading Relationship file: {filename}")
                
                rels_batch = []
                with open(filepath, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        from_id = row.pop(":START_ID", None)
                        to_id = row.pop(":END_ID", None)
                        rel_type = row.pop(":TYPE", "RELATED_TO") # Fallback if type missing
                        
                        if from_id and to_id:
                            rels_batch.append({
                                "from": from_id,
                                "to": to_id,
                                "type": rel_type,
                                "properties": row # The remaining columns are treated as relationship properties
                            })
                
                if rels_batch:
                    print(f"Importing {len(rels_batch)} relationships from {filename}...")
                    driver.execute_query(rel_query, batch=rels_batch, database_=DATABASE)

        print("\nAll matching CSV data imported successfully to Neo4j Aura!")
import dotenv
import os
from neo4j import GraphDatabase

load_status = dotenv.load_dotenv("Neo4j-bad65ea6-Created-2026-07-02.txt")
if load_status is False:
    raise RuntimeError('Environment variables not loaded.')

URI = os.getenv("NEO4J_URI")
AUTH = (os.getenv("NEO4J_USERNAME"), os.getenv("NEO4J_PASSWORD"))

def traverse_graph(taraverse_query):
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        driver.verify_connectivity()
        print("Connection established.")
        all_graph_query = """
            MATCH (n)
            OPTIONAL MATCH (n)-[r]->(m)
            RETURN n, r, m
            """
        records, summary, keys = driver.execute_query(
            all_graph_query,
            database_=os.getenv("NEO4J_DATABASE"),
        )

        # We use sets to prevent duplicates since the matrix representation of 
        # rows returned from a Cypher query will repeat elements
        all_nodes = {}
        all_relationships = {}

        # Loop through results and do something with them
        for record in records:
            node_n = record.get("n")
            rel_r = record.get("r")
            node_m = record.get("m")

            # Process starting node
            if node_n:
                # node_n.element_id uniquely identifies the node in Neo4j
                all_nodes[node_n.element_id] = {
                    "id": node_n.element_id,
                    "labels": list(node_n.labels),
                    "properties": dict(node_n.items())
                }

            # Process ending node
            if node_m:
                all_nodes[node_m.element_id] = {
                    "id": node_m.element_id,
                    "labels": list(node_m.labels),
                    "properties": dict(node_m.items())
                }

            # Process relationship if it exists
            if rel_r:
                all_relationships[rel_r.element_id] = {
                    "id": rel_r.element_id,
                    "type": rel_r.type,
                    "start_node": rel_r.start_node.element_id,
                    "end_node": rel_r.end_node.element_id,
                    "properties": dict(rel_r.items())
                }

        # Print out results safely
        # print(f"--- Extracted {len(all_nodes)} Unique Nodes ---")
        # for node_id, node_data in all_nodes.items():
        #     print(f"Node [{node_id}] Labels: {node_data['labels']} | Props: {node_data['properties']}")

        # print(f"\n--- Extracted {len(all_relationships)} Unique Edges ---")
        # for rel_id, rel_data in all_relationships.items():
        #     print(f"Edge [{rel_id}] ({rel_data['start_node']}) -[:{rel_data['type']}]-> ({rel_data['end_node']}) | Props: {rel_data['properties']}")


        # Summary information
        print("The query `{query}` returned {records_count} records in {time} ms.".format(
            query=summary.query, records_count=len(records),
            time=summary.result_available_after
        ))
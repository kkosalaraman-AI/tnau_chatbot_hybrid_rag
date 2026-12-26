import os
import json
from dotenv import load_dotenv
from neo4j import GraphDatabase

# Step 1: Load environment variables
load_dotenv()

# Step 2: Connect to Neo4j
driver = GraphDatabase.driver(
    os.getenv("NEO4J_URI"),
    auth=(
        os.getenv("NEO4J_USERNAME"),
        os.getenv("NEO4J_PASSWORD")
    )
)

driver.verify_connectivity()

print("Neo4j connection successful!")

# Step 3: Load extracted entities
with open("scheme_entities.json", "r", encoding="utf-8") as file:
    data = json.load(file)

schemes = data["schemes"]

# Step 4: Store nodes and relationships
with driver.session() as session:

    for scheme in schemes:

        # Create Scheme and Category nodes
        session.run("""
            MERGE (s:PaddyScheme {
                name: $name,
                category: $category
            })
            MERGE (c:PaddyCategory {name: $category})
            MERGE (s)-[:BELONGS_TO]->(c)
        """,
            name=scheme["name"],
            category=scheme["category"]
        ).consume()

        # Create Benefit nodes
        for benefit in scheme["benefits"]:
            session.run("""
                MATCH (s:PaddyScheme {
                    name: $name,
                    category: $category
                })
                MERGE (b:PaddyBenefit {name: $benefit})
                MERGE (s)-[:PROVIDES]->(b)
            """,
                name=scheme["name"],
                category=scheme["category"],
                benefit=benefit
            ).consume()

        # Create Eligibility nodes
        for eligibility in scheme["eligibility"]:
            session.run("""
                MATCH (s:PaddyScheme {
                    name: $name,
                    category: $category
                })
                MERGE (e:PaddyEligibility {
                    name: $eligibility
                })
                MERGE (s)-[:HAS_ELIGIBILITY]->(e)
            """,
                name=scheme["name"],
                category=scheme["category"],
                eligibility=eligibility
            ).consume()

        # Create Officer nodes
        for officer in scheme["officials"]:
            session.run("""
                MATCH (s:PaddyScheme {
                    name: $name,
                    category: $category
                })
                MERGE (o:PaddyOfficer {name: $officer})
                MERGE (s)-[:CONTACT_OFFICER]->(o)
            """,
                name=scheme["name"],
                category=scheme["category"],
                officer=officer
            ).consume()

        print("Stored:", scheme["name"])

    # Step 5: Verify the total number of scheme nodes
    result = session.run("""
        MATCH (s:PaddyScheme)
        RETURN count(s) AS total
    """)

    print("\nTotal schemes in Neo4j:", result.single()["total"])

driver.close()

print("Knowledge Graph created successfully!")
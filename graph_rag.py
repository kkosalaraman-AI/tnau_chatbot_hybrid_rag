import os
import re
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()


# Function to retrieve Knowledge Graph context
def retrieve_graph(question):

    # Step 1: Extract keywords
    stop_words = [
        "what", "is", "are", "the", "for",
        "in", "of", "a", "an", "to", "and",
        "how", "can", "i", "available",
        "which", "does", "me", "about"
    ]

    words = re.findall(r"[a-z0-9]+", question.lower())

    keywords = [
        word for word in words
        if word not in stop_words
    ]

    # Step 2: Connect to Neo4j
    driver = GraphDatabase.driver(
        os.getenv("NEO4J_URI"),
        auth=(
            os.getenv("NEO4J_USERNAME"),
            os.getenv("NEO4J_PASSWORD")
        )
    )

    # Step 3: Define Cypher query
    query = """
    MATCH (s:PaddyScheme)-[r]->(n)

    WITH s,
         collect(n.name) AS details,
         collect(type(r) + ': ' + n.name) AS relationships

    WITH s, relationships,
         size([
             word IN $keywords
             WHERE toLower(s.name) CONTAINS word
         ]) AS name_score,
         size([
             word IN $keywords
             WHERE any(detail IN details
             WHERE toLower(detail) CONTAINS word)
         ]) AS detail_score

    WITH s, relationships,
         name_score * 2 + detail_score AS score

    WHERE score > 0

    RETURN s.name AS scheme,
           s.category AS category,
           relationships

    ORDER BY score DESC, scheme
    LIMIT 3
    """

    # Step 4: Execute the query
    with driver.session() as session:

        result = session.run(query, keywords=keywords)

        records = [record.data() for record in result]

    driver.close()

    return records


# Step 5: Test Knowledge Graph retrieval
if __name__ == "__main__":

    question = "What incentives are available for paddy seed production?"

    results = retrieve_graph(question)

    print("Question:", question)
    print("Total schemes retrieved:", len(results))

        # Step 6: Display Knowledge Graph relationships
    triple_count = 0

    for record in results:

        print("\n" + "=" * 60)
        print("Scheme:", record["scheme"])
        print("=" * 60)

        for relationship in record["relationships"]:

            relation, target = relationship.split(": ", 1)

            print(f'{record["scheme"]} - {relation} - {target}')

            triple_count += 1

    print("\nTotal Knowledge Graph triples:", triple_count)
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from graph_rag import retrieve_graph

load_dotenv()


# Step 1: Load the saved FAISS vector store
def load_vector_store():

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = FAISS.load_local(
        "faiss_index",
        embeddings,
        allow_dangerous_deserialization=True
    )

    return vector_store


# Step 2: Hybrid RAG function
def answer_question(
    question,
    use_vector=True,
    use_graph=True,
    vector_store=None
):

    vector_sources = []
    graph_sources = []

    vector_context = ""
    graph_context = ""

    # Step 3: Vector retrieval
    if use_vector:

        if vector_store is None:
            vector_store = load_vector_store()

        results = vector_store.similarity_search(
            question, k=3
        )

        for i, result in enumerate(results, start=1):

            vector_sources.append(result.page_content)

            vector_context += (
                f"\n[Vector {i}]\n"
                f"{result.page_content}\n"
            )

    # Step 4: Knowledge Graph retrieval
    if use_graph:

        graph_sources = retrieve_graph(question)

        for i, record in enumerate(graph_sources, start=1):

            graph_context += f"\n[Graph {i}]\n"

            for relationship in record["relationships"]:

                relation, target = relationship.split(": ", 1)

                graph_context += (
                    f'{record["scheme"]} - '
                    f'{relation} - {target}\n'
                )

    # Step 5: Check whether context is available
    if not vector_sources and not graph_sources:

        return {
            "answer": "No retrieval context available. Enable a retrieval method or try another question.",
            "vector_sources": vector_sources,
            "graph_sources": graph_sources
        }

    # Step 6: Initialize the LLM
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    # Step 7: Combine context and question
    prompt = f"""
You are a Tamil Nadu agricultural schemes assistant.

Answer the user's question using only the context below.

Vector Context:
{vector_context}

Knowledge Graph Context:
{graph_context}

Question:
{question}

Instructions:
- Provide a clear and accurate answer in simple English.
- Do not invent information.
- Preserve subsidy amounts and eligibility conditions.
- Keep information associated with the correct scheme.
- If vector and graph information conflict, prefer the
  original document context and explain the difference.
- Mention relevant source labels such as [Vector 1]
  or [Graph 1].
- The portal contains historical scheme information.
  Do not claim that the schemes or subsidy amounts
  are currently valid without verification.
- If information is unavailable, clearly say so.

Answer:
"""

    # Step 8: Generate the answer
    response = llm.invoke(prompt)

    return {
        "answer": response.content,
        "vector_sources": vector_sources,
        "graph_sources": graph_sources
    }


# Step 9: Test Hybrid RAG
if __name__ == "__main__":

    question = "What incentives are available for paddy seed production?"

    result = answer_question(
        question,
        use_vector=True,
        use_graph=True
    )

    print("\nQuestion:", question)

    print("\nVector chunks retrieved:",
          len(result["vector_sources"]))

    print("Graph schemes retrieved:",
          len(result["graph_sources"]))

    print("\nHybrid RAG Answer:")
    print(result["answer"])
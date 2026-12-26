# 🌾 TN Paddy Schemes Assistant — Hybrid RAG Chatbot

> **Empowering Farmers, Enriching Harvests**
>
> Connecting every paddy farmer to the right information and schemes.

## 1. Project Overview

A Python-based GenAI chatbot that helps users explore Tamil Nadu paddy-related agricultural schemes, including subsidies, incentives, eligibility conditions and officials to contact.

The application combines **Vector RAG** and **Knowledge Graph RAG** in a single Hybrid RAG pipeline. The Streamlit interface allows users to enable or disable each retrieval method and inspect the sources used to generate answers.

This project was developed as a hands-on learning assignment for the **GenAI Architect course**.

**Data source:** [TNAU Agritech Portal — Paddy Schemes](https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html#cs)

## 2. Key Features

- Scrapes state and central scheme information from the TNAU Agritech Portal.
- Cleans and stores the source content as Markdown.
- Retrieves relevant document chunks using Hugging Face embeddings and FAISS.
- Extracts schemes, benefits, eligibility conditions, contact officers and categories into a Neo4j Knowledge Graph.
- Combines vector retrieval and graph retrieval to generate grounded answers using an OpenAI LLM.
- Provides actual toggle switches for Vector RAG, Knowledge Graph enrichment and retrieved sources.
- Displays the active retrieval mode, retrieved vector chunks and knowledge graph triples.
- Offers a bright agricultural-themed Streamlit interface with farmer and paddy-field images, rice statistics and source links.
- Prioritises the latest response in a dedicated scrollable panel; previous conversations can be shown or hidden.
- Supports session-based chat history and clearing all conversations.

## 3. Architecture

```mermaid
flowchart TD
    S[TNAU Agritech Portal] --> W[Web scraper]
    W --> C[Clean and prepare data]
    C --> M[paddy_schemes.md]
    M --> V[Text splitting and Hugging Face embeddings]
    V --> F[(FAISS vector index)]
    M --> E[LLM-based entity and relationship extraction]
    E --> J[scheme_entities.json]
    J --> N[(Neo4j Aura Knowledge Graph)]
    U[User question in Streamlit] --> H[Hybrid retrieval pipeline]
    F --> H
    N --> H
    H --> P[Question and retrieved context]
    P --> L[OpenAI LLM]
    L --> A[Generated answer and retrieved sources]
```

### How Hybrid RAG works

1. The user submits a question in Streamlit.
2. When Vector RAG is enabled, the question is used to retrieve similar chunks from FAISS.
3. When Knowledge Graph RAG is enabled, relevant schemes and their relationships are retrieved from Neo4j.
4. The selected retrieval results are combined into context.
5. The LLM generates an answer based on the available context.
6. Streamlit displays the answer and, when enabled, the retrieved sources.

In this project, “Hybrid RAG” specifically refers to the combination of vector retrieval and knowledge graph retrieval.

## 4. Technology Stack

| Component | Technology | Purpose |
| --- | --- | --- |
| Programming language | Python 3.12 | Application development |
| Web scraping | Requests, BeautifulSoup | Extract and clean website content |
| Data format | Markdown, JSON | Store documents and extracted entities |
| RAG orchestration | LangChain integrations | Load, split and retrieve documents |
| Embedding model | Hugging Face all-MiniLM-L6-v2 | Convert text into semantic vectors |
| Vector store | FAISS | Similarity search |
| Knowledge graph | Neo4j AuraDB | Store and retrieve entities and relationships |
| Database connectivity | Neo4j Python driver | Execute Cypher queries |
| Generative AI | OpenAI LLM | Entity extraction and grounded answer generation |
| Environment configuration | python-dotenv | Load API keys and database credentials |
| Frontend | Streamlit | Interactive chatbot, toggles and source inspection |

## 5. Knowledge Graph Design

The graph represents scheme information as subject–predicate–object triples.

| Subject | Relationship | Object |
| --- | --- | --- |
| Scheme | PROVIDES | Benefit, subsidy or incentive |
| Scheme | HAS_ELIGIBILITY | Eligibility condition |
| Scheme | CONTACT_OFFICER | Responsible official |
| Scheme | BELONGS_TO | Scheme category |

Example triple:

```text
Seed Village Scheme - CONTACT_OFFICER - Assistant Agricultural officer at the Village Level
```

Unlike semantic document search, graph retrieval makes the explicit relationships between schemes, benefits, eligibility conditions and officials available to the LLM.

## 6. Project Structure

```text
tnau_chatbot_hybrid_rag/
├── .streamlit/
│   └── config.toml
├── assets/
│   ├── paddy_farmer.png
│   └── paddy_field.png
├── faiss_index/              # Generated vector index
├── venv312/                  # Local virtual environment
├── .env                      # Local credentials; never commit
├── .gitignore
├── web_scraper.py            # Fetch source HTML
├── raw_schemes.html          # Downloaded website content
├── clean_schemes.py          # Prepare clean Markdown
├── paddy_schemes.md          # Source knowledge document
├── vector_rag.py             # Create and test vector retrieval
├── entity_extract.py         # Extract scheme entities and relationships
├── scheme_entities.json      # Extracted graph data
├── graph_storage.py          # Store knowledge graph in Neo4j
├── graph_rag.py              # Retrieve graph context and triples
├── hybrid_rag.py             # Combine retrieval and generate answers
├── streamlit_app.py          # Chatbot frontend
├── requirements.txt
└── README.md
```

The virtual environment, API credentials, cache files and generated vector index are local development artifacts and can be excluded from version control.

## 7. Installation and Setup

### Prerequisites

- Python 3.12
- An OpenAI API key with access to the model configured in the scripts
- A Neo4j AuraDB instance and its connection credentials
- Internet access for the source website, model downloads and hosted services

### 7.1. Set up the Python environment

Open the project folder in a Windows Command Prompt.

```cmd
python -m venv venv312
venv312\Scripts\activate
python -m pip install -r requirements.txt
python -m pip check
```

If the virtual environment already exists, simply activate it.

### 7.2. Configure environment variables

Create a local `.env` file in the project root and replace the placeholders below with your own credentials:

```dotenv
OPENAI_API_KEY=your_openai_api_key
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_neo4j_password
```

Never share or push actual API keys or database passwords to GitHub. Use a dedicated Neo4j instance for this project, rather than a database containing unrelated data.

## 8. Build and Run the Application

Run these commands from the project root with the virtual environment activated.

### 8.1. Prepare the data

```cmd
python web_scraper.py
python clean_schemes.py
```

Outputs: `raw_schemes.html` and `paddy_schemes.md`.

### 8.2. Build the vector index

```cmd
python vector_rag.py
```

Generates embeddings, saves the FAISS index and tests document retrieval.

### 8.3. Build the Knowledge Graph

```cmd
python entity_extract.py
python graph_storage.py
python graph_rag.py
```

Extracts scheme data, populates the configured Neo4j database and tests relationship retrieval.

### 8.4. Test the combined retrieval pipeline

```cmd
python hybrid_rag.py
```

### 8.5. Launch the chatbot

```cmd
streamlit run streamlit_app.py
```

Open the local Streamlit URL displayed in the terminal (typically `http://localhost:8501`).

Once the index and graph are prepared, launch the application directly without rebuilding them every time. Rebuild the retrieval data when the source content changes; review the existing graph and how the storage script handles repeated imports before re-importing.

## 9. Retrieval Modes

The frontend provides two independent retrieval controls and a separate source visibility control.

| Vector RAG | Knowledge Graph | Active mode |
| --- | --- | --- |
| ON | ON | Hybrid RAG |
| ON | OFF | Vector RAG |
| OFF | ON | Knowledge Graph RAG |
| OFF | OFF | Retrieval Disabled |

The **Show Retrieved Sources** switch controls the visibility of retrieved document chunks and graph triples. It does not enable or disable either retrieval method.

## 10. Sample Questions

- What incentives are available for paddy seed production?
- Who is eligible for the Seed Village Scheme?
- Whom should I contact for paddy seed subsidies?
- What agricultural machinery subsidies are available?
- What benefits are available for small and marginal farmers?
- Compare the Seed Village Scheme and Seed Multiplication Scheme of Paddy.
- What crop insurance schemes are available for paddy farmers?

## 11. Testing and Results

### Observed implementation results

| Metric | Result |
| --- | --- |
| Scraped website HTTP response | 200 |
| Markdown document size | 18,718 characters |
| Documents loaded | 1 |
| Vector chunks created | 24 |
| Schemes extracted and stored in Neo4j | 15 |
| Example knowledge graph retrieval | 3 schemes, 26 triples |
| Example hybrid retrieval | 3 vector chunks and 3 graph schemes |

These are the results observed in the initial project run. Counts can change if the scraped source, extraction prompt or retrieval settings change.

### Manual validation

The initial set of 10 test cases and subsequent UI regression checks were reported as passed during local testing.

Checks covered:

- Scheme benefits, eligibility and contact officer information.
- Hybrid, vector-only and graph-only retrieval modes.
- Disabling retrieval and inspecting retrieved sources.
- Source links for the displayed statistics.
- Latest answer visibility, compact header and scrollable response area.
- Previous conversation visibility and clearing chat history.

These are manual functional checks, not a formal benchmark of model accuracy or faithfulness.

## 12. Limitations

- Scheme information reflects the scraped TNAU page and may not reflect current government policy. Confirm current benefits, eligibility and application procedures with the Agriculture Department.
- Retrieval is limited to the indexed documents and stored graph.
- LLM-based extraction and answer generation may contain errors; inspect the underlying retrieved sources.
- The application requires connectivity to OpenAI and Neo4j AuraDB.
- The statistics cards show contextual rice-production information for the labelled reporting period; consult their linked official sources.
- Chat history is maintained in the current Streamlit session, not a persistent conversation database. Clearing chat removes that session's conversation history.

## 13. Learning Outcomes

This assignment provided hands-on experience with:

- Web scraping and data preparation using Python.
- Document chunking, embeddings and FAISS similarity search.
- Entity and relationship extraction using an LLM.
- Knowledge graph storage and Cypher retrieval using Neo4j.
- Combining vector and knowledge graph context for Hybrid RAG.
- Creating interactive Streamlit interfaces and retrieval controls.
- Source inspection, functional testing and user-centric UI improvements.

## 14. Acknowledgements

- [Tamil Nadu Agricultural University — Agritech Portal](https://agritech.tnau.ac.in/) for the source scheme information.
- GenAI Architect learning programme at Social Eagle for the learning assignment.

**Developed by Kosalaraman K**

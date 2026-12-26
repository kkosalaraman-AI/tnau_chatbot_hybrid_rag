from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# Step 1: Load Markdown document
loader = TextLoader("paddy_schemes.md", encoding="utf-8")
documents = loader.load()

print("Total documents:", len(documents))

# Step 2: Split documents into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150
)

chunks = splitter.split_documents(documents)

print("Total chunks:", len(chunks))

# Step 3: Load Hugging Face embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

print("Embedding model loaded successfully!")

# Step 4: Create FAISS vector store
vector_store = FAISS.from_documents(chunks, embeddings)

print("FAISS vector store created successfully!")

# Step 5: Save the vector store
vector_store.save_local("faiss_index")

print("Vector store saved successfully!")

# Step 6: Test similarity search
question = "What incentives are available for paddy seed production?"

results = vector_store.similarity_search(question, k=3)

print("\nQuestion:", question)

# Step 7: Display retrieved chunks
for i, result in enumerate(results, start=1):
    print(f"\n--- Retrieved Chunk {i} ---")
    print(result.page_content)
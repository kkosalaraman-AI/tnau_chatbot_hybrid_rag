import json
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Step 1: Load environment variables
load_dotenv()

# Step 2: Load Markdown content
with open("paddy_schemes.md", "r", encoding="utf-8") as file:
    content = file.read()

# Step 3: Initialize the LLM
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)

# Ensure the response is JSON
llm = llm.bind(response_format={"type": "json_object"})

# Step 4: Define the extraction prompt
prompt = """
Extract agricultural scheme information from the given document.

For every identified scheme, extract:
- Scheme name
- Category (Tamil Nadu State Schemes or Central Government Schemes)
- Benefits and subsidies
- Eligibility conditions
- Contact officials

Rules:
- Extract information only from the provided document.
- Do not invent missing information.
- Preserve subsidy amounts and eligibility conditions accurately.
- Keep benefits associated with their correct schemes.
- Avoid duplicate scheme records.
- Use an empty list for unavailable details.
- Read the entire document section by section.
- Extract every distinct named scheme without skipping any.
- Do not merge different schemes into a single scheme.
- Include the Land Development Scheme if present in the document.

Return the response in the following JSON structure:

{
    "schemes": [
        {
            "name": "Scheme name",
            "category": "Scheme category",
            "benefits": ["Benefit details"],
            "eligibility": ["Eligibility conditions"],
            "officials": ["Contact officer"]
        }
    ]
}

Document:
""" + content

# Step 5: Invoke the LLM
print("Extracting scheme entities...")

response = llm.invoke(prompt)

# Step 6: Convert the response into JSON
data = json.loads(response.content)

# Step 7: Save the extracted entities
with open("scheme_entities.json", "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4, ensure_ascii=False)

# Step 8: Display the extracted schemes
print("Total schemes extracted:", len(data["schemes"]))

for scheme in data["schemes"]:
    print("-", scheme["name"])

print("Entity extraction completed successfully!")
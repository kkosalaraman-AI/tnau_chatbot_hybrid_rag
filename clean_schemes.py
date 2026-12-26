from bs4 import BeautifulSoup

# Step 1: Load the saved HTML file
with open("raw_schemes.html", "rb") as file:
    soup = BeautifulSoup(file.read(), "html.parser")

# Step 2: Remove unnecessary HTML elements
for tag in soup.find_all(["script", "style"]):
    tag.decompose()

# Step 3: Preserve table rows and columns
for row in soup.find_all("tr"):

    if row.find("table"):
        continue

    cells = row.find_all(["td", "th"], recursive=False)

    values = [
        " ".join(cell.get_text(" ", strip=True).split())
        for cell in cells
    ]

    if sum(bool(value) for value in values) > 1:
        row.replace_with("\n" + " | ".join(values) + "\n")

# Step 4: Extract and clean text
text = soup.get_text(separator="\n", strip=True)

lines = []

for line in text.splitlines():
    line = " ".join(line.split())

    if line and line not in ["Top", "|", "||"]:
        lines.append(line)

# Step 5: Extract Tamil Nadu schemes
tn_start = lines.index("Tamil Nadu")
tn_end = lines.index("Kerala", tn_start + 1)

tn_schemes = lines[tn_start + 1:tn_end]

# Step 6: Extract Central Government schemes
central_start = lines.index("Central Schemes", tn_end + 1)

central_schemes = []

for line in lines[central_start + 1:]:
    if line.lower().startswith("copyright"):
        break

    central_schemes.append(line)

# Step 7: Prepare Markdown content
markdown = "# Paddy Agricultural Schemes\n\n"

markdown += (
    "Source: https://agritech.tnau.ac.in/"
    "expert_system/paddy/Schemes.html#cs\n\n"
)

markdown += "## Tamil Nadu State Schemes\n\n"
markdown += "\n\n".join(tn_schemes)

markdown += "\n\n## Central Government Schemes\n\n"
markdown += "\n\n".join(central_schemes)

# Step 8: Save the Markdown file
with open("paddy_schemes.md", "w", encoding="utf-8") as file:
    file.write(markdown)

print("Tamil Nadu content lines:", len(tn_schemes))
print("Central schemes content lines:", len(central_schemes))
print("Total characters:", len(markdown))
print("Markdown file created successfully!")
import requests
from bs4 import BeautifulSoup

# Step 1: Source website
url = "https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html#cs"

# Step 2: Fetch the website
response = requests.get(url, timeout=30)

print("Status Code:", response.status_code)

response.raise_for_status()

# Step 3: Parse the HTML content
soup = BeautifulSoup(response.content, "html.parser")

# Step 4: Display page title
print("Page Title:", soup.title.get_text(strip=True))

# Step 5: Save the original HTML content
with open("raw_schemes.html", "wb") as file:
    file.write(response.content)

# Step 6: Display a sample of extracted text
text = soup.get_text(separator="\n", strip=True)

print("\nSample Website Content:")
print(text[:1500])

print("\nHTML file saved successfully!")
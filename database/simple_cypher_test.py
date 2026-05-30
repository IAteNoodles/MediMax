import requests

# Simple POST request to Cypher endpoint
url = "http://10.26.5.29:8422/run_cypher_query"
payload = {"cypher_query": "MATCH (n:Patient) RETURN n LIMIT 5"}

response = requests.post(url, json=payload)
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")

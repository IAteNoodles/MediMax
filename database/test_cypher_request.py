#!/usr/bin/env python3
"""
Simple Python script to post a Cypher query request to the MediMax API
"""

import requests
import json

def post_cypher_query(cypher_query, host="10.26.5.29", port=8422):
    """
    Send a POST request with a Cypher query to the MediMax API
    
    Args:
        cypher_query (str): The Cypher query to execute
        host (str): The server host (default: 10.26.5.29)
        port (int): The server port (default: 8422)
    
    Returns:
        dict: The JSON response from the server
    """
    
    # Construct the URL
    url = f"http://{host}:{port}/run_cypher_query"
    
    # Prepare the JSON payload
    payload = {
        "cypher_query": cypher_query
    }
    
    # Set headers
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        # Make the POST request
        print(f"Sending POST request to: {url}")
        print(f"Payload: {json.dumps(payload, indent=2)}")
        
        response = requests.post(url, json=payload, headers=headers)
        
        # Check if request was successful
        response.raise_for_status()
        
        # Parse the JSON response
        result = response.json()
        
        print(f"Response Status: {response.status_code}")
        print(f"Response: {json.dumps(result, indent=2)}")
        
        return result
        
    except requests.exceptions.ConnectionError:
        print(f"Error: Could not connect to {url}")
        print("Make sure the server is running and accessible")
        return None
        
    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error: {e}")
        print(f"Response Status: {response.status_code}")
        if response.text:
            print(f"Response Text: {response.text}")
        return None
        
    except requests.exceptions.RequestException as e:
        print(f"Request Error: {e}")
        return None
        
    except json.JSONDecodeError:
        print("Error: Could not parse JSON response")
        print(f"Raw response: {response.text}")
        return None

def main():
    """
    Main function with example usage
    """
    
    # Example Cypher queries
    example_queries = [
        "MATCH (n:Patient) RETURN n LIMIT 5",
        "MATCH (p:Patient)-[:HAS_SYMPTOM]->(s:Symptom) RETURN p.name, s.name LIMIT 10",
        "MATCH (p:Patient)-[:TAKES_MEDICATION]->(m:Medication) RETURN p.name, m.name LIMIT 5",
        "MATCH (n) RETURN labels(n) AS node_labels, count(n) AS count ORDER BY count DESC LIMIT 10"
    ]
    
    print("=== MediMax Cypher Query Test ===\n")
    
    # Test with the query from the screenshot
    screenshot_query = "MATCH (n:Patient) RETURN n LIMIT 5"
    print("1. Testing with the query from screenshot:")
    result1 = post_cypher_query(screenshot_query)
    
    print("\n" + "="*50 + "\n")
    
    # Test with additional example queries
    for i, query in enumerate(example_queries[1:], 2):
        print(f"{i}. Testing query: {query}")
        result = post_cypher_query(query)
        print("\n" + "-"*30 + "\n")

if __name__ == "__main__":
    # Check if requests is installed
    try:
        import requests
    except ImportError:
        print("Error: 'requests' library is not installed.")
        print("Please install it using: pip install requests")
        exit(1)
    
    main()

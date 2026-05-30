"""
Streamlit App for Cypher Query Generation and Execution
This app allows users to:
1. Input natural language queries and generate Cypher queries
2. Edit and execute Cypher queries against a Neo4j endpoint
"""

import streamlit as st
import requests
import json
from typing import Dict, Any, Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import the cypher module
try:
    from cypher import CypherQueryGenerator, generate_cypher_from_text
    CYPHER_AVAILABLE = True
except ImportError as e:
    st.error(f"Could not import cypher module: {e}")
    CYPHER_AVAILABLE = False

# Configure Streamlit page
st.set_page_config(
    page_title="Cypher Query Generator & Executor",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# App title and description
st.title("🔍 Cypher Query Generator & Executor")
st.markdown("""
This application helps you generate Neo4j Cypher queries from natural language and execute them against a knowledge base.

**Features:**
- 🤖 Natural language to Cypher query conversion using Gemini AI
- ✏️ Manual Cypher query editing and validation
- 🚀 Direct execution against Neo4j knowledge base
- 📊 Formatted results display
""")

# Sidebar configuration
st.sidebar.header("Configuration")

# Check for API key
gemini_api_key = os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    st.sidebar.error("⚠️ GEMINI_API_KEY not found in environment variables")
    st.sidebar.markdown("Please set your Gemini API key in the environment or .env file")
    api_key_available = False
else:
    st.sidebar.success("✅ Gemini API key loaded")
    api_key_available = True

# Neo4j endpoint configuration
neo4j_endpoint = st.sidebar.text_input(
    "Neo4j Endpoint",
    value="10.26.5.29:8422/run_cypher_query",
    help="The endpoint where Cypher queries will be executed"
)

# Medical schema information (from fastapi_server.py)
DEFAULT_SCHEMA = """
Node Labels: Appointment, Condition, DiagnosticStudy, Encounter, LabFinding, LabReport, LabResult, LabStudy, LabTest, MedicalHistory, Medication, Observation, Patient, Patients, Person, Symptom, TestResult, Treatment

Relationship Types: CONTAINS_FINDING, CONTAINS_RESULT, DOCUMENTED_SYMPTOM, HAS_APPOINTMENT, HAS_CONDITION, HAS_ENCOUNTER, HAS_LAB_FINDING, HAS_LAB_REPORT, HAS_LAB_RESULT, HAS_LAB_STUDY, HAS_MEDICAL_HISTORY, HAS_SYMPTOM, INDICATES_CONDITION, MAY_INDICATE, REPORTED_SYMPTOM, TAKES_MEDICATION, TREATS_CONDITION

Property Keys: abnormal, abnormal_flag, age, appointment_date, appointment_id, appointment_time, appointment_type, benefit, category, city, clinical_notes, clinical_significance, complexity_score, condition_category, condition_name, condition_treated, condition_type, confidence, created_at, data, date, description, details, diagnosis_date, discontinued_date, dob, doctor, doctor_name, documented_by, dosage, dose, drug_name, duration, efficacy, encounter_date, encounter_status, encounter_type, entity_type, facility, flag, focus, frequency, full_name, gender, graph_center, historical, history_date, history_details, history_id, history_item, history_type, id, indication, interpretation, is_abnormal, is_active, is_chronic, is_continued, item, lab_date, lab_facility, lab_finding_id, lab_report_id, lab_type, last_updated, mechanism, medication_id, medicine_name, name, node_type, nodeld, nodes, normal_range, Object, observation_date, observation_name, observation_type, occupation, onset_date, onset_pattern, onset_type, ordering_doctor, ordering_provider, patient_id, prescribed_by, prescribed_date, prescriber, prescription_date, progression_time, properties, provider, reference_range, Relation, relationship_type, relationships, remarks, reported_date, result_date, result_name, result_sequence, result_status, result_type, result_value, risk_level, role, route, severity, sex, since, source_id, specialty, start_date, status, study_category, study_date, study_name, study_type, style, Subject, symptom_id, symptom_name, system, target, target_id, test_date, test_name, test_unit, test_value, time, trend, type, unit, value, visit_type, visualisation
"""

# Initialize session state
if 'generated_cypher' not in st.session_state:
    st.session_state.generated_cypher = ""
if 'execution_result' not in st.session_state:
    st.session_state.execution_result = None
if 'cypher_generator' not in st.session_state and CYPHER_AVAILABLE and api_key_available:
    try:
        st.session_state.cypher_generator = CypherQueryGenerator()
        st.session_state.cypher_generator.set_schema_info(DEFAULT_SCHEMA)
    except Exception as e:
        st.error(f"Failed to initialize Cypher generator: {e}")
        st.session_state.cypher_generator = None

def generate_cypher_query(natural_language_query: str) -> str:
    """Generate Cypher query from natural language using the cypher module"""
    try:
        if st.session_state.cypher_generator:
            return st.session_state.cypher_generator.generate_cypher_query(natural_language_query)
        else:
            # Fallback to simple function
            return generate_cypher_from_text(natural_language_query, DEFAULT_SCHEMA)
    except Exception as e:
        st.error(f"Error generating Cypher query: {e}")
        return ""

def validate_cypher_syntax(cypher_query: str) -> bool:
    """Validate Cypher syntax"""
    try:
        if st.session_state.cypher_generator:
            return st.session_state.cypher_generator.validate_cypher_syntax(cypher_query)
        else:
            # Basic validation
            return bool(cypher_query.strip()) and any(
                keyword in cypher_query.upper() 
                for keyword in ['MATCH', 'CREATE', 'MERGE', 'DELETE', 'RETURN']
            )
    except Exception as e:
        st.error(f"Error validating Cypher syntax: {e}")
        return False

def execute_cypher_query(cypher_query: str, endpoint: str) -> Dict[str, Any]:
    """Execute Cypher query against the Neo4j endpoint"""
    try:
        # Ensure the endpoint has proper URL scheme
        if not endpoint.startswith(('http://', 'https://')):
            endpoint = f"http://{endpoint}"
        
        st.info(f"🔗 Connecting to: {endpoint}")
        
        # Prepare the payload (same format as in fastapi_server.py /kb route)
        payload = {
            "cypher_query": cypher_query
        }
        
        # Display the request being sent for debugging
        st.info(f"📤 Sending payload: {json.dumps(payload, indent=2)}")
        
        # Send POST request with explicit headers
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        response = requests.post(
            endpoint,
            json=payload
        )
        
        st.info(f"📥 Response status: {response.status_code}")
        st.info(f"📥 Response headers: {dict(response.headers)}")
        
        response.raise_for_status()
        return {
            "success": True,
            "data": response.json(),
            "status_code": response.status_code
        }
        
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "Request timeout - the query took too long to execute",
            "status_code": 408
        }
    except requests.exceptions.ConnectionError as e:
        return {
            "success": False,
            "error": f"Could not connect to {endpoint}. Please check if the server is running and the URL is correct. Details: {str(e)}",
            "status_code": 503
        }
    except requests.exceptions.HTTPError as e:
        error_text = "No response text available"
        try:
            error_text = e.response.text
        except:
            pass
        return {
            "success": False,
            "error": f"HTTP error {e.response.status_code}: {error_text}",
            "status_code": e.response.status_code
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "status_code": 500
        }

# Main app layout
col1, col2 = st.columns([1, 1])

with col1:
    st.header("🤖 Natural Language to Cypher")
    
    # Natural language input
    natural_query = st.text_area(
        "Enter your question in natural language:",
        height=100,
        placeholder="e.g., 'Show me all patients with diabetes' or 'Find medications for patient ID 7'",
        help="Ask questions about patients, conditions, medications, lab results, etc."
    )
    
    # Generate button
    if st.button("🔄 Generate Cypher Query", type="primary", disabled=not (CYPHER_AVAILABLE and api_key_available)):
        if natural_query.strip():
            with st.spinner("Generating Cypher query..."):
                cypher_result = generate_cypher_query(natural_query.strip())
                if cypher_result:
                    st.session_state.generated_cypher = cypher_result
                    st.rerun()
        else:
            st.warning("Please enter a natural language query first.")
    
    # Display generated Cypher
    if st.session_state.generated_cypher:
        st.subheader("Generated Cypher Query:")
        st.code(st.session_state.generated_cypher, language="cypher")
        
        # Validation
        is_valid = validate_cypher_syntax(st.session_state.generated_cypher)
        if is_valid:
            st.success("✅ Cypher syntax appears valid")
        else:
            st.warning("⚠️ Cypher syntax may have issues")
        
        # Copy to editor button
        if st.button("📝 Copy to Cypher Editor"):
            st.session_state.cypher_editor_content = st.session_state.generated_cypher
            st.rerun()

with col2:
    st.header("✏️ Cypher Query Editor & Executor")
    
    # Initialize editor content
    if 'cypher_editor_content' not in st.session_state:
        st.session_state.cypher_editor_content = ""
    
    # Cypher query editor
    cypher_query = st.text_area(
        "Edit or enter Cypher query:",
        value=st.session_state.cypher_editor_content,
        height=150,
        placeholder="MATCH (p:Patient) RETURN p LIMIT 10",
        help="You can manually edit the generated query or write your own Cypher query here."
    )
    
    # Update session state
    st.session_state.cypher_editor_content = cypher_query
    
    # Execution controls
    col2a, col2b = st.columns([1, 1])
    
    with col2a:
        if st.button("🚀 Execute Query", type="primary"):
            if cypher_query.strip():
                with st.spinner("Executing Cypher query..."):
                    result = execute_cypher_query(cypher_query.strip(), neo4j_endpoint)
                    st.session_state.execution_result = result
                    st.rerun()
            else:
                st.warning("Please enter a Cypher query to execute.")
    
    with col2b:
        if st.button("🧹 Clear"):
            st.session_state.cypher_editor_content = ""
            st.session_state.execution_result = None
            st.rerun()

# Results section
if st.session_state.execution_result:
    st.header("📊 Query Results")
    
    result = st.session_state.execution_result
    
    if result["success"]:
        st.success(f"✅ Query executed successfully (Status: {result['status_code']})")
        
        # Display results
        if result["data"]:
            st.subheader("Results:")
            
            # Try to format the data nicely
            try:
                if isinstance(result["data"], dict):
                    # If it's a dict, show it as JSON
                    st.json(result["data"])
                elif isinstance(result["data"], list):
                    # If it's a list, try to show as dataframe or JSON
                    if result["data"]:
                        try:
                            import pandas as pd
                            df = pd.DataFrame(result["data"])
                            st.dataframe(df, use_container_width=True)
                        except:
                            st.json(result["data"])
                    else:
                        st.info("Query executed but returned no results.")
                else:
                    st.text(str(result["data"]))
            except Exception as e:
                st.error(f"Error displaying results: {e}")
                st.text(str(result["data"]))
        else:
            st.info("Query executed successfully but returned no data.")
            
    else:
        st.error(f"❌ Query execution failed (Status: {result.get('status_code', 'Unknown')})")
        st.error(f"Error: {result['error']}")

# Example queries section
with st.expander("📝 Example Queries", expanded=False):
    st.markdown("""
    Here are some example natural language queries you can try:
    
    **Patient Queries:**
    - "Show me all patients"
    - "Find patient with ID 7"
    - "Get patients older than 60"
    
    **Medical Condition Queries:**
    - "Show all patients with diabetes"
    - "Find patients with cardiovascular conditions"
    - "List all medical conditions in the database"
    
    **Medication Queries:**
    - "What medications does patient 7 take?"
    - "Show all patients taking insulin"
    - "List all medications for diabetes"
    
    **Lab Results:**
    - "Show lab results for patient 7"
    - "Find abnormal lab findings"
    - "Get recent test results"
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>Cypher Query Generator & Executor | Powered by Gemini AI & Neo4j</p>
</div>
""", unsafe_allow_html=True)
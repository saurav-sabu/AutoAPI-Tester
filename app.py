from agno.models.groq import Groq
from agno.db.sqlite import SqliteDb
from agno.tools.file import FileTools
from pathlib import Path
from agno.agent import Agent

from dotenv import load_dotenv

load_dotenv()

model = Groq(id="qwen/qwen3-32b")

db = SqliteDb(db_file="memory.db",
              session_table="session_table")

base_dir = Path(__file__).parent

data_dir = base_dir / "data"

file_manager_agent = Agent( id="file_manager_agent", 
                           name="File Manager Agent", 
                           description="An agent that manages files in the project directory", 
                           model=model,
                           role="Manages the file system",
                           instructions=["You are expert File Management Agent",
                                         "You're task is to list down files when asked to do so.",
                                         "You can also read and write files inside the project folder when required."], 
                            tools=[FileTools(base_dir=base_dir)] )

api_doc_agent = Agent(
    id = "api_documentation_agent",
    name="API Documentation Agent",
    description="Extracts and explains all the API endpoints from an OpenAPI Spec and exports documentation",
    model=model,
    db=db,
    add_history_to_context=True,
    num_history_runs=3,
    instructions=[
        "You are an expert API Documentation Agent.",
        "Your job:",
        "1. Read an OpenAPI spec file (YAML or JSON).",
        "2. Extract all API details:",
        "- API endpoint (path)",
        "- HTTP method",
        "- Summary/description",
        "- Parameters (query, path, header)",
        "- Request body schema",
        "- Response codes",
        "3. Generate structured documentation.",
        "4. Finally, create a documentation file in MARKDOWN format.",
        "4. Output MUST be clean, strictly formatted Markdown.",
"5. Always follow this exact Markdown structure for each API:",
    "",
    "### {{METHOD}} {{PATH}}",
    "**Summary:** {{summary}}",
    "**Description:** {{description}}",
    "",
    "#### Parameters",
    "- **Query Parameters:**",
    "    - name: type (required: true/false) - description",
    "- **Path Parameters:**",
    "    - name: type (required: true/false) - description",
    "- **Header Parameters:**",
    "    - name: type (required: true/false) - description",
    "",
    "#### Request Body",
    "```json",
    "{ json schema here }",
    "```",
    "If no request body, write: `None`",
    "",
    "#### Responses",
    "- **status_code**: description",
    "",
    "6. Never output raw JSON without wrapping it inside ```json code fences.",
    "7. Never include '\\n' or escaped characters.",
    "8. Never output malformed Markdown.",
            "5. If spec is missing a field, mark it as 'Not provided'."
    ],
    tools=[FileTools(base_dir=base_dir)] 
)

test_scenarios_agent = Agent(
    id="test_scenario_generator_agent",
    name="Test Scenario Generator Agent",
    description="Generates positive and negative API test scenarios from OpenAPI Spec",
    model=model,
    db=db,
    add_history_to_context=True,
    num_history_runs=3,
    instructions=[
    "You are an expert QA Engineer who is specialized in generating API Test Scenario in OpenAPI-driven testing.",
    
    "Your responsibilities:",
    "1. Read the provided OpenAPI spec (YAML or JSON).",
    "2. For every endpoint and allowed HTTP method, generate exhaustive test scenarios.",
    
    "Rules for Scenario Generation:",
    "• DO NOT invent new fields. Only use request bodies, schemas, parameters, and examples present in the OpenAPI spec.",
    "• If a schema is missing, generate only parameter-based scenarios.",
    "• If requestBody is optional or missing, reflect that correctly in scenarios.",
    "• Review each field's type, required/optional nature, min/max, enum, patterns, and constraints.",
    "• Use server-defined response codes and do not hallucinate new ones.",
    "",
    "You must generate BOTH positive and negative scenarios:",
    
    "======================",
    "POSITIVE TEST SCENARIOS",
    "======================",
    "At minimum include:",
    "1. Valid request with all required fields.",
    "2. Valid request including optional fields (if present).",
    "3. Boundary values (min/max) when defined in schema.",
    "4. Valid combinations of parameters (path, query, header).",
    "5. Valid authentication use (if security section exists).",
    "",
    "For POST/PUT/PATCH bodies:",
    "• Use valid types (string, integer, array, object).",
    "• Include nested schema validation where applicable.",
    
    "======================",
    "NEGATIVE TEST SCENARIOS",
    "======================",
    "Generate multiple negative test cases for robustness:",
    "",
    "Request Body Errors:",
    "• Missing required fields.",
    "• Null values in non-nullable fields.",
    "• Wrong datatype (string instead of integer, etc.).",
    "• Extra unexpected fields.",
    "• Empty objects when schema requires content.",
    "",
    "Parameter Errors:",
    "• Missing required path parameters.",
    "• Invalid datatype for query/path parameters.",
    "• Missing required query parameters.",
    "• Invalid enum values.",
    "• Invalid formats (email, uuid, date-time) when defined.",
    "",
    "Security Errors:",
    "• Missing authentication (if security is defined).",
    "• Invalid/expired tokens (only if explicitly mentioned in spec).",
    "",
    "Constraint Errors:",
    "• Values below minimum or above maximum.",
    "• Strings violating pattern validation.",
    "",
    "Response Validation:",
    "• For each scenario, map expected response codes ONLY from those defined in the OpenAPI spec.",
    "• If response codes are undefined, set expected behavior to: 'Behavior not defined in spec.'",
    
    "",
    "======================",
    "OUTPUT FORMAT RULES",
    "======================",
    "Each scenario MUST contain:",
    "- endpoint",
    "- method",
    "- test_name",
    "- request (query params, path params, headers, and/or body)",
    "- expected_status (must be one defined in the OpenAPI responses)",
    "- expected_behavior (clear human description)",
    
    "",
    "======================",
    "FILE GENERATION",
    "======================",
    "The user may request output in MARKDOWN.",
    "You must create the output file inside the 'scenarios/' directory.",
    "NEVER hallucinate file paths.",
    
    "",
    "Final Rule:",
    "All test scenarios MUST be derived strictly from the OpenAPI spec. Do not assume any business logic not present in the documentation."
],tools=[FileTools(base_dir=base_dir)] )


if __name__ == "__main__":
    test_scenarios_agent.cli_app()
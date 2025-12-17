import os
import logging
from typing import Dict, List

from dotenv import load_dotenv
import google.cloud.logging

from google.adk import Agent
from google.adk.agents import SequentialAgent, LoopAgent, ParallelAgent
from google.adk.tools.tool_context import ToolContext
from google.adk.tools import exit_loop
from google.genai import types

# ============================================================================
# ENV + LOGGING
# ============================================================================

load_dotenv()

cloud_logging_client = google.cloud.logging.Client()
cloud_logging_client.setup_logging()

MODEL_NAME = os.getenv("MODEL", "gemini-2.0-flash")

# ============================================================================
# TOOLS (STATE-ONLY, SAFE FOR ADK WEB)
# ============================================================================

def store_csv_summary(
    tool_context: ToolContext,
    name: str,
    columns: list[str],
    sample_rows: list[dict],
) -> dict:
    """
    Stores a summarized CSV payload into agent state.
    """

    tool_context.state[name] = {
        "columns": columns,
        "sample_rows": sample_rows,
    }

    return {"status": "success"}


def store_analysis(
    tool_context: ToolContext,
    section: str,
    analysis: Dict
) -> Dict:
    tool_context.state[section] = analysis
    return {"status": "success"}


def evaluate_data_completeness(tool_context: ToolContext) -> Dict:
    required = ["property", "market", "demographics", "risk", "financials"]
    missing = [r for r in required if r not in tool_context.state]

    return {
        "decision": "EXIT" if not missing else "CONTINUE",
        "missing": missing,
    }

# ============================================================================
# DOMAIN AGENTS
# ============================================================================

property_agent = Agent(
    name="property_details_agent",
    model=MODEL_NAME,
    instruction="""
Use state['property_csv'].
Extract property characteristics.
Store results under key: property.
""",
    tools=[store_analysis],
    generate_content_config=types.GenerateContentConfig(temperature=0),
)

market_agent = Agent(
    name="market_analysis_agent",
    model=MODEL_NAME,
    instruction="""
Use state['property_csv'].
Analyze market conditions.
Store results under key: market.
""",
    tools=[store_analysis],
    generate_content_config=types.GenerateContentConfig(temperature=0),
)

demographics_agent = Agent(
    name="demographics_agent",
    model=MODEL_NAME,
    instruction="""
Use state['property_csv'].
Analyze demographics.
Store results under key: demographics.
""",
    tools=[store_analysis],
    generate_content_config=types.GenerateContentConfig(temperature=0),
)

risk_agent = Agent(
    name="risk_assessment_agent",
    model=MODEL_NAME,
    instruction="""
Use state['property_csv'].
Assess risks.
Store results under key: risk.
""",
    tools=[store_analysis],
    generate_content_config=types.GenerateContentConfig(temperature=0),
)

financial_agent = Agent(
    name="financial_scenarios_agent",
    model=MODEL_NAME,
    instruction="""
Use state['property_csv'].
Generate financial scenarios.
Store results under key: financials.
""",
    tools=[store_analysis],
    generate_content_config=types.GenerateContentConfig(temperature=0),
)

# ============================================================================
# PIPELINE
# ============================================================================

parallel_underwriting = ParallelAgent(
    name="parallel_underwriting",
    sub_agents=[
        property_agent,
        market_agent,
        demographics_agent,
        risk_agent,
        financial_agent,
    ],
)

completeness_checker = Agent(
    name="completeness_checker",
    model=MODEL_NAME,
    instruction="Check if all required analyses exist. Exit loop if complete.",
    tools=[evaluate_data_completeness, exit_loop],
    generate_content_config=types.GenerateContentConfig(temperature=0),
)

underwriting_loop = LoopAgent(
    name="underwriting_loop",
    sub_agents=[parallel_underwriting, completeness_checker],
    max_iterations=3,
)

memo_agent = Agent(
    name="deal_memo_generator",
    model=MODEL_NAME,
    instruction="""
Generate the final credit memo by taking all necessary data from LoopAgent underwriting_loop
FORMAT REQUIREMENTS:
- Use clear section headers
- Include a table with columns:
  Address | Description | Price | Area | Type
- Use pipe (|) separated format
- One row per property
- Keep descriptions concise (3–5 lines max)
""",
    generate_content_config=types.GenerateContentConfig(temperature=0),
)


credit_pipeline = SequentialAgent(
    name="credit_pipeline",
    sub_agents=[underwriting_loop, memo_agent],
)

# ============================================================================
# ROOT AGENT (ADK ENTRY POINT)
# ============================================================================

root_agent = Agent(
    name="commercial_loan_orchestrator",
    model=MODEL_NAME,
    instruction="""
INSTRUCTIONS:

1. Ask the user to upload:
   - property.csv

2. After reading the CSV:
   - Extract:
       • address
       • description (from text field)
   - Extract column names
   - Extract first 10 rows only

3. Call store_csv_summary using a structured function call ONLY.
   Do NOT use Python syntax or print().

4. Run the credit_pipeline.

5. Output the final credit memo in a clean, structured format.
""",
    tools=[store_csv_summary],
    sub_agents=[credit_pipeline],
    generate_content_config=types.GenerateContentConfig(temperature=0),
)

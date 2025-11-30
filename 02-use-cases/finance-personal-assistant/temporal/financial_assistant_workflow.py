
import asyncio
from datetime import timedelta, datetime
from temporalio import workflow
from models import FinancialReport, BedrockInvocationRequest

@workflow.defn
class FinancialAssistantWorkflow:
    """Workflow that orchestrates the activity calls."""

    @workflow.run
    async def run(self, prompt: str) -> str:
        workflow.logger.info("🚀 Workflow started")
        
        # First, execute the budget agent activity
        budget_result = await workflow.execute_activity(
            "budget_agent_activity",
            args=[prompt],
            start_to_close_timeout=timedelta(seconds=10),
        )
        workflow.logger.info("✅ Budget agent activity completed")
        
        # Reconstruct FinancialReport from dict (Temporal deserializes Pydantic models to dicts)
        if isinstance(budget_result, dict):
            financial_report = FinancialReport(**budget_result)
        else:
            financial_report = budget_result
        
        # Convert FinancialReport to JSON string using Pydantic's built-in method
        report_json = financial_report.model_dump_json(indent=2)
        format_prompt = f"""Please format the following financial report data into clear, readable text:

{report_json}"""
        
        # Create Bedrock invocation request
        bedrock_request = BedrockInvocationRequest(
            prompt=format_prompt,
            model_id="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
            region_name="us-west-2",
            max_tokens=2000,
        )
        
        # Then, format the result using the generic LLM activity
        formatted_result = await workflow.execute_activity(
            "invoke_bedrock_model",
            args=[bedrock_request],
            start_to_close_timeout=timedelta(seconds=30),
        )
        workflow.logger.info("✅ LLM format activity completed")
        workflow.logger.info("✅ Workflow finished")
        
        return formatted_result
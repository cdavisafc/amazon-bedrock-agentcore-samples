
import asyncio
from datetime import timedelta, datetime
from temporalio import workflow

@workflow.defn
class FinancialAssistantWorkflow:
    """Workflow that orchestrates the activity call."""

    @workflow.run
    async def run(self, prompt: str) -> str:
        workflow.logger.info("🚀 Workflow started")
        result = await workflow.execute_activity(
            "budget_agent_activity",
            args=[prompt],
            start_to_close_timeout=timedelta(seconds=10),
        )
        workflow.logger.info("✅ Workflow finished")
        return f"Workflow result: {result}"
import asyncio
import os
import logging

from temporalio.client import Client
from temporalio.worker import Worker

from financial_assistant_workflow import FinancialAssistantWorkflow
from budget_agent_activity import budget_agent_activity
from temporalio.contrib.pydantic import pydantic_data_converter

from bedrock_agentcore import BedrockAgentCoreApp

app = BedrockAgentCoreApp()
client = None

async def run_temporal_worker():
    global client

    # Get Temporal configuration from environment variables
    temporal_address = os.getenv("TEMPORAL_ADDRESS", "us-east-1.aws.api.temporal.io:7233")
    temporal_namespace = os.getenv("TEMPORAL_NAMESPACE", "default")
    temporal_api_key = os.getenv("TEMPORAL_API_KEY") 

    print(f"Connecting to Temporal Cloud at {temporal_address}...")
    client = await Client.connect(
        temporal_address,
        namespace=temporal_namespace,
        tls=True,  # Enable TLS for cloud connection
        rpc_metadata={
            "authorization": f"Bearer {temporal_api_key}"
        },
        data_converter=pydantic_data_converter
    )
    print("✅ Connected to Temporal Cloud")

    worker = Worker(
        client,
        task_queue="financial-assistant-task-queue",
        workflows=[
            FinancialAssistantWorkflow,
        ],
        activities=[
            budget_agent_activity,
        ],
    )
    await worker.run()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.entrypoint
async def invoke(payload):
    if client is None:
        asyncio.create_task(run_temporal_worker()) # start the worker in the background
        return "worker started"
    else:
        user_message = payload["prompt"]
        logger.info("worker was already started %s", payload)
        return f"worker kept alive: {payload}"

# async def main():
#     # Run both the Temporal worker and the BedrockAgentCoreApp concurrently
#     await asyncio.gather(
#         run_temporal_worker(),
#         asyncio.to_thread(app.run)
#     )

# if __name__ == "__main__":
#     asyncio.run(main())

if __name__ == "__main__":
    app.run()
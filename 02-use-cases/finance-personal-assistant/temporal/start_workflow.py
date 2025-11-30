import asyncio
import os

from temporalio.client import Client

from financial_assistant_workflow import FinancialAssistantWorkflow
from temporalio.contrib.pydantic import pydantic_data_converter


async def main():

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

    # Submit the Hello World workflow for execution
    result = await client.execute_workflow(
        FinancialAssistantWorkflow.run,
        "Generate a comprehensive financial report for someone earning $6000/month with $800 dining expenses.",
        id="financial-assistant-workflow",
        task_queue="financial-assistant-task-queue",
    )
    print(f"Result: {result}")


if __name__ == "__main__":
    asyncio.run(main())

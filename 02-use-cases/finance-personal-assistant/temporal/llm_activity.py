import json
import boto3
from temporalio import activity
from models import BedrockInvocationRequest


@activity.defn
async def invoke_bedrock_model(request: BedrockInvocationRequest) -> str:
    """
    Generic activity that invokes a Bedrock model with a prompt.
    
    Args:
        request: BedrockInvocationRequest containing prompt and model configuration
        
    Returns:
        The model's response as a string
    """
    activity.logger.info(f"Invoking Bedrock model: {request.model_id}")
    
    # Initialize Bedrock runtime client
    bedrock_runtime = boto3.client('bedrock-runtime', region_name=request.region_name)
    
    # Prepare the request body for Claude models
    request_body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": request.max_tokens,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": request.prompt
                    }
                ]
            }
        ]
    }
    
    # Add temperature if provided
    if request.temperature is not None:
        request_body["temperature"] = request.temperature
    
    try:
        # Invoke the model
        response = bedrock_runtime.invoke_model(
            modelId=request.model_id,
            contentType="application/json",
            accept="application/json",
            body=json.dumps(request_body)
        )
        
        # Parse the response
        response_body = json.loads(response['body'].read())
        
        # Extract the text from Claude's response
        response_text = ""
        if 'content' in response_body:
            for content_block in response_body['content']:
                if content_block.get('type') == 'text':
                    response_text += content_block.get('text', '')
        
        activity.logger.info("✅ Bedrock model invocation completed")
        return response_text
        
    except Exception as e:
        activity.logger.error(f"Error invoking Bedrock model: {str(e)}")
        raise


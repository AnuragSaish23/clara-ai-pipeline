import os
import json
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel
from typing import List, Optional
from utils import logger, save_json, load_file

load_dotenv()

# Define the structured output schema using Pydantic
class AccountMemo(BaseModel):
    account_id: str
    company_name: str
    business_hours: str
    office_address: Optional[str]
    services_supported: List[str]
    emergency_definition: List[str]
    emergency_routing_rules: str
    non_emergency_routing_rules: str
    call_transfer_rules: str
    integration_constraints: str
    after_hours_flow_summary: str
    office_hours_flow_summary: str
    questions_or_unknowns: Optional[str]
    notes: Optional[str]

class Extractor:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing from environment variables.")
        self.client = genai.Client(api_key=api_key)

    def extract_memo(self, transcript: str, account_id: str) -> dict:
        """
        Uses Gemini to extract structured data from a transcript.
        If any data is missing from the transcript, the model should explain it in `questions_or_unknowns`.
        """
        prompt = f"""
You are an expert AI operation engineer tasked with onboarding a new client onto the Clara AI answering agent.
You have been provided with a transcript of a call with the client.
Your job is to extract the following information strictly based on the transcript. DO NOT hallucinate or invent any missing details.

Extract the information into the structured JSON format provided.

Account ID: {account_id}

If any critical configurations (like business hours or emergency rules) are NOT mentioned in the transcript at all, leave them empty or very basic, and explicitly note these missing details in the `questions_or_unknowns` field.

TRANSCRIPT:
{transcript}
"""
        logger.info(f"Extracting account memo for {account_id} using Gemini...")
        
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config={
                    'response_mime_type': 'application/json',
                    'response_schema': AccountMemo,
                },
            )
            
            # The response text should be a valid JSON string matching the schema
            memo_dict = json.loads(response.text)
            
            # Ensure the account_id matches what was requested
            memo_dict['account_id'] = account_id
            
            return memo_dict
            
        except Exception as e:
            logger.error(f"Failed to extract memo for {account_id}: {str(e)}")
            raise

if __name__ == "__main__":
    # Test the extractor on the demo transcript
    try:
        extractor = Extractor()
        transcript = load_file(r"C:\Users\druma\Desktop\Clara AI Submission\data\transcripts\demo\Ben_Electric_Demo.txt")
        memo = extractor.extract_memo(transcript, "bens_electric")
        save_json(memo, r"C:\Users\druma\Desktop\Clara AI Submission\outputs\accounts\bens_electric\v1\account_memo.json")
        logger.info("Successfully extracted and saved v1 account memo.")
    except Exception as e:
        logger.error(f"Error during test extraction: {e}")

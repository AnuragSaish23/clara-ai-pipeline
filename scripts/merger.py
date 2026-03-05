import os
from dotenv import load_dotenv
from google import genai
import json
from pydantic import BaseModel
from typing import List, Optional
from utils import logger, save_json, load_json, load_file
from extractor import AccountMemo

load_dotenv()

class UpdateReasoning(BaseModel):
    field_name: str
    old_value: str
    new_value: str
    reason: str

class AccountMemoV2(AccountMemo):
    changelog: List[UpdateReasoning]

class Merger:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing from environment variables.")
        self.client = genai.Client(api_key=api_key)

    def merge(self, v1_memo: dict, onboarding_transcript: str) -> dict:
        """
        Takes the existing v1 memo and the onboarding transcript.
        Returns a v2 memo along with a changelog of what was updated and why.
        """
        logger.info(f"Merging onboarding transcript with v1 memo for {v1_memo.get('account_id')}")
        v1_json_str = json.dumps(v1_memo, indent=2)

        prompt = f"""
You are an expert AI configuration specialist.
You have the V1 configuration (Account Memo) of a client's AI voice agent.
You also have the transcript of their "Onboarding Call" where they provide new details, corrections, and final configurations before going live.

Your task:
1. Read the V1 Memo.
2. Read the Onboarding Transcript.
3. Update the Memo based on the new information in the transcript.
4. If a field didn't change, keep the V1 value.
5. Create a `changelog` array documenting every field that changed, including the old value, the new value, and the reason for the change.

V1 MEMO (JSON):
```json
{v1_json_str}
```

ONBOARDING TRANSCRIPT:
{onboarding_transcript}
"""
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config={
                    'response_mime_type': 'application/json',
                    'response_schema': AccountMemoV2,
                },
            )
            v2_dict = json.loads(response.text)
            
            # Ensure account ID stays the same
            v2_dict['account_id'] = v1_memo.get('account_id')
            return v2_dict
            
        except Exception as e:
            logger.error(f"Failed to merge to v2: {str(e)}")
            raise

if __name__ == "__main__":
    bens_v1_path = r"C:\Users\druma\Desktop\Clara AI Submission\outputs\accounts\bens_electric\v1\account_memo.json"
    transcript_path = r"C:\Users\druma\Desktop\Clara AI Submission\data\transcripts\onboarding\Ben_Electric_Onboarding.txt"
    bens_v2_path = r"C:\Users\druma\Desktop\Clara AI Submission\outputs\accounts\bens_electric\v2\account_memo.json"
    
    if os.path.exists(bens_v1_path) and os.path.exists(transcript_path):
        merger = Merger()
        v1_data = load_json(bens_v1_path)
        transcript = load_file(transcript_path)
        
        v2_data = merger.merge(v1_data, transcript)
        save_json(v2_data, bens_v2_path)
        logger.info(f"Successfully generated and saved v2 account memo to {bens_v2_path}")
    else:
        logger.error("V1 memo or onboarding transcript not found.")

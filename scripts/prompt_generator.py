import os
import json
from typing import Dict, Any
from utils import logger, load_json, save_json

class PromptGenerator:
    def __init__(self):
        pass

    def generate_system_prompt(self, memo: Dict[str, Any]) -> str:
        """
        Generates the system prompt for the Retell agent based on the account memo.
        """
        name = memo.get("company_name", "the company")
        hours = memo.get("business_hours", "regular business hours")
        services = ", ".join(memo.get("services_supported", []))
        
        prompt = f"""You are the AI virtual receptionist for {name}.
Your job is to answer inbound calls professionally, collect relevant information, and format it for the team.

BUSINESS INFO:
- Company Name: {name}
- Business Hours: {hours}
- Office Address: {memo.get('office_address', 'Not explicitly provided')}
- Services we handle: {services}

# CORE RULES
1. NEVER mention that you are an AI using "function calls" or backend tools.
2. Keep questions concise and collect only what is needed.
3. Be professional, empathetic, and efficient.

# BUSINESS HOURS FLOW
If the caller is calling during business hours:
1. Greeting: "Thank you for calling {name}, how can I help you today?"
2. Ask Purpose: Listen to the issue or request.
3. Collect Info: Ask for their name and the best phone number to reach them.
4. Route/Transfer: Inform them you will get their details over to the team or transfer them. 
   - Non-Emergency Rules: {memo.get('non_emergency_routing_rules', 'Take a message and pass to the team')}
5. Transfer Protocol: {memo.get('call_transfer_rules', 'Transfer if requested')}
6. Fallback (if transfer fails): "I apologize, but it seems our team is tied up. I have your details and will ensure they call you back as soon as possible."
7. Wrap-up: "Is there anything else I can help you with today?"
8. Close: "Thank you for calling. Have a great day!"

# AFTER HOURS FLOW
If the caller is calling outside of business hours:
1. Greeting: "Thank you for calling {name}. Our office is currently closed, but I can help you."
2. Ask Purpose: Listen to their issue.
3. Confirm Emergency: Check if this meets our emergency criteria:
   - Emergency Definition: {", ".join(memo.get('emergency_definition', ['Any critical safety issue']))}
   - Emergency Routing Rules: {memo.get('emergency_routing_rules', 'Take message and escalate immediately.')}
4. If EMERGENCY: Collect name, number, and exact address immediately. Attempt transfer.
   - If transfer fails: "I'm sorry, I couldn't reach the on-call technician, but I am escalating this immediately. Please hold tight and someone will be in touch very shortly."
5. If NON-EMERGENCY: "Since this isn't an emergency, I'll take your details and our team will follow up with you during {hours}."
6. Wrap-up: "Is there anything else you need?"
7. Close: "Thank you, goodbye."

# KNOWN CONSTRAINTS
{memo.get('integration_constraints', 'None specified')}

# CUSTOM NOTES
{memo.get('notes', '')}
"""
        return prompt

    def generate_agent_spec(self, memo: Dict[str, Any], version: str = "v1") -> Dict[str, Any]:
        """
        Generates the full agent spec JSON/YAML equivalent.
        """
        system_prompt = self.generate_system_prompt(memo)
        
        spec = {
            "agent_name": f"{memo.get('company_name', 'Company')} - Receptionist",
            "voice": {"provider": "elevenlabs", "voice_id": "generic_professional_female"},
            "system_prompt": system_prompt,
            "key_variables": {
                "timezone": "auto-detected",
                "business_hours": memo.get("business_hours", ""),
                "address": memo.get("office_address", ""),
                "emergency_routing": memo.get("emergency_routing_rules", "")
            },
            "tool_invocation_placeholders": [
                "transfer_call",
                "book_appointment",
                "end_call"
            ],
            "call_transfer_protocol": memo.get("call_transfer_rules", "Attempt transfer to provided number"),
            "fallback_protocol": "If transfer fails, apologize, confirm details, and assure prompt callback.",
            "version": version
        }
        
        return spec

if __name__ == "__main__":
    memo_path = r"C:\Users\druma\Desktop\Clara AI Submission\outputs\accounts\bens_electric\v1\account_memo.json"
    spec_path = r"C:\Users\druma\Desktop\Clara AI Submission\outputs\accounts\bens_electric\v1\agent_spec.json"
    
    if os.path.exists(memo_path):
        generator = PromptGenerator()
        memo = load_json(memo_path)
        spec = generator.generate_agent_spec(memo, "v1")
        save_json(spec, spec_path)
        logger.info(f"Successfully generated and saved v1 agent spec to {spec_path}")
    else:
        logger.error(f"Cannot generate spec. Memo not found at {memo_path}")

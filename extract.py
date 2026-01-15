import os
import json
import time
from dotenv import load_dotenv
from groq import Groq
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from groq import RateLimitError
from prompts import get_system_prompt_v7 

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Loading port codes reference once
with open('port_codes_reference.json', 'r') as f:
    PORT_CODES_REFERENCE = json.load(f)

# Create a mapping for quick lookups - use email-context-aware matching
PORT_CODE_MAP = {}
for port in PORT_CODES_REFERENCE:
    code = port['code']
    name = port['name']
    if code not in PORT_CODE_MAP:
        PORT_CODE_MAP[code] = []
    PORT_CODE_MAP[code].append(name)

@retry(
    wait=wait_exponential(multiplier=3, min=20, max=120),
    stop=stop_after_attempt(5),
    retry=retry_if_exception_type(RateLimitError)
)
def extract_email_data(email_text, system_prompt):
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": email_text}
        ],
        temperature=0,
        response_format={"type": "json_object"}
    )
    
    content = completion.choices[0].message.content
    data = json.loads(content)
    
    # Handleing cases if llm returns a list instead of dict
    if isinstance(data, list):
        return data[0]
    return data

def validate_and_fix_extraction(data, email_id):
    required_fields = {
        "product_line": None,
        "origin_port_code": None,
        "origin_port_name": None,
        "destination_port_code": None,
        "destination_port_name": None,
        "incoterm": "FOB",
        "cargo_weight_kg": None,
        "cargo_cbm": None,
        "is_dangerous": False
    }
    
    for field, default in required_fields.items():
        if field not in data or data[field] == "":
            data[field] = default
    
    # Round numeric fields to 2 decimals
    if data.get("cargo_weight_kg") is not None:
        try:
            data["cargo_weight_kg"] = round(float(data["cargo_weight_kg"]), 2)
        except (ValueError, TypeError):
            data["cargo_weight_kg"] = None
    
    if data.get("cargo_cbm") is not None:
        try:
            data["cargo_cbm"] = round(float(data["cargo_cbm"]), 2)
        except (ValueError, TypeError):
            data["cargo_cbm"] = None
    
    # Validate port codes and ensuring canonical names

    origin_code = data.get("origin_port_code")
    origin_name = data.get("origin_port_name")
    dest_code = data.get("destination_port_code")
    dest_name = data.get("destination_port_name")
    
    if origin_code and origin_code in PORT_CODE_MAP:
        if origin_name not in PORT_CODE_MAP[origin_code]:
            data["origin_port_name"] = PORT_CODE_MAP[origin_code][0]
    
    if dest_code and dest_code in PORT_CODE_MAP:
        if dest_name not in PORT_CODE_MAP[dest_code]:
            data["destination_port_name"] = PORT_CODE_MAP[dest_code][0]
    
    if data.get("incoterm"):
        data["incoterm"] = data["incoterm"].upper()
    
    return data

def main():
    # Loading input emails
    with open('emails_input.json', 'r') as f:
        emails = json.load(f)

    results = []
    if os.path.exists('output.json'):
        try:
            with open('output.json', 'r') as f:
                results = json.load(f)
        except:
            results = []
    
    processed_ids = {r['id'] for r in results}
    
    # v7 prompt
    system_prompt = get_system_prompt_v7(PORT_CODES_REFERENCE)

    for i, email in enumerate(emails):
        if email['id'] in processed_ids:
            continue
            
        email_content = f"Subject: {email['subject']}\nBody: {email['body']}"
        print(f"[{i+1}/50] Processing {email['id']}...", end=" ", flush=True)
        
        try:
            data = extract_email_data(email_content, system_prompt)
            data["id"] = email["id"]
            
            data = validate_and_fix_extraction(data, email["id"])
            
            results.append(data)
            print("Done", flush=True)

            with open('output.json', 'w') as f:
                json.dump(results, f, indent=2)
            
        except Exception as e:
            print(f"Error: {e}", flush=True)
            error_data = {
                "id": email["id"],
                "product_line": None,
                "origin_port_code": None,
                "origin_port_name": None,
                "destination_port_code": None,
                "destination_port_name": None,
                "incoterm": "FOB",
                "cargo_weight_kg": None,
                "cargo_cbm": None,
                "is_dangerous": False
            }
            results.append(error_data)
            with open('output.json', 'w') as f:
                json.dump(results, f, indent=2)
        
        # 20s delay for models stability
        if i < len(emails) - 1:
            time.sleep(20)

    print("\n Extraction complete Results is in output.json")

if __name__ == "__main__":
    main()



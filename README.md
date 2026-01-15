# Task Harmony – Backend / AI Engineer Assessment

**Candidate:** Dhimanth Shetty
**Submission Date:** January 15, 2026  


## Accuracy Metrics

PER-FIELD ACCURACY:
--------------------------------------------------------------------------------
product_line             : 49/50 =  98.0%
origin_port_code         : 49/50 =  98.0%
origin_port_name         : 48/50 =  96.0%
destination_port_code    : 47/50 =  94.0%
destination_port_name    : 43/50 =  86.0%
incoterm                 : 47/50 =  94.0%
cargo_weight_kg          : 43/50 =  86.0%
cargo_cbm                : 47/50 =  94.0%
is_dangerous             : 50/50 = 100.0%
--------------------------------------------------------------------------------

**Final Result:** **94.00% overall accuracy** (423/450 fields correct) 

## Solution Overview

- LLM-powered structured extraction using Groq `llama-3.3-70b-versatile`
- 7 iterations of prompt engineering → final V7 achieved **94.00%** accuracy
- Full injection of `port_codes_reference.json` for precise port matching
- Strict null policy + context-aware RT (Revenue Ton) handling
- Negation-aware dangerous goods detection
- First-shipment-only extraction with body precedence

**Model choice justification:**  
The 70B model was necessary for reliable handling of ambiguous RT cases, complex port names, and India import/export logic. Smaller models consistently fell below 85%.

---

## Setup Instructions

```bash
# Install dependencies
pip install -r requirements.txt

# Set up API key
cp .env.example .env
# Add your GROQ_API_KEY to .env

# Run extraction
python extract.py

# Evaluate results
python evaluate.py

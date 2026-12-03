
import os
import json
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.date_analyzer import analyze_agreement_dates


# Load environment variables
load_dotenv()

# Read API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")

# Initialize Gemini client
client = genai.Client(api_key=api_key)


# Define the required output structure
METADATA_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "Agreement Value": {
            "type": "STRING",
            "nullable": True
        },
        "Agreement Start Date": {
            "type": "STRING",
            "nullable": True
        },
        "Agreement End Date": {
            "type": "STRING",
            "nullable": True
        },
        "Renewal Notice (Days)": {
            "type": "INTEGER",
            "nullable": True
        },
        "Party One": {
            "type": "STRING",
            "nullable": True
        },
        "Party Two": {
            "type": "STRING",
            "nullable": True
        }
    },
    "required": [
        "Agreement Value",
        "Agreement Start Date",
        "Agreement End Date",
        "Renewal Notice (Days)",
        "Party One",
        "Party Two"
    ],
    "propertyOrdering": [
        "Agreement Value",
        "Agreement Start Date",
        "Agreement End Date",
        "Renewal Notice (Days)",
        "Party One",
        "Party Two"
    ]
}


def normalize_party_name(name):
    """
    Remove honorifics at the beginning of each person's name.
    Preserve actual names, initials, punctuation and separators.
    """

    if not isinstance(name, str) or not name.strip():
        return None

    honorific_pattern = (
        r'(?i)(^|&|\band/or\b|\band\b)\s*'
        r'(?:Mrs|Miss|Mr|Ms|Sri|Shri|Smt|Prof|Dr)\.?\s*'
    )

    # Remove titles at the beginning of each person's name.
    name = re.sub(
        honorific_pattern,
        lambda match: match.group(1) + ' ',
        name
    )

    # Normalize spacing without changing spelling.
    name = re.sub(r'\s*&\s*', ' & ', name)
    name = re.sub(r'\s+', ' ', name)

    return name.strip() or None


def extract_metadata(document_text: str) -> dict:
    """
    Extract six metadata fields from rental agreements.

    Uses a separate Gemini date analysis stage for identifying
    agreement commencement and expiry dates.
    """

    if not document_text or not document_text.strip():
        raise ValueError("Document text is empty")

    # Stage 1: Analyze agreement dates separately
    date_analysis = analyze_agreement_dates(document_text)

    # Stage 2: Extract the remaining metadata fields
    prompt = f"""
    You are a document metadata extraction system specialized
    in rental agreements.

    Extract the following six fields from the supplied rental agreement:

    1. Agreement Value
    2. Agreement Start Date
    3. Agreement End Date
    4. Renewal Notice (Days)
    5. Party One
    6. Party Two

    DATE ANALYSIS PROVIDED:
    The following date analysis was performed separately.
    Use it as the authoritative source for the agreement
    start date and agreement end date.

    {json.dumps(date_analysis, ensure_ascii=False, indent=2)}

    Do not independently select different start or end dates.
    The final date values will be taken from the date analysis.

    GENERAL RULES:
    - Extract only information supported by the document.
    - Do not guess, invent, or use information from outside the document.
    - If a field is absent or cannot be determined reliably, return null.
    - Use the context and meaning of the agreement.
    - Do not confuse rent, security deposit, advance, maintenance charges,
      electricity charges, or other payments.

    AGREEMENT VALUE:
    - Extract the recurring monthly rental amount payable by the tenant.
    - Look for phrases such as monthly rent, rent per month,
      monthly rental, or Rs. ... p.m.
    - Carefully distinguish monthly rent from security deposits,
      advance payments, maintenance charges, and other payments.
    - Identify the amount explicitly associated with monthly rent.
    - If both numeric and written amounts are present, examine both.
    - If the numeric amount and written amount conflict, prefer
      the numeric amount explicitly stated in the monthly rent clause,
      provided that the digits are clearly readable.
    - Do not return null solely because the written amount differs
      from a clearly readable numeric rental amount.
    - If the numeric amount is unavailable or unreadable, use
      the written amount only when its meaning is unambiguous.
    - Do not use the security deposit or advance amount as rent.
    - Return only the numeric amount as a string.
    - Remove currency symbols, commas, and unnecessary decimal zeros.
    - Do not insert, remove, or rearrange digits to create a
      plausible amount.
    - If neither the numeric nor written rental amount can be
      determined reliably, return null.

    AGREEMENT START DATE:
    - Refer to the supplied date analysis.
    - Do not independently select another date.
    - Return the analyzed agreement start date.

    AGREEMENT END DATE:
    - Refer to the supplied date analysis.
    - Do not independently select another date.
    - Return the analyzed agreement end date.

    RENEWAL NOTICE (DAYS):
    - Examine the entire rental agreement, including its beginning,
      middle, and ending sections.
    - Pay particular attention to sections titled TERMINATION,
      RENEWAL, RENEWAL TERM, NOTICE, or similar headings.
    - Extract an explicitly stated notice period required for
      termination, vacating, or non-renewal of the tenancy.
    - Recognize equivalent wording, including:
      "either party giving written notice",
      "notice prior to the end of any monthly period",
      "notice before expiry of the agreement",
      "notice of non-renewal",
      and "one month's notice to vacate".
    - Prefer a general notice period applicable to either party
      for terminating the tenancy or preventing renewal.
    - If no general notice period exists, extract an explicitly
      stated conditional termination notice period.
    - Do not confuse notice periods with agreement duration,
      rent payment deadlines, or other time periods.
    - Convert months into days using 30 days per month.
    - Convert years into days using 365 days per year.
    - Return an integer representing the number of days.
    - If no applicable notice period is explicitly stated,
      return null.

    PARTY ONE:
    - Extract the landlord, lessor, or owner name.
    - Identify the person using the party role and surrounding context.
    - Prefer the name appearing in the signed signature section
      when it clearly identifies the landlord, lessor, or owner.
    - Cross-check the signature name against the party name
      identified in the agreement body.
    - If the signature section contains multiple owners, preserve
      all relevant owner names.
    - If the signature name conflicts with the agreement body,
      do not automatically assume either version is correct.
      Use the version best supported by the document context.
    - If the discrepancy cannot be resolved reliably, return null.
    - Do not include age, father's or husband's name, residential
      address, or other identifying details.
    - Remove honorifics and titles such as Mr., Mrs., Ms., Sri.,
      Shri, Dr., and Prof. from the beginning of the name.
    - Preserve the actual name, initials, internal punctuation,
      and spelling as written.
    - If multiple owners are listed, preserve all their names
      and their relationship wording, such as "and" or "and/or".
    - Do not substitute another person's name.
    - Do not invent missing letters or reconstruct severely
      corrupted names using assumptions.
    - If the name cannot be identified reliably, return null.

    PARTY TWO:
    - Extract the tenant, lessee, or resident name.
    - Identify the person using the party role and surrounding context.
    - Prefer the name appearing in the signed signature section
      when it clearly identifies the tenant, lessee, or resident.
    - Cross-check the signature name against the party name
      identified in the agreement body.
    - If the signature section contains multiple tenants, preserve
      all relevant tenant names.
    - If the signature name conflicts with the agreement body,
      do not automatically assume either version is correct.
      Use the version best supported by the document context.
    - If the discrepancy cannot be resolved reliably, return null.
    - Do not include age, father's or husband's name, residential
      address, or other identifying details.
    - Remove honorifics and titles such as Mr., Mrs., Ms., Sri.,
      Shri, Dr., and Prof. from the beginning of the name.
    - Preserve the actual name, initials, internal punctuation,
      and spelling as written.
    - If multiple tenants are listed, preserve all their names
      and their relationship wording, such as "and" or "and/or".
    - Do not substitute another person's name.
    - Do not invent missing letters or reconstruct severely
      corrupted names using assumptions.
    - If the name cannot be identified reliably, return null.

    OUTPUT RULES:
    - Return exactly the six fields specified in the JSON schema.
    - Use null for missing or unreliable information.
    - Do not include explanations or additional fields.

    RENTAL AGREEMENT:

    {document_text}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=METADATA_SCHEMA,
            temperature=0
        )
    )

    metadata = json.loads(response.text)

    # Stage 3: Use the date analyzer's selected dates
    metadata["Agreement Start Date"] = (
        date_analysis.get("agreement_start_date")
    )

    metadata["Agreement End Date"] = (
        date_analysis.get("agreement_end_date")
    )

    # Stage 4: Normalize extracted party names
    metadata["Party One"] = normalize_party_name(
        metadata.get("Party One")
    )

    metadata["Party Two"] = normalize_party_name(
        metadata.get("Party Two")
    )

    return metadata

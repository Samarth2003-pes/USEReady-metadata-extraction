
import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load environment variables before reading the API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found. Load your .env file first.")

client = genai.Client(api_key=api_key)


DATE_ANALYSIS_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "identified_dates": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "date_as_written": {"type": "STRING"},
                    "date_normalized": {
                        "type": "STRING",
                        "nullable": True
                    },
                    "context": {"type": "STRING"},
                    "date_role": {"type": "STRING"}
                },
                "required": [
                    "date_as_written",
                    "date_normalized",
                    "context",
                    "date_role"
                ]
            }
        },
        "agreement_start_date": {
            "type": "STRING",
            "nullable": True
        },
        "agreement_end_date": {
            "type": "STRING",
            "nullable": True
        },
        "start_date_evidence": {
            "type": "STRING"
        },
        "end_date_evidence": {
            "type": "STRING"
        },
        "reasoning": {
            "type": "STRING"
        }
    },
    "required": [
        "identified_dates",
        "agreement_start_date",
        "agreement_end_date",
        "start_date_evidence",
        "end_date_evidence",
        "reasoning"
    ]
}


def analyze_agreement_dates(document_text: str) -> dict:
    """
    Identify agreement dates and determine commencement
    and expiry dates using Gemini.

    Returns selected dates along with supporting evidence.
    """

    if not document_text or not document_text.strip():
        raise ValueError("Document text is empty")

    prompt = f"""
    You are an expert rental agreement date extraction system.

    Analyze the complete rental agreement carefully.

    Identify all dates relevant to the agreement.

    For every identified date, provide:
    1. The date exactly as written.
    2. Its normalized form in DD.MM.YYYY format.
    3. The surrounding context or sentence.
    4. Its role or purpose in the document.

    Possible date roles include:
    - Agreement execution date
    - Tenancy commencement date
    - Tenancy expiry date
    - Payment deadline
    - Security deposit date
    - Conditional vacation date
    - Notice-related date
    - Renewal date
    - Other date

    IMPORTANT DATE EXTRACTION RULES:

    1. AGREEMENT START DATE

    First identify the date on which the agreement was executed
    and determine whether the document separately states a
    tenancy commencement date.

    Apply these rules:

    A. Explicit commencement date:
    - Prefer a date stated with phrases such as:
      "commencing from", "with effect from", "starting from",
      "effective from", or "from the date of tenancy".

    B. Execution date as commencement date:
    - When a new rental agreement states that the tenancy or
      rental period is for a specified duration "from the date
      of Tenancy", and the document contains one identifiable
      agreement execution date but no separate commencement
      date, interpret the execution date as the commencement date.

    - This interpretation is supported when the agreement
      context connects the stated tenancy duration to the
      execution of the agreement.

    - Do not apply this interpretation to renewal or extension
      agreements unless the renewed commencement date is clearly
      established.

    - If multiple possible execution dates or commencement dates
      create genuine ambiguity, return null.

    - Explain this inference in start_date_evidence. Do not
      describe an inferred date as an explicitly written
      commencement date.

    C. Renewal agreements:
    - Identify whether the document is a renewal or extension
      of an existing tenancy.
    - Do not automatically use the renewal execution date as
      the renewed commencement date.
    - If the renewed commencement date is not stated or clearly
      established, return null.
    - Do not assume that the old agreement's dates apply to
      the renewed agreement.

    D. Ambiguity:
    - If multiple possible commencement dates exist and the
      correct one cannot be established, return null.
    - Never invent a commencement date.

    2. AGREEMENT END DATE

    - Prefer an explicitly stated agreement expiry date.
    - Do not confuse payment deadlines, notice dates, or
      conditional vacation dates with the agreement expiry date.
    - If there is no explicit expiry date, calculate it only
      when both commencement date and agreement duration
      are clearly established.

    DURATION CALCULATION:

    - Treat the commencement date as the first included day.
    - Calculate the expiry date as the day immediately before
      the corresponding calendar date after the stated duration.
    - For example:
      Start: 01.04.2010
      Duration: 11 months
      Expiry: 28.02.2011

    - Handle shorter months and leap years correctly.
    - Do not generate impossible calendar dates.
    - If the duration or commencement date is ambiguous,
      return null.

    3. DOCUMENT QUALITY

    - Do not guess dates from corrupted or unreadable OCR text.
    - Do not silently correct dates that appear malformed.
    - If a date is unreadable, explain the problem in the evidence.
    - Distinguish execution dates from commencement dates.

    4. EVIDENCE REQUIREMENTS

    For start_date_evidence:
    - Quote or closely reproduce the exact wording supporting
      the selected start date.
    - If using the execution date as the commencement date,
      explain why the agreement wording supports this.
    - If null, explain why the date cannot be established.

    For end_date_evidence:
    - Quote or reproduce the explicit expiry wording, or
      explain the calculation using the commencement date
      and duration.
    - If null, explain why the expiry cannot be established.

    5. REASONING

    Briefly explain:
    - Which dates were identified.
    - Which date was selected as commencement.
    - Whether expiry was explicit or calculated.
    - Any ambiguity or OCR issue affecting the result.

    Do not use the expected training labels.
    Base your answer only on the document text.

    Return the complete analysis in the required JSON structure.

    RENTAL AGREEMENT:

    {document_text}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=DATE_ANALYSIS_SCHEMA,
            temperature=0
        )
    )

    return json.loads(response.text)

import json
from openai import OpenAI
from app.config import get_settings
from app.models import PrintSpecs

settings = get_settings()

EXTRACTION_PROMPT = """Extract print job specifications from the following order request.
Return a JSON object with these fields (use null for missing info):
- quantity: integer number of copies
- size: paper size (e.g., "A4", "Letter", "A3", "4x6", "8.5x11")
- paper_type: type of paper (e.g., "glossy", "matte", "cardstock", "bond")
- print_type: "digital" or "offset" if specified, otherwise null
- color: "full_color" or "black_white"
- finishing: array of finishing options (e.g., ["lamination", "folding", "binding", "cutting"])
- turnaround_days: integer days for delivery

Order request:
{order_text}

Respond ONLY with valid JSON, no explanation."""


def extract_specs(order_text: str) -> PrintSpecs:
    """Extract print specifications from unstructured order text using GPT-4."""

    if settings.mock_mode or not settings.openai_api_key:
        # Use mock extraction for testing without API calls
        return _mock_extraction(order_text)

    client = OpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url
    )

    response = client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": "You are a print order specification extractor. Extract details accurately."},
            {"role": "user", "content": EXTRACTION_PROMPT.format(order_text=order_text)}
        ],
        temperature=0.1,
        max_tokens=500
    )

    result = response.choices[0].message.content

    try:
        specs_dict = json.loads(result)
        return PrintSpecs(**specs_dict)
    except (json.JSONDecodeError, ValueError):
        return PrintSpecs()


def _mock_extraction(order_text: str) -> PrintSpecs:
    """Simple keyword-based extraction for demo without OpenAI key."""
    text = order_text.lower()

    specs = PrintSpecs()

    # Extract quantity
    import re
    qty_match = re.search(r'(\d+)\s*(copies|pcs|pieces|units|qty)', text)
    if qty_match:
        specs.quantity = int(qty_match.group(1))

    # Extract size
    sizes = ["a4", "a3", "a5", "letter", "legal", "4x6", "5x7", "8.5x11"]
    for size in sizes:
        if size in text:
            specs.size = size.upper()
            break

    # Extract paper type
    papers = ["glossy", "matte", "cardstock", "bond", "recycled"]
    for paper in papers:
        if paper in text:
            specs.paper_type = paper
            break

    # Extract color
    if "black" in text and "white" in text or "b&w" in text or "b/w" in text:
        specs.color = "black_white"
    elif "color" in text or "colour" in text or "full color" in text:
        specs.color = "full_color"

    # Extract finishing
    finishing_options = ["lamination", "folding", "binding", "cutting", "stapling", "perforation"]
    found_finishing = [f for f in finishing_options if f in text]
    if found_finishing:
        specs.finishing = found_finishing

    # Extract turnaround
    rush_match = re.search(r'(\d+)\s*(day|days)', text)
    if rush_match:
        specs.turnaround_days = int(rush_match.group(1))
    elif "rush" in text or "urgent" in text:
        specs.turnaround_days = 1

    return specs

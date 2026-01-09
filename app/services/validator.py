from app.models import PrintSpecs

VALID_SIZES = ["A5", "A4", "A3", "LETTER", "LEGAL", "4X6", "5X7", "8.5X11"]
VALID_PAPER_TYPES = ["bond", "glossy", "matte", "cardstock", "recycled"]
MIN_QUANTITY = 1
MAX_QUANTITY = 100000
MIN_TURNAROUND = 1


def validate_specs(specs: PrintSpecs) -> tuple[bool, list[str]]:
    """Validate extracted specs and return issues."""

    issues = []

    # Required field: quantity
    if specs.quantity is None:
        issues.append("Missing required field: quantity")
    elif specs.quantity < MIN_QUANTITY:
        issues.append(f"Quantity must be at least {MIN_QUANTITY}")
    elif specs.quantity > MAX_QUANTITY:
        issues.append(f"Quantity exceeds maximum of {MAX_QUANTITY}")

    # Size validation
    if specs.size is None:
        issues.append("Missing required field: size")
    elif specs.size.upper() not in VALID_SIZES:
        issues.append(f"Invalid size '{specs.size}'. Valid sizes: {', '.join(VALID_SIZES)}")

    # Paper type validation
    if specs.paper_type and specs.paper_type.lower() not in VALID_PAPER_TYPES:
        issues.append(f"Unknown paper type '{specs.paper_type}'. Supported: {', '.join(VALID_PAPER_TYPES)}")

    # Turnaround validation
    if specs.turnaround_days is not None and specs.turnaround_days < MIN_TURNAROUND:
        issues.append(f"Turnaround must be at least {MIN_TURNAROUND} day")

    # Color validation
    if specs.color and specs.color not in ["full_color", "black_white"]:
        issues.append("Color must be 'full_color' or 'black_white'")

    is_valid = len(issues) == 0
    return is_valid, issues

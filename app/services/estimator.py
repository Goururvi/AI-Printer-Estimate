from app.models import PrintSpecs, PriceBreakdown
from app.config import get_settings

settings = get_settings()

PAPER_COSTS = {
    "bond": 0.02,
    "glossy": 0.05,
    "matte": 0.04,
    "cardstock": 0.08,
    "recycled": 0.03,
    "default": 0.03
}

SIZE_MULTIPLIERS = {
    "A5": 0.5,
    "A4": 1.0,
    "LETTER": 1.0,
    "A3": 2.0,
    "LEGAL": 1.2,
    "4X6": 0.4,
    "5X7": 0.6,
    "8.5X11": 1.0,
    "default": 1.0
}

FINISHING_COSTS = {
    "lamination": 0.10,
    "folding": 0.02,
    "binding": 0.50,
    "cutting": 0.01,
    "stapling": 0.01,
    "perforation": 0.03
}

SETUP_COSTS = {
    "digital": 25.0,
    "offset": 150.0
}

PRINT_COST_PER_UNIT = {
    "digital": {"full_color": 0.15, "black_white": 0.03},
    "offset": {"full_color": 0.08, "black_white": 0.02}
}


def calculate_estimate(specs: PrintSpecs) -> PriceBreakdown:
    """Calculate price estimate based on extracted specs."""

    quantity = specs.quantity or 100
    turnaround = specs.turnaround_days or 7

    # Determine print method
    if specs.print_type:
        print_method = specs.print_type
    else:
        print_method = "digital" if quantity < settings.digital_threshold else "offset"

    # Material cost
    paper_cost = PAPER_COSTS.get(specs.paper_type or "default", PAPER_COSTS["default"])
    size_key = specs.size.upper() if specs.size else "default"
    size_mult = SIZE_MULTIPLIERS.get(size_key, SIZE_MULTIPLIERS["default"])
    material_cost = quantity * paper_cost * size_mult

    # Print cost
    color = specs.color or "full_color"
    print_cost_per = PRINT_COST_PER_UNIT[print_method][color]
    print_cost = quantity * print_cost_per * size_mult

    # Setup cost
    setup_cost = SETUP_COSTS[print_method]

    # Finishing cost
    finishing_cost = 0.0
    if specs.finishing:
        for finish in specs.finishing:
            finishing_cost += quantity * FINISHING_COSTS.get(finish, 0)

    # Subtotal
    subtotal = material_cost + print_cost + setup_cost + finishing_cost

    # Margin
    margin = subtotal * settings.margin_percent

    # Rush fee
    rush_fee = 0.0
    if turnaround <= settings.rush_days_threshold:
        rush_fee = (subtotal + margin) * (settings.rush_multiplier - 1)

    # Total
    total = subtotal + margin + rush_fee

    return PriceBreakdown(
        material_cost=round(material_cost, 2),
        print_method=print_method,
        print_cost=round(print_cost, 2),
        setup_cost=round(setup_cost, 2),
        finishing_cost=round(finishing_cost, 2),
        subtotal=round(subtotal, 2),
        margin=round(margin, 2),
        rush_fee=round(rush_fee, 2),
        total=round(total, 2)
    )

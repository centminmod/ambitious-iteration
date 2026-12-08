def with_tax(cents, rate_bp):
    """Add tax given in basis points, rounding half a cent up."""
    return (cents * (10000 + rate_bp) + 5000) // 10000


def bulk_discount(cents, qty):
    """5% off from 10 units, 10% off from 100 units."""
    if qty >= 100:
        return cents * 90 // 100
    if qty >= 10:
        return cents * 95 // 100
    return cents

def clamp_score(value, low=0, high=100):
    """Clamp helper with CrossHair contracts.

    pre: low <= high
    post: low <= __return__ <= high
    """
    if value < low:
        return low
    if value > high:
        return high
    return value

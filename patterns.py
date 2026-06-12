# ==================================================
# INSIDE BAR
# ==================================================

def is_inside_bar(c1, c2, max_percent=100):

    high1 = c1["high"]
    low1 = c1["low"]

    high2 = c2["high"]
    low2 = c2["low"]

    mother_range = high1 - low1

    if mother_range <= 0:
        return False

    inside_range = high2 - low2

    inside_percent = (
        inside_range / mother_range
    ) * 100

    inside_condition = (
        high2 <= high1
        and low2 >= low1
    )

    size_condition = (
        inside_percent <= max_percent
    )

    return (
        inside_condition
        and size_condition
    )


# ==================================================
# INSIDE BAR BREAKOUT
# ==================================================

def is_inside_bar_breakout(
    c1,
    c2,
    c3,
    max_percent=100
):

    inside_valid = is_inside_bar(
        c1,
        c2,
        max_percent
    )

    if not inside_valid:
        return None

    if c3["close"] > c1["high"]:
        return "Bullish"

    if c3["close"] < c1["low"]:
        return "Bearish"

    return None


# ==================================================
# BULLISH ENGULFING
# ==================================================

def is_bullish_engulfing(
    c1,
    c2,
    min_percent=0
):

    if c1["close"] >= c1["open"]:
        return False

    if c2["close"] <= c2["open"]:
        return False

    engulf_body = (
        c2["open"] <= c1["close"]
        and
        c2["close"] >= c1["open"]
    )

    body1 = abs(
        c1["close"] - c1["open"]
    )

    body2 = abs(
        c2["close"] - c2["open"]
    )

    if body1 <= 0:
        return False

    engulf_percent = (
        (body2 - body1)
        / body1
    ) * 100

    return (
        engulf_body
        and engulf_percent >= min_percent
    )


# ==================================================
# BEARISH ENGULFING
# ==================================================

def is_bearish_engulfing(
    c1,
    c2,
    min_percent=0
):

    if c1["close"] <= c1["open"]:
        return False

    if c2["close"] >= c2["open"]:
        return False

    engulf_body = (
        c2["open"] >= c1["close"]
        and
        c2["close"] <= c1["open"]
    )

    body1 = abs(
        c1["close"] - c1["open"]
    )

    body2 = abs(
        c2["close"] - c2["open"]
    )

    if body1 <= 0:
        return False

    engulf_percent = (
        (body2 - body1)
        / body1
    ) * 100

    return (
        engulf_body
        and engulf_percent >= min_percent
    )


# ==================================================
# ENGULFING BREAKOUT
# ==================================================

def is_engulfing_breakout(
    c1,
    c2,
    c3,
    min_percent=0
):

    bullish = is_bullish_engulfing(
        c1,
        c2,
        min_percent
    )

    bearish = is_bearish_engulfing(
        c1,
        c2,
        min_percent
    )

    if bullish:

        if c3["close"] > c2["high"]:
            return "Bullish"

    if bearish:

        if c3["close"] < c2["low"]:
            return "Bearish"

    return None
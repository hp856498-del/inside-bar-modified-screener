from datetime import datetime, timedelta
import pytz
import time

from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed
)

from binance_data import (
    get_klines,
    get_current_price
)

from patterns import (
    is_inside_bar,
    is_inside_bar_breakout,
    is_bullish_engulfing,
    is_bearish_engulfing,
    is_engulfing_breakout
)


# ==================================================
# Timeframe Minutes
# ==================================================

def get_timeframe_minutes(timeframe):

    mapping = {
        "5m": 5,
        "15m": 15,
        "30m": 30,
        "1h": 60,
        "2h": 120,
        "3h": 180,
        "4h": 240,
        "1d": 1440
    }

    return mapping.get(timeframe, 60)


# ==================================================
# Find Last COMPLETED Candle
# ==================================================

def get_target_index(
    df,
    selected_dt,
    timeframe
):

    ist = pytz.timezone("Asia/Kolkata")

    tf_minutes = get_timeframe_minutes(
        timeframe
    )

    for i in range(len(df) - 1, -1, -1):

        candle_open = datetime.fromtimestamp(
            df.iloc[i]["time"] / 1000,
            tz=ist
        )

        candle_close = candle_open + timedelta(
            minutes=tf_minutes
        )

        # Only fully closed candles allowed
        if candle_close <= selected_dt:
            return i

    return None


# ==================================================
# Scan Single Symbol
# ==================================================

def scan_symbol(
    symbol,
    timeframe,
    pattern_type,
    inside_size,
    engulf_size,
    selected_dt
):

    try:

        df = get_klines(
            symbol,
            timeframe,
            limit=200
        )

        if df is None or len(df) < 3:
            return None

        idx = get_target_index(
            df,
            selected_dt,
            timeframe
        )

        if idx is None:
            return None

        result = None
        direction = ""

        # --------------------------------
        # Inside Bar
        # --------------------------------

        if pattern_type == "Inside Bar":

            if idx < 1:
                return None

            c1 = df.iloc[idx - 1]
            c2 = df.iloc[idx]

            if is_inside_bar(
                c1,
                c2,
                inside_size
            ):
                direction = "Neutral"
                result = True

        # --------------------------------
        # Inside Bar Breakout
        # --------------------------------

        elif pattern_type == "Inside Bar Breakout":

            if idx < 2:
                return None

            c1 = df.iloc[idx - 2]
            c2 = df.iloc[idx - 1]
            c3 = df.iloc[idx]

            direction = is_inside_bar_breakout(
                c1,
                c2,
                c3,
                inside_size
            )

            result = direction is not None

        # --------------------------------
        # Bullish Engulfing
        # --------------------------------

        elif pattern_type == "Bullish Engulfing":

            if idx < 1:
                return None

            c1 = df.iloc[idx - 1]
            c2 = df.iloc[idx]

            result = is_bullish_engulfing(
                c1,
                c2,
                engulf_size
            )

            if result:
                direction = "Bullish"

        # --------------------------------
        # Bearish Engulfing
        # --------------------------------

        elif pattern_type == "Bearish Engulfing":

            if idx < 1:
                return None

            c1 = df.iloc[idx - 1]
            c2 = df.iloc[idx]

            result = is_bearish_engulfing(
                c1,
                c2,
                engulf_size
            )

            if result:
                direction = "Bearish"

        # --------------------------------
        # Engulfing Breakout
        # --------------------------------

        elif pattern_type == "Engulfing Breakout":

            if idx < 2:
                return None

            c1 = df.iloc[idx - 2]
            c2 = df.iloc[idx - 1]
            c3 = df.iloc[idx]

            direction = is_engulfing_breakout(
                c1,
                c2,
                c3,
                engulf_size
            )

            result = direction is not None

        # --------------------------------

        if not result:
            return None

        candle_time = datetime.fromtimestamp(
            df.iloc[idx]["time"] / 1000,
            tz=pytz.timezone("Asia/Kolkata")
        )

        return {
            "Coin": symbol,
            "Pattern": pattern_type,
            "Direction": direction,
            "Timeframe": timeframe,
            "Date": candle_time.strftime("%d-%m-%Y"),
            "Time (IST)": candle_time.strftime("%H:%M"),
            "Current Price": get_current_price(symbol)
        }

    except Exception as e:

        print(f"ERROR {symbol}: {e}")

        return None


# ==================================================
# Scan All Symbols
# ==================================================

def scan_all_symbols(
    symbols,
    timeframe,
    pattern_type,
    inside_size,
    engulf_size,
    selected_dt,
    max_workers=20
):

    start_time = time.time()

    results = []

    with ThreadPoolExecutor(
        max_workers=max_workers
    ) as executor:

        futures = [
            executor.submit(
                scan_symbol,
                symbol,
                timeframe,
                pattern_type,
                inside_size,
                engulf_size,
                selected_dt
            )
            for symbol in symbols
        ]

        for future in as_completed(futures):

            try:

                result = future.result()

                if result is not None:
                    results.append(result)

            except Exception as e:

                print("SCAN ERROR:", e)

    duration = round(
        time.time() - start_time,
        2
    )

    return results, duration
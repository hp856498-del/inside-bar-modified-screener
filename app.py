import streamlit as st
import pandas as pd
import pytz
from datetime import datetime, date, time

from binance_data import get_symbols
from scanner import scan_all_symbols

# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="Crypto Pattern Screener",
    layout="wide"
)

st.title("🚀 Crypto Pattern Screener")

# ==================================================
# SYMBOLS
# ==================================================

@st.cache_data(ttl=300)
def load_symbols():
    return get_symbols()

# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.header("Scanner Settings")

pattern_type = st.sidebar.selectbox(
    "Pattern Type",
    [
        "Inside Bar",
        "Inside Bar Breakout",
        "Bullish Engulfing",
        "Bearish Engulfing",
        "Engulfing Breakout"
    ]
)

timeframe = st.sidebar.selectbox(
    "Timeframe",
    [
        "5m",
        "15m",
        "30m",
        "1h",
        "2h",
        "3h",
        "4h",
        "1d"
    ]
)

coin_count = st.sidebar.selectbox(
    "Coins To Scan",
    [
        50,
        100,
        200,
        300,
        400,
        500,
        600,
        700,
        800
    ]
)

inside_size = st.sidebar.selectbox(
    "Inside Bar Size %",
    [
        10,
        20,
        30,
        40,
        50,
        60,
        70,
        80,
        90,
        100
    ]
)

engulf_size = st.sidebar.selectbox(
    "Engulfing Size %",
    [
        10,
        20,
        30,
        40,
        50,
        60,
        70,
        80,
        90,
        100
    ]
)

scan_date = st.sidebar.date_input(
    "Date",
    value=date.today()
)

scan_time = st.sidebar.time_input(
    "Time",
    value=time(12, 0)
)

scan_button = st.sidebar.button(
    "🔍 Scan"
)

# ==================================================
# IST TIME
# ==================================================

ist = pytz.timezone("Asia/Kolkata")

selected_dt = ist.localize(
    datetime.combine(
        scan_date,
        scan_time
    )
)

# ==================================================
# LOAD SYMBOLS
# ==================================================

all_symbols = load_symbols()

symbols = all_symbols[:coin_count]

# ==================================================
# TOP METRICS
# ==================================================

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Coins Selected",
        len(symbols)
    )

with col2:
    st.metric(
        "Pattern",
        pattern_type
    )

with col3:
    st.metric(
        "Timeframe",
        timeframe
    )

st.info(
    f"Selected IST Time: "
    f"{selected_dt.strftime('%d-%m-%Y %H:%M')}"
)

# ==================================================
# SCAN
# ==================================================

if scan_button:

    with st.spinner(
        f"Scanning {len(symbols)} coins..."
    ):

        results, duration = scan_all_symbols(
            symbols=symbols,
            timeframe=timeframe,
            pattern_type=pattern_type,
            inside_size=inside_size,
            engulf_size=engulf_size,
            selected_dt=selected_dt
        )

    df = pd.DataFrame(results)

    st.success(
        f"Scan Completed in {duration} sec"
    )

    # ---------------------------------
    # Stats
    # ---------------------------------

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Coins Scanned",
            len(symbols)
        )

    with c2:
        st.metric(
            "Matches Found",
            len(df)
        )

    with c3:
        st.metric(
            "Duration (sec)",
            duration
        )

    # ---------------------------------
    # Results
    # ---------------------------------

    st.subheader("Results")

    if len(df) > 0:

        st.dataframe(
            df,
            use_container_width=True
        )

        csv = df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="⬇ Download CSV",
            data=csv,
            file_name="scan_results.csv",
            mime="text/csv"
        )

    else:

        st.warning(
            "No matching patterns found."
        )
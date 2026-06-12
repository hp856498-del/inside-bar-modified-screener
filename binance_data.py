import requests
import pandas as pd


BASE_URL = "https://fapi.binance.com"


# --------------------------------------------------
# Get Active Binance Futures USDT Symbols
# --------------------------------------------------
def get_symbols():

    try:

        url = f"{BASE_URL}/fapi/v1/exchangeInfo"

        data = requests.get(
            url,
            timeout=20
        ).json()

        symbols = []

        for s in data["symbols"]:

            if (
                s["quoteAsset"] == "USDT"
                and s["status"] == "TRADING"
            ):
                symbols.append(s["symbol"])

        return sorted(symbols)

    except Exception as e:

        print("Symbol Error:", e)

        return []


# --------------------------------------------------
# Get Klines
# --------------------------------------------------
def get_klines(
    symbol,
    interval,
    limit=100
):

    try:

        url = f"{BASE_URL}/fapi/v1/klines"

        params = {
            "symbol": symbol,
            "interval": interval,
            "limit": limit
        }

        data = requests.get(
            url,
            params=params,
            timeout=20
        ).json()

        df = pd.DataFrame(data)

        if len(df) == 0:
            return None

        df = df.iloc[:, :6]

        df.columns = [
            "time",
            "open",
            "high",
            "low",
            "close",
            "volume"
        ]

        numeric_cols = [
            "open",
            "high",
            "low",
            "close",
            "volume"
        ]

        for col in numeric_cols:
            df[col] = df[col].astype(float)

        return df

    except Exception as e:

        print(symbol, e)

        return None


# --------------------------------------------------
# Get Current Price
# --------------------------------------------------
def get_current_price(symbol):

    try:

        url = f"{BASE_URL}/fapi/v1/ticker/price"

        params = {
            "symbol": symbol
        }

        data = requests.get(
            url,
            params=params,
            timeout=20
        ).json()

        return float(data["price"])

    except:

        return None
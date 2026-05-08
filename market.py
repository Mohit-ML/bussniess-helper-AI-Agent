import yfinance as yf
from services.indicators import moving_average, rsi, macd

class MarketAgent:

    def analyze(self, symbol):
        data = yf.download(symbol, period="3mo")

        data["MA"] = moving_average(data)
        data["RSI"] = rsi(data)
        data["MACD"], data["SIGNAL"] = macd(data)

        latest = data.iloc[-1]

        if latest["RSI"] < 30:
            signal = "BUY"
        elif latest["RSI"] > 70:
            signal = "SELL"
        else:
            signal = "HOLD"

        return {
            "price": float(latest["Close"]),
            "rsi": float(latest["RSI"]),
            "signal": signal
        }
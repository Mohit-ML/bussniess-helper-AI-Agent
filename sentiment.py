import ast
import operator
from typing import Any

import requests
import yfinance as yf
from bs4 import BeautifulSoup


class BusinessTools:
    def __init__(self, stock_period: str = "1mo", stock_interval: str = "1d") -> None:
        self.stock_period = stock_period
        self.stock_interval = stock_interval

    def web_search(self, query: str, max_results: int = 5) -> list[dict[str, str]]:
        # Avoid native dependencies (e.g., blocked DLLs). This uses DuckDuckGo's HTML endpoint.
        # If DDG changes HTML markup, this may need a small parsing tweak.
        url = "https://duckduckgo.com/html/"
        resp = requests.get(
            url,
            params={"q": query},
            timeout=15,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36"
            },
        )
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        results: list[dict[str, str]] = []

        for item in soup.select("div.results > div.result"):
            a = item.select_one("a.result__a")
            if not a:
                continue
            title = a.get_text(strip=True)
            href = a.get("href") or ""
            snippet_el = item.select_one(".result__snippet")
            snippet = snippet_el.get_text(" ", strip=True) if snippet_el else ""
            results.append({"title": title, "url": href, "snippet": snippet})
            if len(results) >= max_results:
                break

        return results

    def stock_data(self, ticker: str) -> dict[str, Any]:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=self.stock_period, interval=self.stock_interval)
        if hist.empty:
            return {"ticker": ticker, "error": "No historical data found."}

        close_prices = hist["Close"].dropna()
        latest_price = float(close_prices.iloc[-1])
        first_price = float(close_prices.iloc[0])
        pct_change = ((latest_price - first_price) / first_price) * 100 if first_price else 0.0

        return {
            "ticker": ticker.upper(),
            "latest_price": round(latest_price, 2),
            "period_change_percent": round(pct_change, 2),
            "period": self.stock_period,
            "interval": self.stock_interval,
        }

    def calculator(self, expression: str) -> float:
        allowed_ops = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
            ast.USub: operator.neg,
        }

        def eval_node(node: ast.AST) -> float:
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return float(node.value)
            if isinstance(node, ast.BinOp):
                op_type = type(node.op)
                if op_type not in allowed_ops:
                    raise ValueError("Operation not allowed.")
                return allowed_ops[op_type](eval_node(node.left), eval_node(node.right))
            if isinstance(node, ast.UnaryOp):
                op_type = type(node.op)
                if op_type not in allowed_ops:
                    raise ValueError("Operation not allowed.")
                return allowed_ops[op_type](eval_node(node.operand))
            raise ValueError("Invalid expression.")

        tree = ast.parse(expression, mode="eval")
        return eval_node(tree.body)

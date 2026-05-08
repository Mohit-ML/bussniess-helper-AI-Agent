from fastapi import FastAPI
from agents.market import MarketAgent
from agents.decision import DecisionAgent
from db.memory import get_history

app = FastAPI()

market = MarketAgent()
decision = DecisionAgent()

@app.get("/")
def home():
    return {"msg": "AI Business Agent Running"}

@app.get("/analyze")
def analyze(symbol: str):
    market_data = market.analyze(symbol)
    decision_data = decision.make_decision(market_data, symbol)

    return {
        "market": market_data,
        "decision": decision_data
    }

@app.get("/history")
def history():
    return {"history": get_history()}
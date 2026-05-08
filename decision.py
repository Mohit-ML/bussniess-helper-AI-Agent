from db.memory import save_decision
from transformers import pipeline

# LOAD MODEL ONCE (IMPORTANT)
llm = pipeline("text2text-generation", model="google/flan-t5-small")

class DecisionAgent:

    def make_decision(self, market, symbol):

        action = market["signal"]

        # ================================
        # AI EXPLANATION
        # ================================
        prompt = f"""
        Market Data:
        Price: {market['price']}
        RSI: {market['rsi']}
        Signal: {market['signal']}

        Explain why this is a good trading decision.
        """

        explanation = llm(prompt, max_length=100)[0]["generated_text"]

        # ================================
        # SAVE MEMORY
        # ================================
        save_decision(symbol, action, market["price"])

        return {
            "action": action,
            "price": market["price"],
            "reason": explanation
        }
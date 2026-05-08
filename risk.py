class RiskAgent:

    def evaluate(self, decision):

        if decision["action"] == "BUY":
            risk = "MEDIUM"
        elif decision["action"] == "SELL":
            risk = "LOW"
        else:
            risk = "LOW"

        return {"risk": risk}
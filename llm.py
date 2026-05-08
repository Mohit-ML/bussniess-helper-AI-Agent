from transformers import pipeline

llm = pipeline("text-generation", model="google/flan-t5-small")

def explain(decision):
    prompt = f"Explain this trade decision: {decision}"
    return llm(prompt, max_length=100)[0]["generated_text"]
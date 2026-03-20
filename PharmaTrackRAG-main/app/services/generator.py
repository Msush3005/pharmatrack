from transformers import pipeline

_generator = None

def get_generator():
    global _generator
    if _generator is None:
        # Load a minimal model for fast inference (flan-t5-small is ~300MB)
        _generator = pipeline("text2text-generation", model="google/flan-t5-small", device="cpu")
    return _generator

def generate_answer(query: str, context: str) -> str:
    gen = get_generator()
    prompt = f"Answer the following question explicitly based on the provided context.\n\nContext: {context}\n\nQuestion: {query}\nAnswer:"
    result = gen(prompt, max_length=200)
    return result[0]['generated_text']

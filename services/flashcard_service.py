from transformers import pipeline

generator = pipeline(
    "text2text-generation",
    model="google/flan-t5-small"
)

def generate_flashcards(text: str):

    prompt = f"""
    Create flashcards from the following text.

    Text:
    {text}

    Format:

    Q:
    A:
    """

    result = generator(
        prompt,
        max_length=150
    )

    return result[0]["generated_text"]
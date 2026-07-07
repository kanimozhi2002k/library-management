from transformers import pipeline

generator = pipeline(
    "text2text-generation",
    model="google/flan-t5-small"
)

result = generator(
    """
    Generate flashcards from:

    DBMS is software used to manage databases.
    """,
    max_length=100
)

print(result)

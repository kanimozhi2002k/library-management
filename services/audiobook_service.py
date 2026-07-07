from PyPDF2 import PdfReader
from gtts import gTTS

def pdf_to_audio(pdf_path, output_path):

    reader = PdfReader(pdf_path)

    text = ""

    for page in reader.pages:
        text += page.extract_text()

    tts = gTTS(text=text, lang="en")

    tts.save(output_path)

    return output_path
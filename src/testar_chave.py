import os
from dotenv import load_dotenv
from google import genai
from google.genai import errors


load_dotenv()
chave = os.getenv("GEMINI_API_KEY")
modelo = os.getenv("GEMINI_MODEL")

if not chave or not modelo:
    raise SystemExit("Faltou GEMINI_API_KEY ou GEMINI_MODEL no arquivo .env")

cliente = genai.Client(api_key=chave)

try:
    resposta = cliente.models.generate_content(
        model=modelo,
        contents="Responda apenas: conexão ok",
    )
    print("Resposta:", resposta.text)
    print("Modelo usado:", resposta.model_version)
except errors.APIError as erro:
    print("Erro na API:", erro.code, erro.message)
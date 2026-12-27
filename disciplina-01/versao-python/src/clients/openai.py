from functools import lru_cache

from dotenv import load_dotenv
from openai import OpenAI

MODEL = "gpt-4o-mini"
"""
Autor: Carlos Adriano
Data: 27/12/2026
Descrição: Modelo da OpenAI usado em todas as chamadas do projeto.
"""


@lru_cache
def get_openai() -> OpenAI:
    """
    Autor: Carlos Adriano
    Data: 27/12/2026
    Descrição: Carrega o .env e cria o cliente da OpenAI só no primeiro uso, para que o
    --help e os testes não exijam chave.
    """
    load_dotenv()
    # O SDK já repete chamadas por conta própria. Fica desligado aqui para não
    # multiplicar com as tentativas do with_retry.
    return OpenAI(max_retries=0)

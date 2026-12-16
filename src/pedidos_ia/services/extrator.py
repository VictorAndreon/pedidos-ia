from functools import lru_cache

from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import ValidationError

from pedidos_ia.core.config import get_settings
from pedidos_ia.core.erros import ErroLLM
from pedidos_ia.models.pedido import Pedido

INSTRUCOES = """Você extrai itens de pedidos de compra escritos em português.
Quando um prompt vier sem informações de um pedido ou produtos retorne itens vazio.
A unidade padrão é un. Quantidade por extenso vira número.
"""


class ExtratorDePedido:
    def __init__(self, client: genai.Client, model: str):
        self.client = client
        self.model = model

    async def extrair(self, texto: str) -> Pedido:
        try:
            resposta = await self.client.aio.models.generate_content(
                model=self.model,
                contents=texto,
                config=types.GenerateContentConfig(
                    system_instruction=INSTRUCOES,
                    response_mime_type="application/json",
                    response_json_schema=Pedido.model_json_schema(),
                    temperature=0,
                ),
            )
            print(resposta.usage_metadata)
            return Pedido.model_validate_json(resposta.text)
        except (APIError, ValidationError) as e:
            raise ErroLLM(
                "Ocorreu um erro ao executar essa tarefa, tente novamente em instantes."
            ) from e


@lru_cache
def get_extrator() -> ExtratorDePedido:
    settings = get_settings()
    client = genai.Client(
        api_key=settings.gemini_api_key.get_secret_value(),
        http_options=types.HttpOptions(timeout=settings.timeout),
    )
    return ExtratorDePedido(client, settings.gemini_model)

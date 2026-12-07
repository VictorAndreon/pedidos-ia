import re
import unicodedata
from typing import Literal

Unidade = Literal["g", "kg", "ml", "l", "un"]

# unidade -> fator pra chegar na unidade base (g, ml ou un)
FATORES: dict[Unidade, float] = {
    "g": 1,
    "kg": 1000,
    "ml": 1,
    "l": 1000,
    "un": 1,
}

# número (com vírgula ou ponto decimal), espaço opcional, unidade opcional
PADRAO_QUANTIDADE = re.compile(r"(\d+(?:[.,]\d+)?)\s*([a-z]*)")


def normalizar(texto: str) -> str:
    normalizado = unicodedata.normalize("NFKD", texto)
    normalizado = "".join(c for c in normalizado if not unicodedata.combining(c))
    normalizado = normalizado.lower()
    normalizado = re.sub(r"[^a-z0-9,./\s]", "", normalizado)
    return re.sub(r"\s+", " ", normalizado).strip()


def extrair_quantidade(texto: str) -> tuple[float, Unidade] | None:
    encontrado = PADRAO_QUANTIDADE.fullmatch(normalizar(texto))
    if encontrado is None:
        return None

    numero, unidade = encontrado.groups()
    unidade = unidade or "un"
    if unidade not in FATORES:
        return None

    return float(numero.replace(",", ".")), unidade


def para_base(valor: float, unidade: Unidade) -> float:
    return float(valor * FATORES[unidade])


def agrupar(itens: list[tuple[str, float]]) -> dict[str, float]:
    resultado: dict[str, float] = {}
    for nome, quantidade in itens:
        resultado[nome] = resultado.get(nome, 0) + quantidade
    return resultado


def buscar_preco(catalogo: dict[str, float], nome: str) -> float | None:
    alvo = normalizar(nome)
    for nome_catalogo, preco in catalogo.items():
        if normalizar(nome_catalogo) == alvo:
            return preco
    return None


if __name__ == "__main__":
    assert normalizar("  Açúcar Refinado ") == "acucar refinado"
    assert normalizar("leite    integral") == "leite integral"
    assert normalizar("2,5kg") == "2,5kg"

    # recebe UM trecho, não o pedido inteiro
    assert extrair_quantidade("2kg") == (2.0, "kg")
    assert extrair_quantidade("500 g") == (500.0, "g")
    assert extrair_quantidade("2,5kg") == (2.5, "kg")
    assert extrair_quantidade("3") == (3.0, "un")
    assert extrair_quantidade("abc") is None

    assert para_base(2, "kg") == 2000.0
    assert para_base(1.5, "l") == 1500.0
    assert para_base(3, "un") == 3.0

    itens = [("arroz", 1), ("feijão", 2), ("arroz", 3)]
    assert agrupar(itens) == {"arroz": 4, "feijão": 2}
    assert agrupar([]) == {}

    catalogo = {"Açúcar Refinado": 15.90, "Leite Integral": 6.99}
    assert buscar_preco(catalogo, "acucar refinado") == 15.90
    assert buscar_preco(catalogo, "  LEITE integral ") == 6.99
    assert buscar_preco(catalogo, "café") is None
    print("tudo certo")
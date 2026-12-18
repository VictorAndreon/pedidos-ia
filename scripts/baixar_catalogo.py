import json
import time
from pathlib import Path

import httpx

URL = "https://world.openfoodfacts.org/api/v2/search"
CAMPOS = "code, product_name_pt, product_name, brands, categories_tags"
POR_PAGINA = 100
PAGINAS = 50
PAUSA_S = 7
TENTATIVAS = 5
ESPERA_ERRO_S = 30
DESTINO = Path("data/catalogo_brasil.jsonl")
PARCIAL = DESTINO.with_suffix(".parcial")
USER_AGENT = "pedidos-ia/0.1 (https://github.com/VictorAndreon/pedidos-ia)"

def baixar_pagina(client: httpx.Client, pagina: int) -> list[dict]:
    for _ in range(TENTATIVAS):
        resposta = client.get(
            URL,
            params={
                "countries_tags_en": "brazil",
                "fields": CAMPOS,
                "page_size": POR_PAGINA,
                "page": PAGINAS
            },
        )
        if resposta.status_code in (429, 503):
            print(f"API ocupada ({resposta.status_code}), esperando {ESPERA_ERRO_S}s")
            time.sleep(ESPERA_ERRO_S)
            continue
        resposta.raise_for_status()
        return resposta.json()["products"]
    raise RuntimeError(
        f"A página {pagina} falhou {TENTATIVAS} vezes. Tente mais tarde."
    )
    
def main () -> None:
    if DESTINO.exists():
        print(f"{DESTINO} já existe. Apague o arquivo se quiser baixar de novo.")
        return
    
    DESTINO.parent.mkdir(exist_ok=True)
    total = 0
    with (
        httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=60) as client,
        PARCIAL.open("w", encoding="utf-8") as arquivo,
    ):
        for pagina in range (1, PAGINAS + 1):
            produtos = baixar_pagina(client, pagina)
            for produto in produtos:
                arquivo.write(json.dumps(produto, ensure_ascii=False) + "\n")
            total += len(produtos)
            print(f"Página {pagina}/{PAGINAS}: {total} produtos")
            if pagina < PAGINAS:
                time.sleep(PAUSA_S)
                
if __name__ == "__main__":
    main()
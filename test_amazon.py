"""Prueba: ¿deja Amazon.es entrar a GitHub Actions? No publica nada ni usa tokens."""
import re
import random
import sys
import time

import requests

BUSQUEDAS = ["zapatillas nike blancas", "perfume hombre", "auriculares bluetooth"]
CABECERAS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "es-ES,es;q=0.9",
    "Accept": "text/html,application/xhtml+xml",
}


def probar(palabra):
    url = "https://www.amazon.es/s"
    try:
        r = requests.get(url, params={"k": palabra}, headers=CABECERAS, timeout=30)
    except requests.RequestException as e:
        return "ERROR", f"{type(e).__name__}"
    texto = r.text.lower()
    captcha = "captcha" in texto or "robot check" in texto or "api-services-support" in texto
    productos = texto.count("data-asin=")
    if r.status_code == 200 and not captcha and productos > 5:
        return "OK", f"HTTP 200, ~{productos} productos"
        titulo = re.search(r"<title[^>]*>(.*?)</title>", r.text, re.S | re.I)
    titulo = titulo.group(1).strip()[:80] if titulo else "sin titulo"
    return "BLOQUEADO", f"HTTP {r.status_code}, captcha={captcha}, productos={productos}, largo={len(r.text)}, titulo='{titulo}'"


def main():
    resultados = []
    for palabra in BUSQUEDAS:
        estado, detalle = probar(palabra)
        print(f"[{estado}] '{palabra}': {detalle}")
        resultados.append(estado)
        time.sleep(random.uniform(25, 40))
    ok = resultados.count("OK")
    print(f"\nRESUMEN: {ok} de {len(BUSQUEDAS)} busquedas correctas")
    sys.exit(0 if ok == len(BUSQUEDAS) else 1)


if __name__ == "__main__":
    main()

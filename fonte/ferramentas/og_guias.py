"""Gera a imagem de compartilhamento (1200x630) de cada guia. Uso: PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 fonte/ferramentas/og_guias.py"""
import base64
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[2]
font = base64.b64encode((RAIZ / "docs/assets/fonts/inter-var-latin.woff2").read_bytes()).decode()
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    for g in json.loads((RAIZ / "fonte/guias.json").read_text(encoding="utf-8")):
        pg.set_content(f"""<style>@font-face{{font-family:Inter;src:url(data:font/woff2;base64,{font}) format("woff2");font-weight:100 900}}
body{{margin:0;font-family:Inter;color:#111;background:#fff}}.c{{box-sizing:border-box;width:1200px;height:630px;padding:64px 72px;display:flex;flex-direction:column;justify-content:space-between}}
.m,.f{{display:flex;justify-content:space-between;font-weight:600;font-size:20px;color:#5c5c5c}}.m{{border-bottom:1px solid #ddd;padding-bottom:20px;align-items:baseline}}.m b{{font-size:32px;font-weight:800;color:#111}}
.f{{border-top:1px solid #ddd;padding-top:20px}}h1{{font-weight:800;font-size:74px;line-height:1.04;letter-spacing:-2.6px;margin:0;text-wrap:balance}}</style>
<div class="c"><div class="m"><b>VMO</b><span>Guia · {g['tema']}</span></div><h1>{g['titulo']}</h1><div class="f"><span>voliveiradv.com.br</span><span>Vinicius de Oliveira · OAB/MG 219.408</span></div></div>""")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(200)
        pg.screenshot(path=str(RAIZ / f"docs/assets/img/guia-{g['slug']}.jpg"), type="jpeg", quality=88)
    b.close()

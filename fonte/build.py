"""Gera o site voliveiradv.com.br (VMO — The Business Letter) em docs/.

Uso, a partir da raiz do repositório:
  python3 fonte/build.py                  # gera docs/ (o que o GitHub Pages publica)
  python3 fonte/build.py --previa SAIDA   # prévia: links terminam em index.html, sem PDF

Conteúdo:
  fonte/edicoes.json         lista das edições (metadados de SEO e capa)
  fonte/edicoes/<slug>.html  corpo de cada edição (do <figure> ao aviso final)
Imagens, fontes e PDFs ficam direto em docs/assets e docs/business-letter/pdf.
"""
import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "fonte"
PREVIA = "--previa" in sys.argv
OUT = Path(sys.argv[sys.argv.index("--previa") + 1]) if PREVIA else RAIZ / "docs"

BASE = "https://voliveiradv.com.br"
DOMINIO = "voliveiradv.com.br"
INSTAGRAM = "https://www.instagram.com/vinicius.deoliver/"
MARCA = "VMO Advocacia"
# WHATSAPP: só dígitos, com DDI e DDD. Vazio = some o contato por WhatsApp e a triagem.
WHATSAPP = "5531992029293"
WHATSAPP_EXIBIDO = "(31) 99202-9293"

# Chaves de ativação. Vazio = o recurso não aparece no site.
# LINKEDIN: URL do perfil pessoal (entra no rodapé e no JSON-LD da pessoa).
LINKEDIN = ""
# INSCRICAO: URLs dos formulários do Brevo (o "action" do código de incorporação, …sibforms.com/serve/…).
#   "acao" = lista em português; "acao_en" = lista em inglês (contatos estrangeiros separados).
#   Com "acao" preenchida, aparecem o bloco de inscrição e o aviso de privacidade.
INSCRICAO = {"acao": "", "acao_en": "", "provedor": "Brevo"}
PRIVACIDADE_DATA = ("2026-12-18", "18 de dezembro de 2026", "December 18, 2026")

# Prévia com tudo ligado, para conferir o visual: --previa SAIDA --tudo (nunca vale para docs/)
TUDO = PREVIA and "--tudo" in sys.argv
if TUDO:
    INSCRICAO = {**INSCRICAO, "acao": "https://exemplo.invalid/serve/pt", "acao_en": "https://exemplo.invalid/serve/en"}
    LINKEDIN = LINKEDIN or "https://www.linkedin.com/in/exemplo/"

EDICOES = sorted(json.loads((FONTE / "edicoes.json").read_text(encoding="utf-8")),
                 key=lambda e: (e["data"], e["numero"]), reverse=True)
ULTIMA = EDICOES[0]

# Edições em inglês: fonte/edicoes_en.json + fonte/edicoes/en/<slug>.html.
# Só vão ao ar as que tiverem "publicar": true (depois da revisão do inglês).
_EN_JSON = FONTE / "edicoes_en.json"
EN_TODAS = json.loads(_EN_JSON.read_text(encoding="utf-8")) if _EN_JSON.exists() else []
EN = sorted([e for e in EN_TODAS if e.get("publicar") or TUDO], key=lambda e: (e["data"], e["numero"]), reverse=True)
EN_POR_SLUG = {e["slug"]: e for e in EN}

# Guias: fonte/guias.json + fonte/guias/<slug>.html ({G} no corpo = pasta dos guias)
GUIAS = json.loads((FONTE / "guias.json").read_text(encoding="utf-8"))


def link(path: str) -> str:
    """Link relativo para diretório; na prévia aponta para o index.html."""
    if not PREVIA:
        return path or "./"
    if path in ("", "./"):
        return "index.html"
    return path + "index.html" if path.endswith("/") else path


def url_edicao(e):
    return f"{BASE}/business-letter/{e['slug']}/"


def url_edicao_en(e):
    return f"{BASE}/en/business-letter/{e['slug']}/"


def inscricao_ativa(lang="pt"):
    return bool(INSCRICAO["acao_en"] if lang == "en" else INSCRICAO["acao"])


def iso(e):
    return f"{e['data']}T09:00:00-03:00"


CSS = """
/* VOICE: editorial sóbrio de banca empresarial, sem adjetivo
   IDEA: a própria newsletter impressa, agora legível na web
   PICTURE: a foto da edição, em P&B, ocupando a largura da coluna
   COLOUR and TYPE: branco e preto, cinzas de apoio; Inter variável
   LAYOUT: coluna de leitura de 720px, faixas de número com fio fino */
@font-face{font-family:"Inter";src:url("{F}/assets/fonts/inter-var-latin.woff2") format("woff2");font-weight:100 900;font-display:swap}
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0e0e0e);--ink:light-dark(#111111,#f1f1f1);--azul:light-dark(#071426,#f1f1f1);--lar:#e65a1e;--larx:light-dark(#c94717,#ff8a55);--mut:light-dark(#5c5c5c,#a6a6a6);--rule:light-dark(#dcdcdc,#2c2c2c);--inv:light-dark(#111111,#f1f1f1);--invink:light-dark(#ffffff,#111111)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 "Inter",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;font-feature-settings:"cv11","ss01";overflow-x:clip}
a{color:inherit;text-underline-offset:3px;text-decoration-thickness:1px}
a:focus-visible,summary:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
img{display:block;max-width:100%;height:auto}
.wrap{max-width:1080px;margin:0 auto;padding:0 max(5vw,18px)}
.col{max-width:720px;margin:0 auto}
.top{border-bottom:1px solid var(--rule)}
.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:64px;flex-wrap:wrap}
.brand{display:flex;align-items:baseline;gap:12px;text-decoration:none}
.brand b{font-size:24px;font-weight:800;letter-spacing:-.02em}
.brand span{font-size:15px;font-weight:600;color:var(--mut)}
.nav a{font-size:14px;font-weight:600;text-decoration:none;padding:12px 0;display:inline-block}
.nav a[aria-current]{text-decoration:underline}
.crumbs{font-size:13px;color:var(--mut);margin:22px 0 0}
.crumbs a{color:var(--mut)}
.kick{font-size:15px;font-weight:700;margin:0 0 14px}
h1,h2{text-wrap:balance;letter-spacing:-.025em;margin:0}
h1{font-size:clamp(38px,6.2vw,62px);line-height:1.03;font-weight:800}
h1.g{font-size:clamp(34px,5.4vw,52px);line-height:1.06}
h2{font-size:clamp(26px,3.6vw,34px);line-height:1.12;font-weight:750}
.dek{font-size:clamp(18px,2.2vw,21px);line-height:1.45;color:var(--mut);margin:18px 0 0}
.by{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px;color:var(--mut);margin:22px 0 0;padding:14px 0 0;border-top:1px solid var(--rule)}
.by strong{color:var(--ink);font-weight:600}
.mast{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:15px;font-weight:700;color:var(--mut);margin:34px 0 26px;padding-bottom:12px;border-bottom:1px solid var(--rule)}
figure{margin:36px 0 0}
figcaption{font-size:12px;font-weight:600;color:var(--mut);margin-top:10px}
.stat{display:grid;grid-template-columns:auto minmax(0,1fr);gap:8px 36px;align-items:center;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);padding:24px 0;margin:36px 0 0}
.stat .n{font-size:clamp(40px,6vw,58px);font-weight:800;letter-spacing:-.03em;line-height:1;white-space:nowrap}
.stat p{margin:0;font-size:13px;line-height:1.5;color:var(--mut)}
.stat p b{display:block;color:var(--ink);font-size:15px;margin-bottom:2px}
.norma{font-size:14px;line-height:1.55;color:var(--mut);margin:14px 0 0}
section{margin:44px 0 0}
section p{margin:14px 0 0}
section ul,section ol{margin:16px 0 0;padding-left:1.25em}
section li{margin:10px 0 0;padding-left:.2em}
.duo{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;align-items:start}
.duo figcaption{grid-column:1/-1;margin-top:0}
.pull{font-size:clamp(20px,2.6vw,24px);line-height:1.35;font-weight:650;letter-spacing:-.01em;margin:28px 0 0;padding-left:18px;border-left:3px solid var(--ink)}
.cen{border-top:1px solid var(--rule);padding:22px 0;display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:6px 32px;align-items:start}
.cen:last-of-type{border-bottom:1px solid var(--rule)}
.cen .l{font-size:15px;font-weight:700;color:var(--mut);margin:0 0 6px}
.cen .v{font-size:clamp(34px,5vw,46px);font-weight:800;letter-spacing:-.03em;line-height:1.05;white-space:nowrap;margin:0}
.cen p{margin:0;font-size:16px}
.box{background:var(--inv);color:var(--invink);padding:22px 24px;margin:28px 0 0}
.box strong{display:block;font-size:19px;font-weight:700;letter-spacing:-.01em}
.box span{display:block;font-size:15px;margin-top:4px;opacity:.85}
.notes{font-size:13px;line-height:1.55;color:var(--mut);margin:14px 0 0}
details{margin:22px 0 0;border:1px solid var(--rule)}
summary{cursor:pointer;font-size:15px;font-weight:650;padding:14px 18px;min-height:44px}
details .in{padding:0 18px 18px}
.scroll{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}
th,td{padding:9px 8px;border-bottom:1px solid var(--rule);text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left;white-space:normal}
thead th{font-size:12px;color:var(--mut);font-weight:700}
tr.t td{font-weight:750;border-bottom:0}
.diag{border-top:2px solid var(--ink);margin:30px 0 0;padding-top:16px}
.diag b{display:block;font-size:15px}
.diag span{display:block;font-size:15px;margin-top:4px}
.disc{font-size:13px;color:var(--mut);margin:18px 0 0}
.acts{display:flex;flex-wrap:wrap;gap:12px;margin:34px 0 0}
.btn{display:inline-flex;align-items:center;min-height:46px;padding:0 20px;font-size:15px;font-weight:650;text-decoration:none;border:1.5px solid var(--ink)}
.btn.p{background:var(--ink);color:var(--bg)}
.card{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:22px 32px;align-items:center;text-decoration:none;border-top:1px solid var(--rule);padding:26px 0}
.card:last-child{border-bottom:1px solid var(--rule)}
.card h3{font-size:clamp(24px,3.2vw,30px);line-height:1.12;letter-spacing:-.02em;margin:6px 0 0;text-wrap:balance}
.card p{margin:10px 0 0;color:var(--mut);font-size:16px}
.card .meta{display:block;line-height:1.5;font-size:15px;font-weight:700;color:var(--mut)}
.card .go{display:inline-block;margin-top:14px;font-size:15px;font-weight:650;text-decoration:underline}
.lead{font-size:clamp(19px,2.3vw,22px);line-height:1.5;margin:18px 0 0}
.who{font-size:15px;color:var(--mut);margin:16px 0 0}
.foot{border-top:1px solid var(--rule);margin-top:72px}
.foot .wrap{display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px 24px;padding-top:22px;padding-bottom:34px;font-size:13px;color:var(--mut)}
.foot a{color:var(--mut)}
.nav{display:flex;gap:22px;flex-wrap:wrap}
.sub{border:1px solid var(--rule);padding:26px 24px 24px;margin:56px 0 0}
.sub h2{font-size:clamp(24px,3vw,28px)}
.sub .dek{font-size:16px;margin:8px 0 0}
.subf{display:grid;gap:16px;margin:20px 0 0}
.subf .lb{display:block;font-size:13px;font-weight:650;margin:0 0 6px}
.subf input[type=email],.subf .tx{display:block;width:100%;min-height:48px;padding:0 14px;font:inherit;font-size:16px;color:var(--ink);background:var(--bg);border:1.5px solid var(--ink);border-radius:0}
.ck{display:flex;gap:10px;align-items:flex-start;font-size:13px;line-height:1.5;color:var(--mut);cursor:pointer}
.ck input{width:20px;height:20px;margin:1px 0 0;flex:none;accent-color:var(--ink)}
.subf .btn{justify-self:start;cursor:pointer;font:inherit;font-size:16px;font-weight:650;border-radius:6px}
.subf .btn[disabled]{opacity:.6;cursor:wait}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.msg{margin:0;font-size:14px;font-weight:600}
.msg:empty{display:none}
.lst{list-style:none;padding:0;margin:0}
.lst li{margin:0;padding:0;border-top:1px solid var(--rule)}
.lst li:last-child{border-bottom:1px solid var(--rule)}
.lst a,.lst div{display:block;padding:20px 0;text-decoration:none}
.lst b{display:block;font-size:19px;line-height:1.3;letter-spacing:-.01em}
.lst a b{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:4px}
.lst span{display:block;font-size:15.5px;line-height:1.5;color:var(--mut);margin-top:5px}
.subf select{display:block;width:100%;min-height:48px;padding:0 12px;font:inherit;font-size:16px;color:var(--ink);background:var(--bg);border:1.5px solid var(--ink);border-radius:0}
.legal section h2{font-size:clamp(21px,2.6vw,24px)}
.legal section p,.legal section li{font-size:16px}
@media(max-width:600px){.nav{gap:16px}.nav a{font-size:13.5px}body{font-size:16.5px}.stat,.cen,.card{grid-template-columns:minmax(0,1fr)}.brand span{display:none}th,td{padding:8px 5px;font-size:13px}}
@media print{.top,.foot,.acts,.crumbs{display:none}details{border:0}details>*{display:block}}
/* Marca: azul nos títulos, laranja nos detalhes */
h1,h2,h3,.lst b,.brand{color:var(--azul)}
.wrap{max-width:1240px}
.brand{gap:8px}.brand i{display:inline-block;width:.27em;height:.27em;background:var(--lar);margin-left:.1em}.brand b{letter-spacing:-.02em}.brand span{display:inline;font-size:24px;font-weight:500;color:var(--azul);letter-spacing:-.02em}
.top .wrap{min-height:76px}
.nav{align-items:center;gap:30px}.nav a{font-size:16px;font-weight:600}
.nav a:hover,.foot a:hover{color:var(--larx)}.nav a[aria-current]{text-decoration-color:var(--lar);text-decoration-thickness:2px;text-underline-offset:7px}
.nav a.ct{background:#c94717;color:#fff;padding:11px 20px;border-radius:6px}.nav a.ct:hover{background:#a93a10;color:#fff}
.btn,.sub,.subf select,.subf input[type=email],.subf .tx{border-radius:6px}
.btn{min-height:50px;padding:0 24px;font-size:16px}.btn:hover{border-color:var(--larx);color:var(--larx)}
.btn.p{background:#c94717;border-color:#c94717;color:#fff}.btn.p:hover{background:#a93a10;border-color:#a93a10;color:#fff}
article ol>li::marker,article ul>li::marker{color:var(--larx);font-weight:700}
.pull{border-left-color:var(--lar)}
.foot{border:0;background:#071426}.foot .wrap{padding-top:34px;padding-bottom:38px;font-size:15px;color:#c9d1dc}.foot a{color:#fff}.foot a:hover{color:#ff8a55}
.hero{display:flex;align-items:center;min-height:min(78vh,760px);padding:clamp(56px,8vw,120px) 0}
.hero h1{font-size:clamp(40px,5.6vw,80px);line-height:1.02;max-width:10.5em}
.hero .lead{max-width:27em;color:var(--mut)}
.hero .who{margin-top:26px}
.hero{position:relative}
.hero>*{position:relative}
.ceu{position:absolute!important;inset:0 auto 0 50%;width:100vw;transform:translateX(-50%);overflow:hidden}
.ceu::after{content:"";position:absolute;inset:0;background:url("{F}/assets/img/galeria.webp") 100% 62%/cover no-repeat;-webkit-mask-image:linear-gradient(97deg,transparent 40%,rgb(0 0 0/.55) 58%,#000 74%);mask-image:linear-gradient(97deg,transparent 40%,rgb(0 0 0/.55) 58%,#000 74%)}
:root[data-theme=dark] .ceu::after{filter:brightness(.42)}@media(prefers-color-scheme:dark){:root:not([data-theme=light]) .ceu::after{filter:brightness(.42)}}
.hero+.faixa{border-top:0}
.esc{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:28px clamp(32px,6vw,92px);align-items:center}.esc>*{margin:0}.esc h2{margin-bottom:22px}.esc .lead{margin:0;color:var(--azul);font-size:clamp(19px,1.9vw,24px);line-height:1.5}.esc img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:6px}
.faixa{border-top:1px solid var(--rule);padding:clamp(40px,5.5vw,76px) 0;margin:0}
.faixa>h2{margin-bottom:32px}
.g3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 44px}
.g3 a{display:flex;flex-direction:column;text-decoration:none;border-top:3px solid var(--azul);padding:22px 0 8px}
.g3 a:hover{border-top-color:var(--lar)}
.g3 b{font-size:23px;line-height:1.22;letter-spacing:-.02em;color:var(--azul)}
.g3 span{color:var(--mut);font-size:16.5px;margin:12px 0 18px}
.g3 i{font-style:normal;font-weight:650;color:var(--larx);margin-top:auto}
.lado{display:grid;grid-template-columns:minmax(0,.7fr) minmax(0,1.3fr);gap:28px clamp(32px,6vw,92px);align-items:start}
.lado>*{margin:0}
.at{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:34px 44px;list-style:none;padding:0;margin:0}
.at li{margin:0;padding:0}.at b{display:block;font-size:20px;line-height:1.3;letter-spacing:-.01em;color:var(--azul)}
.at span{display:block;color:var(--mut);font-size:16.5px;margin-top:6px}
.sobre p{margin:0 0 16px}.sobre .lead{color:var(--azul);font-weight:600;letter-spacing:-.01em;margin-bottom:22px}
.eu{display:grid;grid-template-columns:minmax(0,.62fr) minmax(0,1.38fr);gap:28px clamp(32px,6vw,92px);align-items:center}.eu figure{margin:0}.eu img{width:100%;max-width:400px;aspect-ratio:4/5;object-fit:cover;border-radius:6px}.eu h2{margin:0 0 22px}
.intro{display:grid;grid-template-columns:minmax(0,.62fr) minmax(0,1.38fr);gap:20px clamp(32px,6vw,92px)}.intro>*{margin:0}.intro .lead{color:var(--azul);font-size:clamp(20px,2.1vw,27px);line-height:1.45}
.a3 b::before{content:"";display:inline-block;width:9px;height:9px;background:var(--lar);margin-right:11px;vertical-align:.08em}
.a3{grid-template-columns:repeat(3,minmax(0,1fr))}
.equipe{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:10px 44px;border-top:3px solid var(--lar);margin-top:52px;padding-top:24px}.equipe h3{font-size:23px;margin:0;letter-spacing:-.02em}.equipe p{margin:0;font-size:18px;max-width:40em}
.met{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:36px;counter-reset:m}
.met li{counter-increment:m;margin:0;padding:22px 0 0;border-top:3px solid var(--azul)}.met li::before{content:counter(m);display:block;font-size:44px;font-weight:800;line-height:1;color:var(--lar);margin-bottom:16px}
.met b{display:block;font-size:21px;letter-spacing:-.01em;color:var(--azul)}.met span{display:block;color:var(--mut);font-size:16.5px;margin-top:8px}
.intro .dek{font-size:19px}
.pn{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(28px,4vw,60px);margin-top:36px;align-items:start}
.pn fieldset{border:0;margin:0;padding:0;display:grid;gap:10px}.pn legend{font-weight:700;color:var(--azul);font-size:18px;padding:0;margin-bottom:12px}
.pn label{display:flex;gap:13px;align-items:center;border:1.5px solid var(--rule);border-radius:6px;padding:12px 15px;font-size:16.5px;line-height:1.35;cursor:pointer}.pn label:hover{border-color:var(--lar)}
.pn label:has(input:checked){border-color:var(--lar);font-weight:600}.pn label:has(input:focus-visible){outline:2px solid var(--ink);outline-offset:2px}
.pn input{width:21px;height:21px;flex:none;margin:0;accent-color:#c94717}
.tela{border:1.5px solid var(--rule);border-radius:6px;padding:clamp(20px,2.6vw,34px)}
.tot{margin:0 0 20px!important;color:var(--mut)}.tot strong{font-size:52px;line-height:1;font-weight:800;color:var(--larx);letter-spacing:-.03em;margin-right:6px;font-variant-numeric:tabular-nums}
.br{display:grid;grid-template-columns:128px minmax(0,1fr) 18px;gap:12px;align-items:center;padding:7px 0;font-size:15.5px}.br i{display:block;height:12px;border-radius:6px;background:var(--rule);overflow:hidden}.br b{display:block;height:100%;width:0;background:var(--lar);border-radius:6px;transition:width .35s}.br em{font-style:normal;font-weight:700;text-align:right;font-variant-numeric:tabular-nums}
.tela h3{font-size:19px;margin:24px 0 0}.tela ol{margin:10px 0 0;font-size:16px}.tela ol li{margin-top:7px}.tela .btn{margin-top:22px}.btn[hidden]{display:none}
@media(prefers-reduced-motion:reduce){.br b{transition:none}}
#metodo{position:relative;border:0;color:#fff;margin:clamp(20px,3vw,40px) 0 0}
#metodo::before{content:"";position:absolute;inset:0 auto 0 50%;width:100vw;transform:translateX(-50%);background:light-dark(#071426,#0a1a30)}
#metodo>*{position:relative}#metodo h2,#metodo .met b{color:#fff}#metodo .met li{border-top-color:rgb(255 255 255/.28)}#metodo .met span{color:#c3cedb}#metodo+.faixa{border-top:0}
.sobre .cargo{font-size:20px;font-weight:650;color:var(--larx);margin:-8px 0 20px}
.g2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:44px}
.g2 .card{display:block;border:0;padding:0}.g2 .card img{border-radius:6px}.g2 .card>div{margin-top:18px}.card .go{color:var(--larx)}
.faixa .acts{margin-top:32px}
.duas .sub{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:28px clamp(32px,6vw,92px);align-items:start}
.duas .sub{border:0;padding:0;margin:0;scroll-margin-top:40px}
.duas .subf{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin:0}
.duas .subf .btn,.duas .subf .larga{grid-column:1/-1}
@media(min-width:1000px){.guia{display:grid;grid-template-columns:240px minmax(0,720px);gap:0 72px;justify-content:center;align-items:start}.guia .toc{position:sticky;top:28px;margin-top:64px}}
.toc p{font-weight:700;color:var(--azul);margin:0 0 10px}.toc a{display:block;font-size:15px;line-height:1.4;color:var(--mut);text-decoration:none;padding:7px 0 7px 14px;border-left:2px solid var(--rule)}.toc a:hover{color:var(--larx);border-left-color:var(--lar)}
@media(max-width:999px){.toc{display:none}}
@media(max-width:860px){.pn{grid-template-columns:minmax(0,1fr)}.intro,.equipe{grid-template-columns:minmax(0,1fr)}.a3,.met{grid-template-columns:repeat(2,minmax(0,1fr))}.hero,.lado,.duas .sub,.g2,.eu{grid-template-columns:minmax(0,1fr)}.g3{grid-template-columns:minmax(0,1fr);gap:26px}.esc{grid-template-columns:minmax(0,1fr)}.hero{align-items:flex-start;min-height:0;padding:44px 0 310px}.ceu::after{background-size:auto 48%;background-position:86% 100%;-webkit-mask-image:linear-gradient(to bottom,transparent 57%,#000 72%);mask-image:linear-gradient(to bottom,transparent 57%,#000 72%)}}
@media(max-width:600px){.top .wrap{padding-top:14px;padding-bottom:8px;gap:0 16px}.nav{width:100%;justify-content:space-between;gap:10px}.nav a{font-size:15px}.nav a.ct{background:none;color:var(--larx);padding:12px 0}.brand span{display:inline}.at,.duas .subf{grid-template-columns:minmax(0,1fr)}.a3,.met{grid-template-columns:minmax(0,1fr)}.at{gap:22px}.met{gap:26px}.eu img{max-width:300px}}
"""

ORG = {"@type": "Organization", "@id": f"{BASE}/#org", "name": MARCA, "url": f"{BASE}/",
       "logo": {"@type": "ImageObject", "url": f"{BASE}/assets/img/vmo-logo.png", "width": 512, "height": 512},
       "founder": {"@id": f"{BASE}/#vinicius"}}
PERSON = {"@type": "Person", "@id": f"{BASE}/#vinicius", "name": "Vinicius de Oliveira", "jobTitle": "Advogado",
          "description": "Advogado inscrito na OAB/MG sob o nº 219.408", "worksFor": {"@id": f"{BASE}/#org"},
          "address": {"@type": "PostalAddress", "addressLocality": "Belo Horizonte", "addressRegion": "MG", "addressCountry": "BR"},
          "sameAs": [INSTAGRAM] + ([LINKEDIN] if LINKEDIN else [])}


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def head(title, desc, canon, depth, og_img, og_alt, og_type="website", extra_meta="", jsonld=None,
         lang="pt", alternates=None):
    """alternates: lista de (hreflang, url) com as versões em outros idiomas, incluindo a própria página."""
    f = ("../" * depth).rstrip("/") or "."
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    html_lang, loc, loc_alt = ("en", "en_US", "pt_BR") if lang == "en" else ("pt-BR", "pt_BR", "en_US")
    alt = "".join(f'<link rel="alternate" hreflang="{h}" href="{u}">\n' for h, u in (alternates or []))
    if alternates:
        alt += f'<meta property="og:locale:alternate" content="{loc_alt}">\n'
    return f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
{alt}<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="Vinicius de Oliveira">
<meta property="og:locale" content="{loc}">
<meta property="og:site_name" content="{MARCA}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}/assets/img/{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(og_alt)}">
<meta name="twitter:card" content="summary_large_image">
{extra_meta}
<link rel="icon" href="{f}/assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{f}/assets/img/apple-touch-icon.png">
<link rel="preload" href="{f}/assets/fonts/inter-var-latin.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS.replace("{F}", f)}</style>
{ld}
</head>
<body>"""


def topbar(depth, current=None, lang="pt", outro=None):
    """outro: (rótulo, href, hreflang) da mesma página no outro idioma."""
    up = "../" * depth
    cur = ' aria-current="page"' if current == "bl" else ""
    bl = up + ("en/business-letter/" if lang == "en" else "business-letter/")
    troca = (f'<a href="{link(outro[1])}" hreflang="{outro[2]}" lang="{outro[2]}">{outro[0]}</a>' if outro else "")
    aria = "Main" if lang == "en" else "Principal"
    extra_a = extra_b = ""
    if lang == "pt":
        g = ' aria-current="page"' if current == "guias" else ""
        extra_a = f'<a href="{link(up or "./")}#escritorio">Escritório</a><a href="{link(up + "guias/")}"{g}>Guias</a>'
        extra_b = f'<a href="{link(up or "./")}#contato" class="ct">Contato</a>'
    return f"""<header class="top"><div class="wrap">
<a class="brand" href="{link(up or './')}"><b>VMO<i></i></b><span>Advocacia</span></a>
<nav class="nav" aria-label="{aria}">{extra_a}<a href="{link(bl)}"{cur}>Business Letter</a>{extra_b}{troca}</nav>
</div></header>"""


def foot(depth=0, lang="pt"):
    up = "../" * depth
    links = []
    if inscricao_ativa(lang):
        links.append(f'<a href="{link(up + "en/privacy/")}">Privacy</a>' if lang == "en"
                     else f'<a href="{link(up + "privacidade/")}">Privacidade</a>')
    if LINKEDIN:
        links.append(f'<a href="{LINKEDIN}" rel="me noopener">LinkedIn</a>')
    if WHATSAPP:
        links.append(f'<a href="https://wa.me/{WHATSAPP}" rel="noopener">WhatsApp {WHATSAPP_EXIBIDO}</a>')
    links.append(f'<a href="{INSTAGRAM}" rel="me noopener">Instagram</a>')
    return f"""<footer class="foot"><div class="wrap">
<span>{MARCA} · Vinicius de Oliveira · OAB/MG 219.408 · Belo Horizonte/MG</span>
<span>{" · ".join(links)}</span>
</div></footer>
</body>
</html>
"""


SUB_JS = """<script>
document.querySelectorAll('form[data-sub]').forEach(function(f){f.addEventListener('submit',function(ev){
ev.preventDefault();var m=f.querySelector('.msg'),b=f.querySelector('button');b.disabled=true;m.textContent=f.dataset.wait;
fetch(f.action+(f.action.indexOf('?')<0?'?':'&')+'isAjax=1',{method:'POST',body:new FormData(f),mode:'no-cors'})
.then(function(){f.reset();m.textContent=f.dataset.ok}).catch(function(){m.textContent=f.dataset.err})
.then(function(){b.disabled=false})})});
</script>"""


def inscricao(depth, lang="pt"):
    """Bloco de inscrição. Sem a URL do formulário configurada, não aparece."""
    if not inscricao_ativa(lang):
        return ""
    up = "../" * depth
    prov = INSCRICAO["provedor"]
    if lang == "en":
        t = dict(acao=INSCRICAO["acao_en"], kick="The Business Letter by email", h="Get the next edition.",
                 dek="Short editions on Brazilian business law for companies operating in Brazil.",
                 lb="Email", ck=(f"I want to receive The Business Letter by email and I authorize my email address to be "
                                 f"stored by {prov}, on servers in the European Union. I can unsubscribe at any time. "
                                 f'<a href="{link(up + "en/privacy/")}">Privacy notice</a>.'),
                 btn="Subscribe", loc="en", wait="Sending…",
                 ok="Almost there: confirm your subscription through the link sent to your email.",
                 err="It was not possible to send it now. Please try again in a moment.")
    else:
        t = dict(acao=INSCRICAO["acao"], kick="The Business Letter por e-mail", h="Receba a próxima edição.",
                 dek="Edições curtas sobre direito aplicado à gestão de empresas.",
                 lb="E-mail", ck=(f"Quero receber a The Business Letter por e-mail e autorizo que meu e-mail fique "
                                  f"armazenado na {prov}, em servidores na União Europeia. Posso cancelar quando quiser. "
                                  f'<a href="{link(up + "privacidade/")}">Aviso de privacidade</a>.'),
                 btn="Assinar", loc="pt", wait="Enviando…",
                 ok="Quase lá: confirme a inscrição pelo link que chegou no seu e-mail.",
                 err="Não foi possível enviar agora. Tente de novo em instantes.")
    return f"""<section class="sub" id="{'subscribe' if lang == 'en' else 'assinar'}" aria-labelledby="sub-t">
<p class="kick">{t['kick']}</p>
<h2 id="sub-t">{t['h']}</h2>
<p class="dek">{t['dek']}</p>
<form class="subf" method="POST" action="{t['acao']}" data-sub data-wait="{t['wait']}" data-ok="{t['ok']}" data-err="{t['err']}">
<div><label class="lb" for="sub-email">{t['lb']}</label><input id="sub-email" type="email" name="EMAIL" autocomplete="email" required></div>
<label class="ck"><input type="checkbox" name="OPT_IN" value="1" required><span>{t['ck']}</span></label>
<input class="hp" type="text" name="email_address_check" value="" tabindex="-1" autocomplete="off" aria-hidden="true">
<input type="hidden" name="locale" value="{t['loc']}">
<button class="btn p" type="submit">{t['btn']}</button>
<p class="msg" role="status" aria-live="polite"></p>
</form>
</section>
{SUB_JS}"""


FAIXAS = ["Até R$ 10 mil", "De R$ 10 mil a R$ 50 mil", "De R$ 50 mil a R$ 200 mil", "Acima de R$ 200 mil"]
TEMPO = ["Menos de 72 horas", "De 3 a 10 dias", "De 11 a 30 dias", "Mais de 30 dias"]
FATURA = ("Faturamento mensal da empresa", ["Até R$ 20 mil", "De R$ 20 mil a R$ 100 mil", "De R$ 100 mil a R$ 500 mil", "Acima de R$ 500 mil"])
TRIAGEM = {
    "saldo": ("Saldo bloqueado", [("Qual empresa reteve o valor?", None), ("Valor retido", FAIXAS), ("Há quanto tempo?", TEMPO),
              ("Informaram o motivo por escrito?", ["Sim", "Só mensagem genérica", "Não"]), FATURA]),
    "conta": ("Conta suspensa", [("Em qual plataforma?", None), ("Há quanto tempo?", TEMPO),
              ("Já houve recurso?", ["Ainda não", "Sim, sem resposta", "Sim, foi negado"]),
              ("Há dinheiro retido?", ["Não"] + FAIXAS), FATURA]),
    "reclamacao": ("Reclamações e reputação", [("Onde estão as reclamações?", None),
              ("Quantas nos últimos 6 meses?", ["Até 10", "De 11 a 50", "De 51 a 200", "Mais de 200"]),
              ("Alguma já virou processo?", ["Não", "Sim, uma", "Sim, mais de uma"]), FATURA]),
    "geral": ("Contato pelo site", [("Assunto", ["Saldo ou conta bloqueada", "Contratos e parcerias", "Sócios e estrutura societária",
              "Trabalhista", "Tributário", "Criminal", "Consumidor e reputação", "Acompanhamento jurídico mensal", "Outro"]),
              ("Em uma frase, o que está acontecendo?", None), FATURA]),
}

TRI_JS = """<script>
document.querySelectorAll('form[data-tri]').forEach(function(f){f.addEventListener('submit',function(ev){
ev.preventDefault();var t=['Olá, Vinicius. Vim pelo site da VMO.','Assunto: '+f.dataset.tri];
f.querySelectorAll('[data-q]').forEach(function(c){if(c.value.trim())t.push(c.dataset.q+' '+c.value.trim())});
location.href=f.action+'?text='+encodeURIComponent(t.join('\\n'))})});
</script>"""


def triagem(tipo):
    """Perguntas curtas que montam a mensagem do WhatsApp no próprio aparelho. Nada é enviado ao site."""
    if not WHATSAPP:
        return ""
    assunto, campos = TRIAGEM[tipo]
    out = []
    for i, (q, ops) in enumerate(campos, 1):
        chave = q if q.endswith("?") else q + ":"
        if ops:
            c = (f'<select id="t{i}" data-q="{esc(chave)}"><option value="">Selecione</option>'
                 + "".join(f"<option>{o}</option>" for o in ops) + "</select>")
        else:
            c = f'<input class="tx" id="t{i}" type="text" maxlength="160" data-q="{esc(chave)}" autocomplete="off" required>'
        out.append(f'<div><label class="lb" for="t{i}">{q}</label>{c}</div>')
    return f"""<section class="sub" id="contato" aria-labelledby="ct-t">
<div><h2 id="ct-t">Fale com o escritório.</h2>
<p class="dek">As respostas montam a mensagem no seu WhatsApp. Você revisa antes de enviar, e este site não guarda nada.</p>
<p class="notes">Não envie senhas nem documentos neste primeiro contato. WhatsApp: {WHATSAPP_EXIBIDO}.</p></div>
<form class="subf" method="GET" action="https://wa.me/{WHATSAPP}" data-tri="{assunto}">
{"".join(out)}
<button class="btn p" type="submit">Abrir no WhatsApp</button>
</form>
</section>
{TRI_JS}"""


def lista_guias(up=""):
    return '<ul class="lst">' + "".join(
        f'<li><a href="{link(up + "guias/" + g["slug"] + "/")}"><b>{g["titulo"]}</b><span>{g["resumo"]}</span></a></li>'
        for g in GUIAS) + "</ul>"


def guia(g):
    d, url = 2, f"{BASE}/guias/{g['slug']}/"
    corpo = (FONTE / "guias" / f"{g['slug']}.html").read_text(encoding="utf-8").strip()
    itens = []

    def ancora(m):
        k = f"p{len(itens) + 1}"
        itens.append((k, m.group(1)))
        return f'<h2 id="{k}">{m.group(1)}</h2>'
    corpo = re.sub(r"<h2>(.*?)</h2>", ancora, corpo)
    toc = "".join(f'<a href="#{k}">{t}</a>' for k, t in itens if t != "Base consultada")
    corpo = re.sub(r'href="\{G\}([^"]+)"', lambda m: f'href="{link("../" + m.group(1))}"', corpo)
    data = f"{g['data']}T09:00:00-03:00"
    og = f"guia-{g['slug']}.jpg"
    ld = {"@context": "https://schema.org", "@graph": [ORG, PERSON,
          {"@type": "Article", "@id": f"{url}#article", "headline": g["titulo"], "description": g["seo_descricao"],
           "image": [f"{BASE}/assets/img/{og}"], "datePublished": data, "dateModified": data,
           "author": {"@id": f"{BASE}/#vinicius"}, "publisher": {"@id": f"{BASE}/#org"}, "mainEntityOfPage": url,
           "url": url, "inLanguage": "pt-BR", "articleSection": g["tema"], "keywords": g["palavras_chave"]},
          {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{BASE}/"},
              {"@type": "ListItem", "position": 2, "name": "Guias", "item": f"{BASE}/guias/"},
              {"@type": "ListItem", "position": 3, "name": g["titulo"], "item": url}]}]}
    outros = "".join(f'<li><a href="{link("../" + o["slug"] + "/")}"><b>{o["titulo"]}</b><span>{o["resumo"]}</span></a></li>'
                     for o in GUIAS if o is not g)
    ir = '<div class="acts"><a class="btn" href="#contato">Falar sobre o seu caso</a></div>' if WHATSAPP else ""
    html = head(g["seo_titulo"], g["seo_descricao"], url, d, og, g["titulo"], "article",
                f'<meta property="article:published_time" content="{data}">', ld) + topbar(d, "guias") + f"""
<main class="wrap guia"><nav class="toc" aria-label="Neste guia"><p>Neste guia</p>{toc}</nav><article>
<p class="crumbs"><a href="{link('../../')}">Início</a> › <a href="{link('../')}">Guias</a> › {g['tema']}</p>
<div class="mast"><span>Guia</span><span>{g['tema']}</span></div>
<h1 class="g">{g['titulo']}</h1>
<p class="dek">{g['subtitulo']}</p>
<p class="by"><span>Por <strong>Vinicius de Oliveira</strong> · OAB/MG 219.408</span><time datetime="{g['data']}">{g['data_humana']}</time><span>Leitura de {g['leitura_min']} min</span></p>
{ir}
{corpo}
{triagem(g['triagem'])}
<section><p class="kick">Outros guias</p><ul class="lst">{outros}</ul></section>
</article></main>
""" + foot(d)
    write(f"guias/{g['slug']}/index.html", html)


def guias_indice():
    url = f"{BASE}/guias/"
    title = f"Guias para empresas e operações digitais | VMO"
    desc = "Guias curtos para quem vende pela internet: saldo bloqueado em gateway, conta suspensa em marketplace e resposta a reclamações de consumidores."
    ld = {"@context": "https://schema.org", "@graph": [ORG, {"@type": "CollectionPage", "@id": f"{url}#page", "name": "Guias",
          "url": url, "description": desc, "inLanguage": "pt-BR", "publisher": {"@id": f"{BASE}/#org"},
          "hasPart": [{"@type": "Article", "headline": g["titulo"], "url": f"{url}{g['slug']}/"} for g in GUIAS]}]}
    html = head(title, desc, url, 1, f"guia-{GUIAS[0]['slug']}.jpg", GUIAS[0]["titulo"], jsonld=ld) + topbar(1, "guias") + f"""
<main class="wrap"><div class="col">
<p class="crumbs"><a href="{link('../')}">Início</a> › Guias</p>
<div class="mast"><span>VMO</span><span>Guias</span></div>
<h1>Guias</h1>
<p class="dek">O que fazer, em ordem, quando a operação trava.</p>
<div style="margin-top:34px">{lista_guias('../')}</div>
{triagem('geral')}
</div></main>
""" + foot(1)
    write("guias/index.html", html)


ATUACAO = [
    ("Contratos e operações digitais", "Parcerias, mentorias, influenciadores, plataformas, gateways e termos de uso."),
    ("Societário", "Entrada e saída de sócios, participação, governança e regras de decisão."),
    ("Trabalhista", "Prevenção, defesa e acordos nas relações com a equipe."),
    ("Cível e consumo", "Cobranças, responsabilidade civil, bloqueio de contas e relação com clientes."),
    ("Tributário estratégico", "Análise da carga tributária e dos riscos fiscais da operação."),
    ("Criminal", "Defesa e orientação quando a atividade da empresa chega à esfera penal."),
]
METODO = [
    ("Diagnóstico", "Entendemos como a empresa opera, quem decide, quem recebe e onde estão os riscos."),
    ("Plano de ação", "Os riscos entram em ordem de prioridade, com escopo, prazo e responsável definidos."),
    ("Implementação", "Contratos, políticas, notificações e medidas judiciais saem do papel."),
    ("Acompanhamento", "Monitoramos processos, revisamos contratos e apoiamos as decisões do mês."),
]


def write(rel, html):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html, encoding="utf-8")


def picture(depth, e, small=False):
    a = "../" * depth
    sfx = "-640" if small else ""
    w, h = (640, 360) if small else (1080, 608)
    return (f'<picture><source type="image/webp" srcset="{a}assets/img/{e["imagem"]}{sfx}.webp">'
            f'<img src="{a}assets/img/{e["imagem"]}{sfx}.jpg" width="{w}" height="{h}" alt="{esc(e["imagem_alt"])}" '
            f'loading="lazy" decoding="async"></picture>')


def og_alt(e, lang="pt"):
    if lang == "en":
        return f"{e['titulo']} — VMO The Business Letter No. {e['numero']}"
    return f"{e['titulo']} — VMO The Business Letter nº {e['numero']}"


def card(depth, e, href, lang="pt"):
    num, ler = ("No.", "Read the edition") if lang == "en" else ("Nº", "Ler a edição")
    return f"""<a class="card" href="{href}">
{picture(depth, e, small=True)}
<div><span class="meta">{num} {e['numero']} · {e['mes_ano']} · {e['editoria']}</span>
<h3>{e['titulo_html']}</h3>
<p>{e['subtitulo']}</p><span class="go">{ler}</span></div></a>"""


def edicao(e):
    d = 2
    url = url_edicao(e)
    corpo = (FONTE / "edicoes" / f"{e['slug']}.html").read_text(encoding="utf-8").strip()
    art = {"@type": "Article", "@id": f"{url}#article", "headline": e["titulo"],
           "alternativeHeadline": e["subtitulo"], "description": e["seo_descricao"],
           "image": [f"{BASE}/assets/img/{e['og_imagem']}", f"{BASE}/assets/img/{e['imagem']}.jpg"],
           "datePublished": iso(e), "dateModified": e.get("atualizado_iso", iso(e)),
           "author": {"@id": f"{BASE}/#vinicius"}, "publisher": {"@id": f"{BASE}/#org"},
           "mainEntityOfPage": url, "url": url, "inLanguage": "pt-BR",
           "articleSection": e["secao"], "keywords": e["palavras_chave"],
           "isPartOf": {"@type": "CreativeWorkSeries", "name": "The Business Letter", "url": f"{BASE}/business-letter/"}}
    if e.get("legislacao"):
        art["mentions"] = {"@type": "Legislation", "name": e["legislacao"]["nome"], "legislationDate": e["legislacao"]["data"]}
    if e.get("pdf"):
        art["associatedMedia"] = {"@type": "MediaObject", "contentUrl": f"{BASE}/business-letter/pdf/{e['pdf']}",
                                  "encodingFormat": "application/pdf"}
    ld = {"@context": "https://schema.org", "@graph": [ORG, PERSON, art,
          {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{BASE}/"},
              {"@type": "ListItem", "position": 2, "name": "Business Letter", "item": f"{BASE}/business-letter/"},
              {"@type": "ListItem", "position": 3, "name": f"Nº {e['numero']} — {e['titulo']}", "item": url}]}]}
    tags = "".join(f'<meta property="article:tag" content="{esc(k)}">\n' for k in e["palavras_chave"][:4])
    extra = (f'<meta property="article:published_time" content="{iso(e)}">\n'
             f'<meta property="article:modified_time" content="{e.get("atualizado_iso", iso(e))}">\n'
             '<meta property="article:author" content="Vinicius de Oliveira">\n'
             f'<meta property="article:section" content="{esc(e["secao"])}">\n{tags}')
    pdf_btn = (f'<a class="btn p" href="../pdf/{e["pdf"]}" type="application/pdf">Baixar a edição em PDF</a>'
               if e.get("pdf") and not PREVIA else "")
    en = EN_POR_SLUG.get(e["slug"])
    alternates = [("pt-BR", url), ("en", url_edicao_en(en)), ("x-default", url)] if en else None
    outro = ("English", f"../../en/business-letter/{e['slug']}/", "en") if en else None
    if en:
        art["workTranslation"] = {"@id": f"{url_edicao_en(en)}#article"}
    html = head(e["seo_titulo"], e["seo_descricao"], url, d, e["og_imagem"], og_alt(e), "article", extra, ld,
                alternates=alternates) + topbar(d, "bl", outro=outro) + f"""
<main class="wrap"><article class="col">
<p class="crumbs"><a href="{link('../../')}">Início</a> › <a href="{link('../')}">Business Letter</a> › Nº {e['numero']}</p>
<div class="mast"><span>The Business Letter</span><span>Nº {e['numero']} · {e['mes_ano']}</span></div>
<p class="kick">{e['editoria']}</p>
<h1>{e['titulo_html']}</h1>
<p class="dek">{e['subtitulo']}</p>
<p class="by"><span>Por <strong>Vinicius de Oliveira</strong> · OAB/MG 219.408</span><time datetime="{e['data']}">{e['data_humana']}</time><span>Leitura de {e['leitura_min']} min</span></p>

{corpo}

<div class="acts">
{pdf_btn}
<a class="btn" href="{link('../')}">Todas as edições</a>
</div>
{inscricao(d)}
</article></main>
""" + foot(d)
    write(f"business-letter/{e['slug']}/index.html", html)


def lista():
    d = 1
    url = f"{BASE}/business-letter/"
    title = f"The Business Letter | {MARCA}"
    desc = f"Edições da newsletter da {MARCA} sobre direito aplicado à gestão de empresas: trabalho, contratos, sociedade e risco."
    ld = {"@context": "https://schema.org", "@graph": [ORG,
          {"@type": "CollectionPage", "@id": f"{url}#page", "name": "The Business Letter", "url": url,
           "description": desc, "inLanguage": "pt-BR", "publisher": {"@id": f"{BASE}/#org"},
           "hasPart": [{"@type": "Article", "headline": e["titulo"], "url": url_edicao(e), "datePublished": iso(e)} for e in EDICOES]},
          {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{BASE}/"},
              {"@type": "ListItem", "position": 2, "name": "Business Letter", "item": url}]}]}
    cards = "\n".join(card(d, e, link(f"{e['slug']}/")) for e in EDICOES)
    alternates = [("pt-BR", url), ("en", f"{BASE}/en/business-letter/"), ("x-default", url)] if EN else None
    outro = ("English", "../en/business-letter/", "en") if EN else None
    html = head(title, desc, url, d, ULTIMA["og_imagem"], og_alt(ULTIMA), jsonld=ld,
                alternates=alternates) + topbar(d, "bl", outro=outro) + f"""
<main class="wrap"><div class="col">
<p class="crumbs"><a href="{link('../')}">Início</a> › Business Letter</p>
<div class="mast"><span>VMO</span><span>Edições</span></div>
<h1>The Business Letter</h1>
<p class="dek">Direito aplicado à gestão de empresas, em edições curtas.</p>
<div style="margin-top:34px">{cards}</div>
{inscricao(d)}
</div></main>
""" + foot(d)
    write("business-letter/index.html", html)


SOBRE = """<p class="cargo">Fundador e gestor de negócios</p>
<p>Advogado formado pela PUC Minas e inscrito na OAB/MG sob o nº 219.408, Vinicius de Oliveira idealizou a VMO Advocacia para aproximar o jurídico da gestão das empresas.</p>
<p>Coordena a estratégia dos casos e a relação com os clientes, com atenção especial a contratos, estrutura societária e operações digitais.</p>"""


# Painel interativo: cada situação soma um ponto nas áreas indicadas; "passo" é a orientação mostrada.
PAINEL_AREAS = ["Contratos", "Societário", "Trabalhista", "Cível e consumo", "Tributário"]
PAINEL = [
    ("Vende por marketplace ou recebe por gateway", [0, 3], "Leia as regras de retenção e bloqueio e guarde a prova de cada entrega."),
    ("Tem sócio sem acordo por escrito", [1], "Registre participação, funções, retiradas e regra de saída."),
    ("Contrata prestadores como PJ ou MEI", [2, 4], "Compare o contrato com a rotina real de trabalho."),
    ("Usa contrato copiado da internet", [0, 3], "Revise objeto, prazo, rescisão, multa e responsabilidade."),
    ("Tem parceria ou divisão de receita informal", [0, 1, 4], "Formalize quem entrega o quê, como se divide e quem paga os tributos."),
    ("Recebe reclamações ou pedidos de reembolso", [3], "Separe por motivo e padronize a resposta e a política de reembolso."),
    ("Recebeu notificação ou processo", [3], "Confira o prazo de resposta hoje e preserve os documentos."),
    ("Cresceu e não revisou os impostos", [4], "Revise o regime tributário e as notas com a contabilidade."),
]


def painel():
    itens = "".join(f'<label><input type="checkbox" value="{i}"><span>{t}</span></label>' for i, (t, _, _) in enumerate(PAINEL))
    barras = "".join(f'<div class="br"><span>{a}</span><i><b></b></i><em>0</em></div>' for a in PAINEL_AREAS)
    dados = json.dumps([[t, a, p] for t, a, p in PAINEL], ensure_ascii=False)
    zap = f'<a class="btn p" id="pn-zap" href="https://wa.me/{WHATSAPP}" hidden>Levar este mapa ao WhatsApp</a>' if WHATSAPP else ""
    return f"""<section class="faixa" id="mapa"><div class="intro"><h2>Mapa de atenção da empresa</h2><p class="dek">Marque o que acontece hoje na sua operação. O painel mostra as áreas envolvidas e por onde começar.</p></div>
<div class="pn"><fieldset><legend>Hoje a empresa…</legend>{itens}</fieldset>
<div class="tela" aria-live="polite"><p class="tot"><strong id="pn-n">0</strong> <span id="pn-t">situações marcadas</span></p>{barras}
<h3>Por onde começar</h3><ol id="pn-l"><li>Marque ao menos uma situação ao lado.</li></ol>{zap}</div></div>
<p class="notes">Ferramenta informativa. A contagem indica temas para verificar e não substitui a análise do caso. Nada do que você marca é gravado.</p></section>
<script>
(function(){{var D={dados},A={json.dumps(PAINEL_AREAS, ensure_ascii=False)},s=document.getElementById('mapa'),z=document.getElementById('pn-zap'),l=document.getElementById('pn-l');
var M=A.map(function(_,k){{return D.filter(function(d){{return d[1].indexOf(k)>=0}}).length}});
function r(){{var m=[].filter.call(s.querySelectorAll('input'),function(c){{return c.checked}}).map(function(c){{return D[c.value]}});
document.getElementById('pn-n').textContent=m.length;document.getElementById('pn-t').textContent=m.length===1?'situação marcada':'situações marcadas';
s.querySelectorAll('.br').forEach(function(b,k){{var n=m.filter(function(d){{return d[1].indexOf(k)>=0}}).length;b.querySelector('b').style.width=(n/Math.max.apply(null,M)*100)+'%';b.querySelector('em').textContent=n}});
l.textContent='';(m.length?m.map(function(d){{return d[2]}}):['Marque ao menos uma situação ao lado.']).forEach(function(t){{var i=document.createElement('li');i.textContent=t;l.appendChild(i)}});
if(z){{z.hidden=!m.length;z.href='https://wa.me/{WHATSAPP}?text='+encodeURIComponent('Olá. Fiz o mapa de atenção no site da VMO Advocacia.\\n'+m.map(function(d){{return '- '+d[0]}}).join('\\n'))}}}}
s.addEventListener('change',r);r()}})();
</script>"""


def inicio():
    url = f"{BASE}/"
    title = f"{MARCA} | Advogado empresarial em Belo Horizonte"
    desc = "Escritório de advocacia empresarial em Belo Horizonte/MG: contratos, operações digitais, societário, trabalhista, cível, consumo, tributário e criminal."
    ld = {"@context": "https://schema.org", "@graph": [ORG, PERSON,
          {"@type": "WebSite", "@id": f"{BASE}/#site", "name": MARCA, "url": url,
           "inLanguage": "pt-BR", "publisher": {"@id": f"{BASE}/#org"}}]}
    guias = "".join(f'<a href="{link("guias/" + g["slug"] + "/")}"><b>{g["titulo"]}</b><span>{g["resumo"]}</span><i>Ler o guia</i></a>' for g in GUIAS[:3])
    atua = "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in ATUACAO)
    metodo = "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in METODO)
    cards = "".join(card(0, e, link("business-letter/" + e["slug"] + "/")) for e in EDICOES[:2])
    html = head(title, desc, url, 0, "vmo-og.jpg", "VMO Advocacia: advocacia para empresas e operações digitais", jsonld=ld) + topbar(0) + f"""
<main class="wrap">
<div class="hero"><div class="ceu" aria-hidden="true"></div><div>
<h1>Advocacia para empresas e operações digitais.</h1>
<p class="lead">A VMO Advocacia une visão jurídica e gestão para estruturar negócios, prevenir riscos e conduzir conflitos.</p>
<div class="acts"><a class="btn p" href="#contato">Falar com o escritório</a><a class="btn" href="#metodo">Conhecer o método</a></div>
<p class="who">Belo Horizonte/MG · Responsável: Vinicius de Oliveira, OAB/MG 219.408</p>
</div>
</div>
<section class="faixa esc" id="escritorio"><div><h2>O escritório</h2><p class="lead">A VMO Advocacia atende empresas tradicionais e operações digitais. O trabalho começa pelo negócio: como ele vende, recebe, contrata e cresce. A partir daí, a estratégia jurídica passa a fazer parte da gestão.</p></div>
<figure><picture><source type="image/webp" srcset="assets/img/reuniao.webp"><img src="assets/img/reuniao.jpg" width="1400" height="1400" alt="Vinicius de Oliveira em reunião, sentado diante de uma janela com vista para a cidade" decoding="async"></picture></figure></section>
<section class="faixa" id="atuacao"><h2>Áreas de atuação</h2><ul class="at a3">{atua}</ul>
<div class="equipe"><h3>Equipe</h3><p>O escritório atua com advogados parceiros nas áreas cível, trabalhista, criminal e tributária estratégica. Cada demanda é conduzida por quem atua na matéria, sob a coordenação de Vinicius de Oliveira.</p></div></section>
<section class="faixa" id="metodo"><h2>Método VMO</h2><ol class="met">{metodo}</ol></section>
{painel()}
<section class="faixa eu" id="sobre"><figure><picture><source type="image/webp" srcset="assets/img/vinicius-sobre.webp"><img src="assets/img/vinicius-sobre.jpg" width="1100" height="1375" alt="Vinicius de Oliveira, de terno, sorrindo e acenando em uma escadaria" decoding="async"></picture></figure><div class="sobre"><h2>Vinicius de Oliveira</h2>{SOBRE}</div></section>
<section class="faixa"><h2>Guias para empresas</h2><div class="g3">{guias}</div></section>
<section class="faixa"><h2>The Business Letter</h2><div class="g2">{cards}</div>
<div class="acts"><a class="btn" href="{link('business-letter/')}">Todas as edições</a></div>{inscricao(0)}</section>
<div class="faixa duas">{triagem("geral")}</div>
</main>
""" + foot(0)
    write("index.html", html)


def edicao_en(e):
    d = 3
    url = url_edicao_en(e)
    pt_url = url_edicao(e)
    corpo = (FONTE / "edicoes" / "en" / f"{e['slug']}.html").read_text(encoding="utf-8").strip()
    art = {"@type": "Article", "@id": f"{url}#article", "headline": e["titulo"],
           "alternativeHeadline": e["subtitulo"], "description": e["seo_descricao"],
           "image": [f"{BASE}/assets/img/{e['og_imagem']}", f"{BASE}/assets/img/{e['imagem']}.jpg"],
           "datePublished": f"{e['data_en']}T09:00:00-03:00", "dateModified": f"{e['data_en']}T09:00:00-03:00",
           "author": {"@id": f"{BASE}/#vinicius"}, "publisher": {"@id": f"{BASE}/#org"},
           "mainEntityOfPage": url, "url": url, "inLanguage": "en",
           "articleSection": e["secao"], "keywords": e["palavras_chave"],
           "translationOfWork": {"@id": f"{pt_url}#article"},
           "isPartOf": {"@type": "CreativeWorkSeries", "name": "The Business Letter", "url": f"{BASE}/en/business-letter/"}}
    ld = {"@context": "https://schema.org", "@graph": [ORG, PERSON, art,
          {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "VMO", "item": f"{BASE}/"},
              {"@type": "ListItem", "position": 2, "name": "The Business Letter in English", "item": f"{BASE}/en/business-letter/"},
              {"@type": "ListItem", "position": 3, "name": f"No. {e['numero']} — {e['titulo']}", "item": url}]}]}
    tags = "".join(f'<meta property="article:tag" content="{esc(k)}">\n' for k in e["palavras_chave"][:4])
    extra = (f'<meta property="article:published_time" content="{e["data_en"]}T09:00:00-03:00">\n'
             '<meta property="article:author" content="Vinicius de Oliveira">\n'
             f'<meta property="article:section" content="{esc(e["secao"])}">\n{tags}')
    alternates = [("pt-BR", pt_url), ("en", url), ("x-default", pt_url)]
    pt_rel = f"../../../business-letter/{e['slug']}/"
    html = head(e["seo_titulo"], e["seo_descricao"], url, d, e["og_imagem"], og_alt(e, "en"), "article", extra, ld,
                lang="en", alternates=alternates) + topbar(d, "bl", "en", ("Português", pt_rel, "pt-BR")) + f"""
<main class="wrap"><article class="col">
<p class="crumbs"><a href="{link('../../../')}">VMO</a> › <a href="{link('../')}">Business Letter</a> › No. {e['numero']}</p>
<div class="mast"><span>The Business Letter</span><span>No. {e['numero']} · {e['mes_ano']}</span></div>
<p class="kick">{e['editoria']}</p>
<h1>{e['titulo_html']}</h1>
<p class="dek">{e['subtitulo']}</p>
<p class="by"><span>By <strong>Vinicius de Oliveira</strong> · Brazilian lawyer, OAB/MG 219.408</span><time datetime="{e['data']}">{e['data_humana']}</time><span>{e['leitura_min']}-minute read</span></p>

{corpo}

<div class="acts">
<a class="btn" href="{link('../')}">All editions</a>
<a class="btn" href="{link(pt_rel)}" hreflang="pt-BR" lang="pt-BR">Ler em português</a>
</div>
{inscricao(d, "en")}
</article></main>
""" + foot(d, "en")
    write(f"en/business-letter/{e['slug']}/index.html", html)


def lista_en():
    d = 2
    url = f"{BASE}/en/business-letter/"
    pt_url = f"{BASE}/business-letter/"
    title = "The Business Letter in English | VMO"
    desc = ("English editions of The Business Letter: Brazilian business law applied to company management, "
            "for companies that operate or sell in Brazil.")
    ld = {"@context": "https://schema.org", "@graph": [ORG,
          {"@type": "CollectionPage", "@id": f"{url}#page", "name": "The Business Letter in English", "url": url,
           "description": desc, "inLanguage": "en", "publisher": {"@id": f"{BASE}/#org"},
           "hasPart": [{"@type": "Article", "headline": e["titulo"], "url": url_edicao_en(e),
                        "datePublished": f"{e['data_en']}T09:00:00-03:00"} for e in EN]},
          {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "VMO", "item": f"{BASE}/"},
              {"@type": "ListItem", "position": 2, "name": "The Business Letter in English", "item": url}]}]}
    cards = "\n".join(card(d, e, link(f"{e['slug']}/"), "en") for e in EN)
    alternates = [("pt-BR", pt_url), ("en", url), ("x-default", pt_url)]
    html = head(title, desc, url, d, EN[0]["og_imagem"], og_alt(EN[0], "en"), jsonld=ld, lang="en",
                alternates=alternates) + topbar(d, "bl", "en", ("Português", "../../business-letter/", "pt-BR")) + f"""
<main class="wrap"><div class="col">
<p class="crumbs"><a href="{link('../../')}">VMO</a> › Business Letter</p>
<div class="mast"><span>VMO</span><span>English editions</span></div>
<h1>The Business Letter</h1>
<p class="dek">Brazilian business law applied to company management, in short editions. Written in Belo Horizonte, Brazil.</p>
<div style="margin-top:34px">{cards}</div>
{inscricao(d, "en")}
</div></main>
""" + foot(d, "en")
    write("en/business-letter/index.html", html)


def pagina_legal(rel, depth, lang, title, desc, h1, dek, secoes, atualizado):
    url = f"{BASE}/{rel}"
    corpo = "\n".join(f"<section><h2>{h}</h2>\n{c}</section>" for h, c in secoes)
    ld = {"@context": "https://schema.org", "@graph": [ORG,
          {"@type": "WebPage", "@id": f"{url}#page", "name": h1, "url": url, "description": desc,
           "inLanguage": "en" if lang == "en" else "pt-BR", "publisher": {"@id": f"{BASE}/#org"}}]}
    alternates = None
    if inscricao_ativa("pt") and inscricao_ativa("en"):
        pt, en = f"{BASE}/privacidade/", f"{BASE}/en/privacy/"
        alternates = [("pt-BR", pt), ("en", en), ("x-default", pt)]
    outro = None
    if alternates:
        outro = ("Português", "../../privacidade/", "pt-BR") if lang == "en" else ("English", "../en/privacy/", "en")
    html = head(title, desc, url, depth, ULTIMA["og_imagem"], og_alt(ULTIMA), jsonld=ld, lang=lang,
                alternates=alternates) + topbar(depth, lang=lang, outro=outro) + f"""
<main class="wrap"><article class="col legal">
<div class="mast" style="margin-top:40px"><span>VMO</span><span>{'Privacy' if lang == 'en' else 'Privacidade'}</span></div>
<h1>{h1}</h1>
<p class="dek">{dek}</p>
{corpo}
<p class="disc">{atualizado}</p>
</article></main>
""" + foot(depth, lang)
    write(f"{rel}index.html", html)


def privacidade():
    prov = INSCRICAO["provedor"]
    secoes = [
        ("Quem é o controlador",
         "<p>Vinicius de Oliveira, advogado inscrito na OAB/MG sob o nº 219.408, responsável pela "
         f"{MARCA} e pela The Business Letter, em Belo Horizonte/MG. É quem decide sobre o tratamento dos dados "
         "descritos aqui (Lei nº 13.709/2018, a LGPD, art. 5º, VI).</p>"),
        ("Que dados são coletados",
         "<p>O e-mail informado no formulário de inscrição e o registro de data e hora do consentimento e da "
         "confirmação da inscrição.</p>"),
        ("Para que servem",
         "<p>Somente para enviar as edições da The Business Letter e avisos ligados a ela. A lista não é vendida "
         "nem cedida a terceiros.</p>"),
        ("Base legal",
         "<p>O consentimento (LGPD, art. 7º, I), dado ao marcar a caixa do formulário e confirmado pelo link "
         "enviado ao seu e-mail.</p>"),
        ("Onde os dados ficam",
         f"<p>A lista fica na {prov}, plataforma de envio de e-mails que atua como operadora (LGPD, art. 5º, VII), "
         "em servidores na União Europeia. Como isso é uma transferência internacional de dados, ela se apoia no "
         "consentimento específico e em destaque dado no formulário, que informa o caráter internacional da "
         "transferência (LGPD, art. 33, VIII).</p>"),
        ("Por quanto tempo",
         "<p>Enquanto a inscrição estiver ativa. Depois do cancelamento, o endereço só é mantido, se necessário, "
         "numa lista de bloqueio, para garantir que você não receba novos envios.</p>"),
        ("Seus direitos",
         "<p>Você pode, a qualquer momento, confirmar se seus dados são tratados, acessá-los, corrigi-los, pedir "
         "a eliminação ou a portabilidade, saber com quem foram compartilhados e revogar o consentimento "
         "(LGPD, arts. 8º, § 5º, e 18).</p>"),
        ("Como cancelar ou fazer um pedido",
         "<p>Todo e-mail da The Business Letter traz um link para cancelar a inscrição. Para os demais pedidos, "
         "basta responder a qualquer edição recebida.</p>"),
        ("Cookies",
         "<p>Este site não usa cookies de publicidade nem ferramentas de análise de visitas.</p>"),
    ]
    pagina_legal("privacidade/", 1, "pt", f"Aviso de privacidade | {MARCA}",
                 "Como a VMO Advocacia trata o e-mail de quem assina a The Business Letter: finalidade, "
                 "base legal, onde os dados ficam e seus direitos.",
                 "Aviso de privacidade", "Como é tratado o e-mail de quem assina a The Business Letter.",
                 secoes, f"Atualizado em {PRIVACIDADE_DATA[1]}.")


def privacy_en():
    prov = INSCRICAO["provedor"]
    secoes = [
        ("Who the controller is",
         "<p>Vinicius de Oliveira, a Brazilian lawyer registered with the Brazilian Bar (OAB/MG No. 219,408), "
         f"responsible for {MARCA} and The Business Letter, in Belo Horizonte, Brazil. He decides how the data "
         "described here is processed (Brazilian General Data Protection Law, Law No. 13,709/2018, the LGPD, "
         "art. 5, VI).</p>"),
        ("What data is collected",
         "<p>The email address entered in the subscription form and a record of the date and time of your consent "
         "and of the subscription confirmation.</p>"),
        ("What it is used for",
         "<p>Only to send editions of The Business Letter and notices related to it. The list is not sold or "
         "given to third parties.</p>"),
        ("Legal basis",
         "<p>Consent (LGPD, art. 7, I), given by ticking the box in the form and confirmed through the link sent "
         "to your email.</p>"),
        ("Where the data is stored",
         f"<p>The list is kept by {prov}, an email platform acting as processor (LGPD, art. 5, VII), on servers in "
         "the European Union. Because this is an international data transfer, it relies on the specific and "
         "prominent consent given in the form, which states that the transfer is international (LGPD, art. 33, "
         "VIII).</p>"),
        ("How long it is kept",
         "<p>While your subscription is active. After you unsubscribe, the address is only kept, where needed, on "
         "a suppression list to make sure you receive no further emails.</p>"),
        ("Your rights",
         "<p>At any time, you can confirm whether your data is processed, access it, correct it, ask for its "
         "deletion or portability, find out who it was shared with and withdraw your consent (LGPD, arts. 8, "
         "§ 5, and 18).</p>"),
        ("How to unsubscribe or make a request",
         "<p>Every email from The Business Letter has an unsubscribe link. For any other request, simply reply to "
         "any edition you receive.</p>"),
        ("Cookies",
         "<p>This site does not use advertising cookies or visitor analytics tools.</p>"),
    ]
    pagina_legal("en/privacy/", 2, "en", f"Privacy notice | {MARCA}",
                 "How VMO Advocacia handles the email addresses of The Business Letter subscribers: "
                 "purpose, legal basis, storage and your rights.",
                 "Privacy notice", "How the email addresses of The Business Letter subscribers are handled.",
                 secoes, f"Last updated {PRIVACIDADE_DATA[2]}.")


def extras():
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    hoje = max(e.get("atualizado_iso", iso(e))[:10] for e in EDICOES)
    urls = [(f"{BASE}/", hoje), (f"{BASE}/business-letter/", hoje)]
    urls.append((f"{BASE}/guias/", max(g["data"] for g in GUIAS)))
    urls += [(f"{BASE}/guias/{g['slug']}/", g["data"]) for g in GUIAS]
    if inscricao_ativa("pt"):
        urls.append((f"{BASE}/privacidade/", PRIVACIDADE_DATA[0]))
    if inscricao_ativa("en"):
        urls.append((f"{BASE}/en/privacy/", PRIVACIDADE_DATA[0]))
    if EN:
        urls.append((f"{BASE}/en/business-letter/", max(e["data_en"] for e in EN)))
        urls += [(url_edicao_en(e), e["data_en"]) for e in EN]
    for e in EDICOES:
        urls.append((url_edicao(e), e.get("atualizado_iso", iso(e))[:10]))
        if e.get("pdf"):
            urls.append((f"{BASE}/business-letter/pdf/{e['pdf']}", e["data"]))
    body = "".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>" for u, d in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n')
    write("CNAME", f"{DOMINIO}\n")
    write(".nojekyll", "")
    write("404.html", f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Página não encontrada | VMO</title><meta name="robots" content="noindex"><link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml"><style>{CSS.replace('{F}', '')}</style></head><body>
<header class="top"><div class="wrap"><a class="brand" href="/"><b>VMO<i></i></b><span>Advocacia</span></a><nav class="nav"><a href="/guias/">Guias</a><a href="/business-letter/">Business Letter</a></nav></div></header>
<main class="wrap"><div class="col"><div class="mast" style="margin-top:40px"><span>Erro 404</span><span>VMO</span></div><h1>Página não encontrada.</h1><p class="dek">O endereço pode ter mudado. As edições estão reunidas na Business Letter.</p><div class="acts"><a class="btn p" href="/business-letter/">Ir para a Business Letter</a><a class="btn" href="/">Início</a></div></div></main></body></html>
""")


for e in EDICOES:
    assert (FONTE / "edicoes" / f"{e['slug']}.html").exists(), f"falta fonte/edicoes/{e['slug']}.html"
    edicao(e)
for e in EN:
    assert e["slug"] in {x["slug"] for x in EDICOES}, f"edição em inglês sem a original em português: {e['slug']}"
    assert (FONTE / "edicoes" / "en" / f"{e['slug']}.html").exists(), f"falta fonte/edicoes/en/{e['slug']}.html"
    edicao_en(e)
if EN:
    lista_en()
if inscricao_ativa("pt"):
    privacidade()
if inscricao_ativa("en"):
    privacy_en()
for g in GUIAS:
    guia(g)
guias_indice()
lista()
inicio()
if PREVIA:
    # a prévia precisa das imagens e da fonte, mas não do PDF
    for sub in ("assets/fonts", "assets/img"):
        shutil.copytree(RAIZ / "docs" / sub, OUT / sub, dirs_exist_ok=True)
else:
    extras()
print("ok:", OUT, "| edições:", ", ".join(e["slug"] for e in EDICOES))

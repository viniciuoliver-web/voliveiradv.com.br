# voliveiradv.com.br — VMO · The Business Letter

Site da VMO Advocacia Empresarial (Vinicius de Oliveira, OAB/MG 219.408, Belo Horizonte/MG).
O GitHub Pages publica a pasta `docs/` da branch `main` no domínio `voliveiradv.com.br`.
Tudo em `docs/` é público. Os arquivos de origem ficam em `fonte/`.

- Marca: "VMO" + quadradinho laranja + "Advocacia". Abertura do início sem foto, só com a galeria de colunas brancas (render de `fonte/ferramentas/galeria.c`, tratado por `galeria.py`): tom sóbrio, sem azul-céu, grade de janelas nem curva abstrata. A linguagem é reta: colunas, quadradinho laranja e faixa azul-marinho no Método, que conversa com o rodapé. Fotos ficam em "O escritório" e na apresentação do fundador.

## Marca e padrão visual
- A marca é **VMO Advocacia** (decisão do dono, dez/2026). O domínio usa "voliveiradv".
- Fundo branco e fotos em preto e branco, menos a da reunião, que é colorida (pedido do dono); azul-marinho #071426 nos títulos e no rodapé; laranja #E65A1E nos detalhes (#C94717 em botões e links). Sem rótulo miúdo em caixa alta. Fonte Inter (auto-hospedada em `docs/assets/fonts`). Nada de serifa nem de fundo bege.
- Fotos em preto e branco. Nenhuma imagem com marca de terceiros visível.
- O CSS está em `fonte/build.py` (constante `CSS`). Mudou o CSS, regenere todas as páginas.

## Regras de conteúdo
- Revisão dupla: refaça as contas e confira toda afirmação jurídica em fonte oficial e atual (lei, emenda, súmula) antes de publicar.
- Nada de nota interna, marcador ou instrução entre colchetes no texto publicado.
- Conteúdo informativo, compatível com o Provimento 205/2021 da OAB: sem promessa de resultado e sem chamada agressiva para contratação.
- O texto da edição vem do PDF que o dono envia. Acréscimos (base normativa, memória de cálculo) precisam estar corretos e ser informados a ele.

## Publicar uma nova edição
A partir da raiz do repositório:
1. Guarde o PDF e a foto em `fonte/originais/` (`blNN-original.pdf`, `blNN-foto.jpg`). Fotos de dentro do PDF: `pdfimages -all <pdf> /tmp/x`.
2. Acrescente a edição em `fonte/edicoes.json` (copie o formato da edição 01; `slug` = `NN-assunto-em-poucas-palavras`).
   `seo_titulo` com até 60 caracteres, `seo_descricao` entre 120 e 160.
3. Escreva o corpo em `fonte/edicoes/<slug>.html`, do `<figure>` até o aviso final, usando as classes que já existem
   (`stat`, `norma`, `pull`, `cen`, `box`, `notes`, `details`, `diag`, `disc`). Imagens com `../../assets/img/...`.
4. Gere a capa: `python3 fonte/ferramentas/imagem.py fonte/originais/blNN-foto.jpg blNN-capa [--topo PIXELS]`
5. Gere a imagem de compartilhamento: `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 fonte/ferramentas/og.py <slug> fonte/originais/blNN-foto.jpg`
6. Copie o PDF com metadados: `python3 fonte/ferramentas/pdfmeta.py fonte/originais/blNN-original.pdf <slug>`
7. Gere o site: `python3 fonte/build.py` (refaz início, lista, edições, sitemap e robots).
8. Confira: sirva `docs/` (`python3 -m http.server -d docs`), tire prints em 1280px e 390px, veja se não há rolagem lateral,
   links quebrados ou JSON-LD inválido.
9. Faça o commit na `main` e o push. O Pages publica em cerca de um minuto.

Edição enviada só como texto (sem PDF do dono), como a nº 02: monte a versão impressa em `fonte/impressos/blNN.html`
(copie `bl02.html`; A4, Inter em TTF de `fonte/impressos/fontes/`, imagens de `docs/assets/img/`) e gere
`fonte/originais/blNN-original.pdf` com `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 fonte/ferramentas/impresso.py NN`
(o script avisa se alguma página estoura). Depois siga do passo 6. O texto do dono vai em `fonte/originais/blNN-texto.md`.

Prévia sem publicar: `python3 fonte/build.py --previa /tmp/previa` (links com index.html, sem PDF).
Prévia com tudo ligado (inscrição, inglês e LinkedIn de exemplo): acrescente `--tudo`. Só vale para a prévia.

## Chaves de ativação (topo de `fonte/build.py`)
- `LINKEDIN`: URL do perfil. Preenchida, entra no rodapé e no JSON-LD da pessoa.
- `INSCRICAO["acao"]`: URL do formulário do Brevo da lista em português (o `action` do código de incorporação).
  Preenchida, aparecem o bloco de inscrição (início, lista e fim de cada edição) e o aviso em `/privacidade/`.
  `INSCRICAO["acao_en"]` faz o mesmo nas páginas em inglês e em `/en/privacy/`, com lista separada.
  O formulário envia `EMAIL`, `OPT_IN`, `email_address_check` (armadilha anti-robô) e `locale`. Se o código
  do Brevo usar outros nomes de campo, ajuste a função `inscricao()`. Use confirmação dupla (double opt-in) no Brevo.
  Se trocar de provedor ou de local dos servidores, atualize `provedor`, o texto do consentimento e os avisos.

## Edição em inglês
- Metadados em `fonte/edicoes_en.json` (mesmo `slug` da edição em português); corpo em `fonte/edicoes/en/<slug>.html`,
  com imagens em `../../../assets/img/...`.
- Só vai ao ar com `"publicar": true`, depois da revisão do inglês. Ao publicar, ajuste `data_en` para o dia.
- Imagem de compartilhamento: `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 fonte/ferramentas/og.py <slug> <foto> --en`
  (grava o `og_imagem` da edição em inglês, por exemplo `bl02-og-en.jpg`).
- O build liga as duas versões com hreflang e com o link "English" / "Português" no topo.

## Guias (páginas por problema)
- Metadados em `fonte/guias.json`; corpo em `fonte/guias/<slug>.html` (`{G}` nos links = pasta dos guias). `triagem` escolhe as perguntas em `TRIAGEM`, no `build.py`.
- Imagem de compartilhamento: `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers python3 fonte/ferramentas/og_guias.py`.
- Contato: chaves `WHATSAPP` e `WHATSAPP_EXIBIDO`. A triagem monta a mensagem no aparelho do visitante; nada é gravado.
- Nunca citar nem insinuar caso de cliente. Sem promessa de resultado e sem valores.

## Google Search Console
- `docs/googlee9a6de8556697a22.html` comprova a propriedade do site. Não remover.

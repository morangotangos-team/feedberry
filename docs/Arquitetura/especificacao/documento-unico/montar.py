"""Monta o documento único da Parte III (issue #47) e, se pedido, gera o PDF.

Uso, a partir desta pasta (docs/Arquitetura/especificacao/documento-unico):

    python montar.py          # gera ../Parte-III-Arquitetura-e-Desenho-Detalhado.md
    python montar.py --pdf    # também gera o .pdf (precisa de pandoc, Graphviz e Google Chrome)

O que o script faz com as seções (os arquivos das seções não mudam):

1. junta, na ordem do enunciado, o pré-textual, as seções 1 a 5.4 e o pós-textual;
2. troca a tabela de metadados de cada seção por uma linha com issue, autoria e revisão;
3. tira de cada seção as partes "Referências" e "Histórico" (as referências ficam
   todas juntas no fim do documento, e o uso de IA no Apêndice B) e o aviso repetido
   de que os requisitos são proposta (ele fica uma vez só, nas Convenções);
4. numera as figuras e as tabelas em sequência no documento todo e atualiza as
   citações no texto ("Figura 4.1", "Figuras 2 e 3", "Tabela 4.5");
5. dá legenda às tabelas que não tinham, com o título da subseção;
6. troca os links para os arquivos das seções por links internos e monta o sumário
   e as listas de figuras e de tabelas.

No PDF, os diagramas em Mermaid da Seção 4 são trocados pelas versões em Graphviz
desta pasta (fig-4-*.dot), e os links relativos viram links para o GitHub.
"""

import re
import subprocess
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
ESPEC = PASTA.parent
SAIDA_MD = ESPEC / "Parte-III-Arquitetura-e-Desenho-Detalhado.md"
SAIDA_PDF = SAIDA_MD.with_suffix(".pdf")
REPO_GITHUB = "https://github.com/morangotangos-team/feedberry/blob/develop/"

SECOES = [
    "01-02-introducao-e-stakeholders.md",
    "03-requisitos-nao-funcionais.md",
    "04-ambiente-operacional-web.md",
    "05.1-nivel-1-contexto.md",
    "05.2-05.3-pacotes-e-componentes.md",
    "05.4-nivel-4-codigo.md",
]

# Diagramas Mermaid da Seção 4, na ordem em que aparecem, e a versão em Graphviz de cada um.
MERMAID_PARA_DOT = ["fig-4-1-componentes.dot", "fig-4-2-producao.dot", "fig-4-4-estados-da-sessao.dot"]

QUEBRA = '<div class="quebra"></div>'
ROTULO = r"[0-9]+(?:\.[0-9]+)?[a-z]?"
CITACAO = re.compile(r"\b(Figuras?|Tabelas?)(\s+)(" + ROTULO + r"(?:(?:,\s*|\s+e\s+)" + ROTULO + r")*)")
LEGENDA_FIG = re.compile(r"^\s*[*_]*Figura\s+(" + ROTULO + r")\b")
LEGENDA_TAB = re.compile(r"^\s*[*_]*Tabela\s+(" + ROTULO + r")\b")
SEPARADOR = re.compile(r"^\|\s*:?-{2,}")


def ancora(titulo: str) -> str:
    """Âncora no padrão do GitHub (o mesmo do pandoc com -f gfm)."""
    texto = re.sub(r"<[^>]+>", "", titulo).strip().lower()
    texto = re.sub(r"[`*~\[\]()]", "", texto)
    texto = "".join(c for c in texto if c.isalnum() or c in " -_" or unicodedata.category(c) == "Mn")
    return texto.replace(" ", "-")


def blocos_de_codigo(linhas):
    """Diz, para cada linha, se ela está dentro de um bloco ``` (inclusive as cercas)."""
    dentro, marcas = False, []
    for linha in linhas:
        if linha.strip().startswith("```"):
            marcas.append(True)
            dentro = not dentro
        else:
            marcas.append(dentro)
    return marcas


def limpar_secao(texto: str) -> str:
    linhas = texto.splitlines()
    saida, i = [], 0
    while i < len(linhas):
        linha = linhas[i]
        # Tabela de metadados ("| | |" seguido de "|---|---|"): vira uma linha só.
        if linha.strip() == "| | |" and i + 1 < len(linhas) and SEPARADOR.match(linhas[i + 1]):
            campos = {}
            j = i + 2
            while j < len(linhas) and linhas[j].startswith("|"):
                partes = [p.strip() for p in linhas[j].strip().strip("|").split("|")]
                if len(partes) >= 2:
                    campos[re.sub(r"[*]", "", partes[0]).lower()] = partes[1]
                j += 1
            achar = lambda *chaves: next((v for k, v in campos.items() if k in chaves), None)
            itens = [
                ("Issue", achar("issue")),
                ("Autoria", achar("autor", "autora", "autoria")),
                ("Revisão", achar("revisor", "revisora", "revisão")),
            ]
            saida.append("*" + " · ".join(f"{k}: {v}" for k, v in itens if v) + "*")
            i = j
            continue
        # Aviso repetido de que os requisitos são proposta (fica nas Convenções).
        if linha.startswith("> ⚠️ Os requisitos continuam como **proposta**"):
            i += 1
            continue
        # "## Referências..." e "## Histórico" saem até o próximo "## " ou o fim.
        if re.match(r"^## (Referências|Histórico)", linha):
            i += 1
            while i < len(linhas) and not re.match(r"^#{1,2} ", linhas[i]):
                i += 1
            continue
        saida.append(linha)
        i += 1
    return "\n".join(saida).strip() + "\n"


class Numerador:
    def __init__(self):
        self.figuras, self.tabelas = [], []  # (número, legenda, âncora)

    def numerar(self, texto: str, extra_mapa=None, numerar_tabelas=True):
        linhas = texto.splitlines()
        codigo = blocos_de_codigo(linhas)
        mapa = {"Figura": {}, "Tabela": {}}
        if extra_mapa:
            for tipo in mapa:
                mapa[tipo].update(extra_mapa.get(tipo, {}))

        # 1) legendas de figura existentes, na ordem.
        for n, linha in enumerate(linhas):
            if codigo[n]:
                continue
            m = LEGENDA_FIG.match(linha)
            if m and m.group(1) not in mapa["Figura"]:
                novo = len(self.figuras) + 1
                mapa["Figura"][m.group(1)] = str(novo)
                self.figuras.append([novo, None, f"figura-{novo}"])

        # 2) tabelas: legenda existente (linha anterior) ou legenda nova com o título da subseção.
        titulo_atual, contagem_titulo, novas = "", {}, {}
        for n, linha in enumerate(linhas):
            if codigo[n]:
                continue
            h = re.match(r"^#{1,6}\s+(.*)", linha)
            if h:
                titulo_atual = h.group(1).strip()
                continue
            inicio_tabela = (
                linha.startswith("|")
                and n + 1 < len(linhas)
                and SEPARADOR.match(linhas[n + 1])
                and (n == 0 or not linhas[n - 1].startswith("|"))
            )
            if not inicio_tabela or not numerar_tabelas:
                continue
            anterior = next((linhas[k] for k in range(n - 1, -1, -1) if linhas[k].strip()), "")
            if anterior.strip() == "<!-- sem-numero -->":
                continue
            legenda_manual = re.match(r"<!-- legenda: (.*) -->", anterior.strip())
            novo = len(self.tabelas) + 1
            m = LEGENDA_TAB.match(anterior)
            if m:
                mapa["Tabela"][m.group(1)] = str(novo)
                self.tabelas.append([novo, None, f"tabela-{novo}"])
            else:
                titulo = re.sub(r"[`*]", "", titulo_atual) or "Tabela"
                titulo = re.sub(r"^(Apêndice [A-Z]: |[0-9]+(\.[0-9]+)*\.?\s+)", "", titulo)
                if legenda_manual:
                    titulo = legenda_manual.group(1)
                contagem_titulo[titulo] = contagem_titulo.get(titulo, 0) + 1
                sufixo = f" ({contagem_titulo[titulo]})" if contagem_titulo[titulo] > 1 else ""
                novas[n] = (novo, f"{titulo}{sufixo}")
                self.tabelas.append([novo, f"{titulo}{sufixo}", f"tabela-{novo}"])

        # 3) reescreve citações e legendas fora dos blocos de código.
        def trocar(m):
            tipo = "Figura" if m.group(1).startswith("Figura") else "Tabela"
            rotulos = re.split(r"(,\s*|\s+e\s+)", m.group(3))
            novos = [mapa[tipo].get(r, r) if k % 2 == 0 else r for k, r in enumerate(rotulos)]
            return m.group(1) + m.group(2) + "".join(novos)

        saida = []
        for n, linha in enumerate(linhas):
            if n in novas:
                numero, titulo = novas[n]
                saida.append(f'<a id="tabela-{numero}"></a>**Tabela {numero}:** {titulo}')
                saida.append("")
            if codigo[n]:
                saida.append(linha)
                continue
            linha = CITACAO.sub(trocar, linha)
            m = LEGENDA_FIG.match(linha) or LEGENDA_TAB.match(linha)
            if m:
                tipo = "figura" if "Figura" in linha.split(m.group(1))[0] else "tabela"
                lista = self.figuras if tipo == "figura" else self.tabelas
                numero = int(m.group(1))
                legenda = re.sub(r"^\s*[*_]*(Figura|Tabela)\s+" + m.group(1) + r"\s*[*_]*\s*[:—–.-]?\s*[*_]*\s*", "", linha)
                legenda = legenda.strip().rstrip("*_").strip()
                for item in lista:
                    if item[0] == numero and item[1] is None:
                        curta = re.sub(r"\s*(Fonte editável|Fonte):.*$", "", legenda)
                        item[1] = re.split(r"(?<=[^.])\.\s", curta)[0].rstrip(" .")
                rotulo = "Figura" if tipo == "figura" else "Tabela"
                linha = f'<a id="{tipo}-{numero}"></a>**{rotulo} {numero}:** {legenda}'
            saida.append(linha)
        return "\n".join(saida), mapa


def links_internos(texto: str, ancoras_secoes: dict) -> str:
    def trocar(m):
        alvo = m.group(2)
        arquivo, _, frag = alvo.partition("#")
        nome = Path(arquivo).name
        if arquivo and nome in ancoras_secoes and not arquivo.startswith(("http", "../")):
            return f"{m.group(1)}(#{frag or ancoras_secoes[nome]})"
        return m.group(0)

    return re.sub(r"(\[[^\]]*\])\(([^)\s]+)\)", trocar, texto)


def sem_links(texto: str) -> str:
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", texto or "")


def sumario(texto: str) -> str:
    linhas = ["## Sumário", ""]
    for linha, marca in zip(texto.splitlines(), blocos_de_codigo(texto.splitlines())):
        if marca:
            continue
        h = re.match(r"^(#{1,3})\s+(.*)", linha)
        if not h or h.group(2).strip() in ("Sumário", "Lista de figuras", "Lista de tabelas"):
            continue
        nivel = len(h.group(1))
        titulo = h.group(2).strip()
        linhas.append("  " * (nivel - 1) + f"- [{re.sub(r'`', '', titulo)}](#{ancora(titulo)})")
    return "\n".join(linhas) + "\n"


def montar() -> str:
    numerador = Numerador()
    pre = (PASTA / "pre-textuais.md").read_text(encoding="utf-8")
    pos = (PASTA / "pos-textuais.md").read_text(encoding="utf-8")

    ancoras_secoes = {}
    for nome in SECOES:
        titulo = next(l for l in (ESPEC / nome).read_text(encoding="utf-8").splitlines() if l.startswith("# "))
        ancoras_secoes[nome] = ancora(titulo[2:])

    pre, _ = numerador.numerar(pre)
    partes, mapa_secao4 = [], {}
    for nome in SECOES:
        texto = limpar_secao((ESPEC / nome).read_text(encoding="utf-8"))
        texto, mapa = numerador.numerar(texto)
        if nome.startswith("04-"):
            mapa_secao4 = mapa
        partes.append(QUEBRA + "\n\n" + links_internos(texto, ancoras_secoes))
    # O pós-textual cita figuras da Seção 4 pelo número antigo (4.3a, 4.3b).
    pos, _ = numerador.numerar(pos, extra_mapa=mapa_secao4, numerar_tabelas=True)

    corpo = "\n\n".join(partes) + "\n\n" + QUEBRA + "\n\n" + pos
    figuras = "## Lista de figuras\n\n" + "\n".join(
        f"- [Figura {n}: {sem_links(leg)}](#{anc})" for n, leg, anc in numerador.figuras
    ) + "\n"
    tabelas = "## Lista de tabelas\n\n" + "\n".join(
        f"- [Tabela {n}: {sem_links(leg)}](#{anc})" for n, leg, anc in numerador.tabelas
    ) + "\n"
    aviso = (
        "<!-- Arquivo gerado por documento-unico/montar.py a partir das seções. "
        "Não edite aqui: edite a seção e rode o script de novo. -->\n\n"
    )
    documento = aviso + pre.strip() + "\n\n" + QUEBRA + "\n\n" + "{SUMARIO}\n" + figuras + "\n" + tabelas + "\n" + corpo
    return documento.replace("{SUMARIO}", sumario(pre + "\n" + corpo))


def gerar_pdf(markdown: str) -> None:
    # Mermaid → imagens do Graphviz (na ordem), links relativos → GitHub.
    svgs = []
    for nome in MERMAID_PARA_DOT:
        destino = PASTA / nome.replace(".dot", ".svg")
        subprocess.run(["dot", "-Tsvg", str(PASTA / nome), "-o", str(destino)], check=True)
        svgs.append(destino.relative_to(ESPEC).as_posix())
    contador = iter(svgs)
    md = re.sub(r"```mermaid\n.*?```", lambda _: f"![]({next(contador)})", markdown, flags=re.S)

    def absoluto(m):
        alvo = m.group(2)
        if alvo.startswith(("http", "#", "mailto:")) or alvo.endswith((".svg", ".png")):
            return m.group(0)
        caminho = (ESPEC / alvo.split("#")[0]).resolve()
        try:
            relativo = caminho.relative_to(ESPEC.parents[2]).as_posix()
        except ValueError:
            return m.group(0)
        frag = "#" + alvo.split("#", 1)[1] if "#" in alvo else ""
        return f"{m.group(1)}({REPO_GITHUB}{relativo}{frag})"

    md = re.sub(r"(?<!!)(\[[^\]]*\])\(((?:[^()\s]|\([^()\s]*\))+)\)", absoluto, md)
    temporario_md = ESPEC / ".documento-unico.tmp.md"
    temporario_html = ESPEC / ".documento-unico.tmp.html"
    temporario_md.write_text(md, encoding="utf-8")
    try:
        subprocess.run(
            [
                "pandoc", str(temporario_md), "-f", "gfm", "-t", "html5", "-s",
                "--metadata", "title=Parte III: Arquitetura e Desenho Detalhado do FeedBerry",
                "--css", str(PASTA / "estilo-pdf.css"), "--embed-resources",
                "--resource-path", str(ESPEC), "-o", str(temporario_html),
            ],
            check=True,
        )
        html = temporario_html.read_text(encoding="utf-8")
        html = re.sub(r'<header id="title-block-header">.*?</header>', "", html, flags=re.S)
        temporario_html.write_text(html, encoding="utf-8")
        subprocess.run(
            [
                "google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu",
                "--no-pdf-header-footer", f"--print-to-pdf={SAIDA_PDF}",
                temporario_html.as_uri(),
            ],
            check=True, capture_output=True,
        )
    finally:
        temporario_md.unlink(missing_ok=True)
        temporario_html.unlink(missing_ok=True)


if __name__ == "__main__":
    documento = montar()
    SAIDA_MD.write_text(documento, encoding="utf-8")
    print(f"{SAIDA_MD.name}: gerado")
    if "--pdf" in sys.argv:
        gerar_pdf(documento)
        print(f"{SAIDA_PDF.name}: gerado")

#!/usr/bin/env python3
"""BRQ Software X-Ray — inventário de arquivos e checagem de cobertura da base.

Somente biblioteca padrão do Python (3.8+).

Uso:
  python inventario.py inventario <raiz-do-projeto> [--base <pasta-da-base>]
  python inventario.py cobertura  <raiz-do-projeto> [--base <pasta-da-base>]

inventario  lista todos os arquivos do projeto, classifica e grava <base>/_apoio/inventario.json
cobertura   confere se cada arquivo de código e cada documento é citado na base e grava <base>/99-cobertura.md
A base padrão é a pasta xray-<nome-do-projeto>, ao lado da raiz do projeto.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

XRAY_VERSAO = "1.0"

IGNORAR_PASTAS = {
    ".git", ".hg", ".svn", ".xray", "node_modules", "bower_components", "jspm_packages", ".venv", "venv",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".tox", ".gradle", ".idea", ".vscode", ".vs",
    ".next", ".nuxt", ".angular", ".terraform", ".serverless", ".dart_tool", "Pods", "DerivedData",
    "dist", "build", "out", "target", "bin", "obj", "coverage", "TestResults",
}

LINGUAGENS = {
    # legadas
    ".cbl": "COBOL", ".cob": "COBOL", ".cpy": "COBOL (copybook)", ".jcl": "JCL", ".prc": "JCL/PL-SQL",
    ".pas": "Delphi/Pascal", ".dpr": "Delphi/Pascal", ".dpk": "Delphi/Pascal", ".dfm": "Delphi (form)",
    ".frm": "VB6", ".bas": "VB6", ".cls": "VB6", ".ctl": "VB6", ".vbp": "VB6 (projeto)",
    ".asp": "ASP clássico", ".asa": "ASP clássico", ".vbs": "VBScript",
    ".pls": "PL/SQL", ".pkb": "PL/SQL", ".pks": "PL/SQL", ".pck": "PL/SQL", ".plb": "PL/SQL",
    ".fnc": "PL/SQL", ".trg": "PL/SQL", ".sql": "SQL", ".ddl": "SQL",
    ".rpg": "RPG", ".rpgle": "RPG", ".sqlrpgle": "RPG", ".dds": "DDS", ".clp": "CL (AS/400)",
    ".prg": "Clipper/xBase", ".ch": "Clipper/xBase", ".4gl": "Informix 4GL", ".p": "Progress", ".w": "Progress",
    ".nsp": "Natural", ".nsn": "Natural", ".fmt": "Oracle Forms (texto)", ".pll": "Oracle Forms",
    ".abap": "ABAP", ".pc": "Pro*C", ".f": "Fortran", ".f90": "Fortran", ".for": "Fortran",
    # atuais
    ".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript", ".jsx": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".java": "Java", ".jsp": "JSP", ".kt": "Kotlin",
    ".scala": "Scala", ".groovy": "Groovy", ".cs": "C#", ".vb": "VB.NET", ".fs": "F#",
    ".aspx": "ASP.NET WebForms", ".ascx": "ASP.NET WebForms", ".asmx": "ASP.NET (SOAP)", ".svc": "WCF",
    ".cshtml": "Razor", ".razor": "Razor", ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".php": "PHP",
    ".swift": "Swift", ".m": "Objective-C", ".c": "C", ".h": "C/C++", ".cpp": "C++", ".cc": "C++",
    ".hpp": "C++", ".dart": "Dart", ".lua": "Lua", ".r": "R", ".pl": "Perl", ".pm": "Perl",
    ".ex": "Elixir", ".exs": "Elixir", ".erl": "Erlang", ".clj": "Clojure", ".hs": "Haskell",
    ".sh": "Shell", ".bash": "Shell", ".ksh": "Shell", ".ps1": "PowerShell", ".psm1": "PowerShell",
    ".bat": "Batch", ".cmd": "Batch", ".vue": "Vue", ".svelte": "Svelte",
    ".html": "HTML", ".htm": "HTML", ".css": "CSS", ".scss": "SCSS", ".less": "LESS",
    ".proto": "Protobuf", ".graphql": "GraphQL", ".gql": "GraphQL", ".tf": "Terraform", ".sol": "Solidity",
}
MARCACAO = {"HTML", "CSS", "SCSS", "LESS"}
DOCUMENTOS = {".md", ".markdown", ".rst", ".adoc", ".txt", ".doc", ".docx", ".odt", ".rtf", ".pdf",
              ".xls", ".xlsx", ".ods", ".ppt", ".pptx", ".odp", ".vsd", ".vsdx", ".drawio", ".puml", ".wsd"}
CONFIGURACAO = {".json", ".yaml", ".yml", ".toml", ".ini", ".xml", ".properties", ".config", ".conf",
                ".cfg", ".env", ".xsd", ".wsdl", ".plist", ".gradle", ".csproj", ".vbproj", ".fsproj",
                ".sln", ".dproj", ".props", ".targets", ".editorconfig"}
DADOS = {".csv", ".tsv", ".dat", ".dbf", ".mdb", ".accdb", ".sqlite", ".db", ".parquet"}
BINARIOS = {".dll", ".exe", ".so", ".dylib", ".jar", ".war", ".ear", ".class", ".ocx", ".bpl", ".dcu",
            ".pyc", ".o", ".obj", ".lib", ".a", ".fmb", ".fmx", ".rdf", ".rep", ".mmb", ".zip", ".rar",
            ".7z", ".gz", ".tar", ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg", ".woff",
            ".woff2", ".ttf", ".eot", ".mp3", ".mp4", ".avi", ".res", ".frx", ".ctx"}
NOMES_CONFIG = {"Dockerfile", "Makefile", "Jenkinsfile", "Procfile", "Gemfile", "Pipfile", ".gitignore",
                ".gitlab-ci.yml", "build.xml", "pom.xml", "web.xml"}
GERADO_RE = re.compile(r"(\.Designer\.(cs|vb)$|\.g\.(cs|i\.cs)$|Reference\.(cs|vb)$|\.generated\.|"
                       r"(^|/)generated(/|$)|\.min\.(js|css)$|(^|/)Migrations/\d+_.*\.Designer\.cs$)", re.I)
TESTE_RE = re.compile(r"(^|/)(tests?|__tests__|spec|specs|e2e|cypress|playwright|testes?)(/|$)"
                      r"|(\.|_|-)(test|spec|tests|teste)\.[a-z]+$|(^|/)test_[^/]+\.py$"
                      r"|Tests?\.(cs|vb|java|kt|scala|pas)$|_test\.go$", re.I)
MANIFESTOS = {"package.json", "pom.xml", "build.gradle", "build.gradle.kts", "requirements.txt", "pyproject.toml",
              "Pipfile", "setup.py", "go.mod", "Cargo.toml", "composer.json", "Gemfile", "packages.config",
              "Directory.Packages.props", "pubspec.yaml", "build.xml", "ivy.xml"}
MAX_LEITURA = 5_000_000


def git(raiz, *args):
    try:
        r = subprocess.run(["git", "-C", str(raiz), *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def classificar(rel, nome, ext, binario):
    if ext in BINARIOS or binario:
        return "binario"
    if ext in LINGUAGENS:
        return "teste" if TESTE_RE.search(rel) else "codigo"
    if ext in DOCUMENTOS:
        return "documento"
    if ext in DADOS:
        return "dados"
    if ext in CONFIGURACAO or nome in NOMES_CONFIG or nome.startswith(".env") or nome.startswith("Dockerfile"):
        return "configuracao"
    return "outro"


def info_git(raiz):
    if git(raiz, "rev-parse", "--is-inside-work-tree") != "true":
        return {"disponivel": False}
    autores = []
    for linha in git(raiz, "shortlog", "-sne", "HEAD").splitlines():
        m = re.match(r"\s*(\d+)\s+(.*)", linha)
        if m:
            autores.append({"autor": re.sub(r"\s*<[^>]*>", "", m.group(2)).strip(), "commits": int(m.group(1))})
    return {
        "disponivel": True,
        "commit": git(raiz, "rev-parse", "HEAD"),
        "branch": git(raiz, "rev-parse", "--abbrev-ref", "HEAD"),
        "remoto": re.sub(r"//[^@/]+@", "//", git(raiz, "config", "--get", "remote.origin.url")),
        "primeiro_commit": (git(raiz, "log", "--reverse", "--format=%cs", "--max-parents=0").splitlines() or [""])[0],
        "ultimo_commit": git(raiz, "log", "-1", "--format=%cs"),
        "total_commits": int(git(raiz, "rev-list", "--count", "HEAD") or 0),
        "autores": autores[:50],
        "total_autores": len(autores),
        "commits_ultimos_12_meses": int(git(raiz, "rev-list", "--count", "--since=12.months", "HEAD") or 0),
        "tags": git(raiz, "tag", "--sort=-creatordate").splitlines()[:20],
    }


def inventario(raiz, base):
    arquivos = []
    for pasta, subpastas, nomes in os.walk(raiz):
        subpastas[:] = sorted(d for d in subpastas if d not in IGNORAR_PASTAS and not d.startswith("xray-"))
        for nome in sorted(nomes):
            p = Path(pasta) / nome
            rel = p.relative_to(raiz).as_posix()
            ext = p.suffix.lower()
            try:
                tamanho = p.stat().st_size
            except OSError:
                continue
            linhas, binario, codificacao = 0, False, ""
            if ext not in BINARIOS and tamanho <= MAX_LEITURA:
                try:
                    dados = p.read_bytes()
                    binario = b"\x00" in dados[:8192]
                    if not binario:
                        try:
                            texto = dados.decode("utf-8")
                            codificacao = "utf-8"
                        except UnicodeDecodeError:
                            texto = dados.decode("latin-1")
                            codificacao = "latin-1/cp1252"
                        linhas = texto.count("\n") + (1 if texto and not texto.endswith("\n") else 0)
                except OSError:
                    pass
            categoria = classificar(rel, nome, ext, binario)
            item = {"caminho": rel, "categoria": categoria, "linguagem": LINGUAGENS.get(ext, ""),
                    "linhas": linhas, "bytes": tamanho}
            if codificacao and codificacao != "utf-8":
                item["codificacao"] = codificacao
            if GERADO_RE.search(rel):
                item["gerado"] = True
            if nome in MANIFESTOS or ext in (".csproj", ".vbproj", ".fsproj", ".dproj", ".vbp"):
                item["manifesto"] = True
            if tamanho > MAX_LEITURA and ext not in BINARIOS:
                item["nao_lido"] = "arquivo maior que 5 MB"
            arquivos.append(item)

    por_categoria = Counter(a["categoria"] for a in arquivos)
    por_linguagem = defaultdict(lambda: {"arquivos": 0, "linhas": 0})
    for a in arquivos:
        if a["linguagem"] and a["categoria"] in ("codigo", "teste"):
            por_linguagem[a["linguagem"]]["arquivos"] += 1
            por_linguagem[a["linguagem"]]["linhas"] += a["linhas"]
    linguagens = sorted(({"linguagem": k, **v} for k, v in por_linguagem.items()), key=lambda x: -x["linhas"])
    principais = [l for l in linguagens if l["linguagem"] not in MARCACAO]
    por_pasta = Counter()
    for a in arquivos:
        if a["categoria"] in ("codigo", "teste"):
            partes = a["caminho"].split("/")
            por_pasta["/".join(partes[:2]) if len(partes) > 2 else (partes[0] if len(partes) > 1 else ".")] += a["linhas"]

    resultado = {
        "xray_versao": XRAY_VERSAO,
        "projeto": raiz.name,
        "raiz": str(raiz),
        "gerado_em": dt.datetime.now().isoformat(timespec="seconds"),
        "git": info_git(raiz),
        "resumo": {
            "arquivos": len(arquivos),
            "por_categoria": dict(por_categoria),
            "linhas_codigo": sum(a["linhas"] for a in arquivos if a["categoria"] == "codigo"),
            "linhas_teste": sum(a["linhas"] for a in arquivos if a["categoria"] == "teste"),
            "linguagem_principal": principais[0]["linguagem"] if principais else "",
            "linguagens": linguagens,
            "pastas_com_mais_codigo": [{"pasta": k, "linhas": v} for k, v in por_pasta.most_common(30)],
            "manifestos": [a["caminho"] for a in arquivos if a.get("manifesto")],
            "documentos": [a["caminho"] for a in arquivos if a["categoria"] == "documento"],
            "binarios": [a["caminho"] for a in arquivos if a["categoria"] == "binario"][:300],
            "gerados": sum(1 for a in arquivos if a.get("gerado")),
            "nao_utf8": sum(1 for a in arquivos if a.get("codificacao")),
            "maiores_arquivos_codigo": [
                {"caminho": a["caminho"], "linhas": a["linhas"]}
                for a in sorted((a for a in arquivos if a["categoria"] == "codigo"), key=lambda a: -a["linhas"])[:20]
            ],
        },
        "arquivos": arquivos,
    }
    (base / "_apoio").mkdir(parents=True, exist_ok=True)
    (base / "_apoio" / "inventario.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=1), encoding="utf-8")

    r, g = resultado["resumo"], resultado["git"]
    print(f"Projeto: {raiz.name}")
    print(f"Arquivos: {r['arquivos']}  " + "  ".join(f"{k}={v}" for k, v in sorted(r["por_categoria"].items())))
    print(f"Linhas de código: {r['linhas_codigo']}  de teste: {r['linhas_teste']}  principal: {r['linguagem_principal'] or 'n/d'}")
    print("Linguagens: " + ", ".join(f"{l['linguagem']} ({l['arquivos']} arq, {l['linhas']} lin)" for l in linguagens[:12]))
    print("Pastas com mais código: " + ", ".join(f"{p['pasta']} ({p['linhas']})" for p in r["pastas_com_mais_codigo"][:10]))
    print(f"Manifestos: {', '.join(r['manifestos']) or 'nenhum'}")
    print(f"Documentos: {len(r['documentos'])}  Binários: {len(r['binarios'])}  Gerados: {r['gerados']}  Não UTF-8: {r['nao_utf8']}")
    if g.get("disponivel"):
        print(f"Git: commit {g['commit'][:10]} ({g['branch']}), {g['total_commits']} commits, {g['total_autores']} autores, "
              f"{g['primeiro_commit']} → {g['ultimo_commit']}, {g['commits_ultimos_12_meses']} commits nos últimos 12 meses")
    else:
        print("Git: histórico não disponível")
    print(f"Inventário gravado em: {base / '_apoio' / 'inventario.json'}")


def cobertura(raiz, base):
    inv_path = base / "_apoio" / "inventario.json"
    if not inv_path.exists():
        sys.exit(f"Inventário não encontrado: {inv_path}. Rode primeiro o modo 'inventario'.")
    inv = json.loads(inv_path.read_text(encoding="utf-8"))
    textos = []
    for md in base.rglob("*.md"):
        if md.name != "99-cobertura.md" and "_apoio" not in md.relative_to(base).parts:
            textos.append(md.read_text(encoding="utf-8", errors="replace"))
    texto = "\n".join(textos).replace("\\", "/")
    if not texto.strip():
        sys.exit("Nenhum arquivo .md encontrado na base. Escreva a base antes de checar a cobertura.")

    alvos = [a for a in inv["arquivos"] if a["categoria"] in ("codigo", "teste", "documento")]
    contagem_nomes = Counter(Path(a["caminho"]).name for a in alvos)
    resultado = {"caminho": [], "nome": [], "pasta": [], "nao": []}
    for a in alvos:
        rel = a["caminho"]
        nome = Path(rel).name
        if rel in texto:
            resultado["caminho"].append(a)
            continue
        if contagem_nomes[nome] == 1 and re.search(r"(?<![\w.-])" + re.escape(nome) + r"(?![\w-])", texto):
            resultado["nome"].append(a)
            continue
        partes = rel.split("/")[:-1]
        coberto_pasta = False
        for i in range(len(partes), 0, -1):
            pasta = "/".join(partes[:i]) + "/"
            # a pasta precisa ser citada sozinha ("src/dto/"), não como parte do caminho de outro arquivo
            if re.search(r"(?<![\w.-])" + re.escape(pasta) + r"(?![\w.-])", texto):
                coberto_pasta = True
                break
        resultado["pasta" if coberto_pasta else "nao"].append(a)

    total = len(alvos)
    cobertos = total - len(resultado["nao"])
    pct = (100.0 * cobertos / total) if total else 100.0
    nao_por_pasta = defaultdict(list)
    for a in resultado["nao"]:
        nao_por_pasta[str(Path(a["caminho"]).parent.as_posix())].append(a)

    g = inv.get("git") or {}
    hoje = dt.date.today().isoformat()
    linhas = [
        "---",
        f'xray_versao: "{XRAY_VERSAO}"',
        f'sistema: "{inv["projeto"]}"',
        'documento: "99-cobertura"',
        'titulo: "Cobertura da análise"',
        f'commit: "{g.get("commit") or "sem-git"}"',
        f'gerado_em: "{hoje}"',
        'fontes: ["inventario"]',
        "ids: []",
        f'confianca: "alta"',
        f'resumo: "Cobertura: {cobertos} de {total} arquivos de código, teste e documentação citados na base ({pct:.1f}%)."',
        "---",
        "",
        f"Cobertura da base X-Ray do sistema **{inv['projeto']}** (gerada automaticamente em {hoje}).",
        "",
        "## Resumo",
        "| Situação | Arquivos |",
        "|---|---:|",
        f"| Citados pelo caminho completo | {len(resultado['caminho'])} |",
        f"| Citados pelo nome do arquivo | {len(resultado['nome'])} |",
        f"| Cobertos pela citação da pasta | {len(resultado['pasta'])} |",
        f"| **Não citados** | **{len(resultado['nao'])}** |",
        f"| **Cobertura** | **{pct:.1f}%** |",
        "",
        "Considera arquivos de código, teste e documentação do `_apoio/inventario.json`. Binários, configuração e dados",
        "não entram no cálculo; os binários estão listados no inventário.",
        "",
        "## Arquivos não citados na base",
    ]
    if resultado["nao"]:
        linhas += ["| Pasta | Arquivos | Linhas |", "|---|---|---:|"]
        for pasta, itens in sorted(nao_por_pasta.items(), key=lambda kv: -sum(a["linhas"] for a in kv[1])):
            nomes = ", ".join(f"`{Path(a['caminho']).name}`" for a in itens[:15])
            if len(itens) > 15:
                nomes += f" … (+{len(itens) - 15})"
            linhas.append(f"| `{pasta}/` | {nomes} | {sum(a['linhas'] for a in itens)} |")
    else:
        linhas.append("Nenhum. Todos os arquivos de código, teste e documentação são citados na base.")
    linhas += ["", "## Lacunas declaradas",
               "<!-- Preencha com LAC-xxx: o que não pôde ser analisado e por quê (binários sem fonte, codificação ilegível,",
               "     arquivos grandes demais, tecnologia não suportada). -->", ""]
    (base / "99-cobertura.md").write_text("\n".join(linhas), encoding="utf-8")

    print(f"Cobertura: {cobertos}/{total} ({pct:.1f}%) — caminho={len(resultado['caminho'])} "
          f"nome={len(resultado['nome'])} pasta={len(resultado['pasta'])} não citados={len(resultado['nao'])}")
    for a in sorted(resultado["nao"], key=lambda a: -a["linhas"])[:40]:
        print(f"  NÃO CITADO: {a['caminho']} ({a['linhas']} linhas)")
    if len(resultado["nao"]) > 40:
        print(f"  … e mais {len(resultado['nao']) - 40} (ver 99-cobertura.md)")
    print(f"Relatório gravado em: {base / '99-cobertura.md'}")


def main():
    ap = argparse.ArgumentParser(description="BRQ Software X-Ray — inventário e cobertura")
    ap.add_argument("modo", choices=["inventario", "cobertura"])
    ap.add_argument("raiz", help="raiz do projeto analisado")
    ap.add_argument("--base", help="pasta da base (padrão: xray-<projeto>, ao lado da raiz)")
    a = ap.parse_args()
    raiz = Path(a.raiz).resolve()
    if not raiz.is_dir():
        sys.exit(f"Pasta não encontrada: {raiz}")
    base = Path(a.base).resolve() if a.base else raiz.parent / f"xray-{raiz.name}"
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    (inventario if a.modo == "inventario" else cobertura)(raiz, base)


if __name__ == "__main__":
    main()

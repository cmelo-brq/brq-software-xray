#!/usr/bin/env python3
"""BRQ Software X-Ray — inventário, evidências e checagem de cobertura da base.

Somente biblioteca padrão do Python (3.8+).

Uso:
  python inventario.py ambiente   <raiz-do-projeto>
  python inventario.py inventario <raiz-do-projeto> [--base <pasta>] [--evidencias completa|referencia]
  python inventario.py evidencia  <raiz-do-projeto> --id EVD-001 --tipo codigo --arquivo <caminho> --linhas 40-58
                                  --comprova "<frase>" [--citado-por SEG-001,RN-003] [--modulo MOD-001]
  python inventario.py evidencia  <raiz-do-projeto> --id EVD-002 --tipo ausencia --busca "<comando>"
                                  --escopo "<pastas>" --resultado "<resultado>" --comprova "<frase>" [...]
  python inventario.py montar-evidencias <raiz-do-projeto> [--base <pasta>]
  python inventario.py cobertura  <raiz-do-projeto> [--base <pasta>]

ambiente           mostra versões de Python e Git e o modo de extração
inventario         lista todos os arquivos do projeto, classifica e grava <base>/_apoio/inventario.json
evidencia          recorta o trecho literal de um arquivo (ou registra uma busca), mascara segredos
                   e grava em <base>/_apoio/evidencias.json
montar-evidencias  gera <base>/15-evidencias.md (dividido por módulo se for grande) a partir do JSON
cobertura          confere arquivos citados, evidências obrigatórias, EVDs inexistentes e trechos
                   que não batem mais com o código; grava <base>/99-cobertura.md
A base padrão é a pasta xray-<nome-do-projeto>, ao lado da raiz do projeto.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

if sys.version_info < (3, 8):
    sys.exit("BRQ Software X-Ray: este script precisa de Python 3.8 ou superior (encontrado "
             + platform.python_version() + "). Instale uma versão atual ou siga no modo alternativo "
             "descrito no SKILL.md (Fase 0).")

XRAY_VERSAO = "1.1"
MAX_LINHAS_EVD = 30
MAX_LINHAS_EVD_ABSOLUTO = 80
LIMITE_ARQUIVO_EVD = 1500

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


def versao_git():
    try:
        r = subprocess.run(["git", "--version"], capture_output=True, text=True, timeout=20)
        return r.stdout.strip().replace("git version ", "") if r.returncode == 0 else ""
    except Exception:
        return ""


def info_ambiente(modo_evidencias="completa"):
    return {
        "python": platform.python_version(),
        "git": versao_git() or "não encontrado",
        "sistema_operacional": f"{platform.system()} {platform.release()}",
        "modo_extracao": "script",
        "modo_evidencias": modo_evidencias,
    }


def ambiente(raiz, base, args):
    a = info_ambiente(args.evidencias or "completa")
    print(f"Python: {a['python']} (ok, 3.8+)")
    print(f"Git: {a['git']}")
    print(f"Sistema operacional: {a['sistema_operacional']}")
    print(f"Modo de extração das evidências: {a['modo_extracao']}")
    if a["git"] == "não encontrado":
        print("AVISO: Git não encontrado — sem histórico, sem hash de commit e sem permalink nas evidências.")


def inventario(raiz, base, args=None):
    modo_evd = (getattr(args, "evidencias", None) or "completa") if args else "completa"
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
        "ambiente": info_ambiente(modo_evd),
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

    r, g, amb = resultado["resumo"], resultado["git"], resultado["ambiente"]
    print(f"Projeto: {raiz.name}")
    print(f"Ambiente: Python {amb['python']}, Git {amb['git']}, extração={amb['modo_extracao']}, "
          f"evidências={amb['modo_evidencias']}")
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


# ---------------------------------------------------------------------------
# Evidências (EVD)
# ---------------------------------------------------------------------------

EXT_CONFIG_SEM_ASPAS = {".ini", ".properties", ".env", ".yml", ".yaml", ".conf", ".cfg", ".config", ".toml"}
CHAVES_SEGREDO = (r"password|passwd|pwd|senha|secret|segredo|token|api[_-]?key|apikey|access[_-]?key|"
                  r"secret[_-]?key|private[_-]?key|client[_-]?secret|credentials?|connection[_-]?string|connstr")
RE_CHAVE_ASPAS = re.compile(r"(?i)((?:" + CHAVES_SEGREDO + r")[\w.-]*[\"']?\s*(?::|=|=>|,)\s*)([\"'])([^\"'\r\n]{4,})\2")
RE_CHAVE_LIVRE = re.compile(r"(?i)^(\s*[\w.-]*(?:" + CHAVES_SEGREDO + r")[\w.-]*\s*[:=]\s*)([^\s#;\"'][^\s#;]{3,})")
RE_ATRIBUTO_XML = re.compile(r"(?i)((?:key|name)\s*=\s*\"[^\"]*(?:" + CHAVES_SEGREDO + r")[^\"]*\"\s+value\s*=\s*\")([^\"]{4,})(\")")
RE_CONN_PWD = re.compile(r"(?i)((?:^|[;\"'])\s*(?:password|pwd)\s*=\s*)([^;\"'\s]{2,})")
RE_URL_CRED = re.compile(r"([a-zA-Z][\w+.-]*://[^:/\s\"'@]+:)([^@/\s\"']{2,})(@)")
RE_TOKENS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),                       # AWS access key
    re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),             # GitHub
    re.compile(r"xox[abprs]-[A-Za-z0-9-]{10,}"),           # Slack
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),                  # Google API key
    re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"),  # JWT
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),                  # chaves no formato sk-...
]
RE_BEARER = re.compile(r"(?i)(bearer\s+)([A-Za-z0-9._~+/-]{12,}=*)")
RE_INICIO_CHAVE = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")
RE_FIM_CHAVE = re.compile(r"-----END [A-Z0-9 ]*PRIVATE KEY-----")

LINGUAGEM_BLOCO = {
    ".java": "java", ".kt": "kotlin", ".scala": "scala", ".groovy": "groovy", ".cs": "csharp", ".vb": "vbnet",
    ".fs": "fsharp", ".py": "python", ".js": "javascript", ".mjs": "javascript", ".cjs": "javascript",
    ".jsx": "jsx", ".ts": "typescript", ".tsx": "tsx", ".go": "go", ".rs": "rust", ".rb": "ruby", ".php": "php",
    ".swift": "swift", ".m": "objectivec", ".c": "c", ".h": "c", ".cpp": "cpp", ".cc": "cpp", ".hpp": "cpp",
    ".dart": "dart", ".sql": "sql", ".ddl": "sql", ".pls": "plsql", ".pkb": "plsql", ".pks": "plsql",
    ".pck": "plsql", ".trg": "plsql", ".fnc": "plsql", ".pas": "pascal", ".dpr": "pascal", ".dfm": "pascal",
    ".cbl": "cobol", ".cob": "cobol", ".cpy": "cobol", ".frm": "vb", ".bas": "vb", ".cls": "vb", ".vbs": "vb",
    ".asp": "asp", ".aspx": "aspx", ".cshtml": "cshtml", ".razor": "razor", ".jsp": "jsp", ".sh": "bash",
    ".bash": "bash", ".ps1": "powershell", ".psm1": "powershell", ".bat": "bat", ".cmd": "bat",
    ".html": "html", ".htm": "html", ".css": "css", ".scss": "scss", ".vue": "vue", ".svelte": "svelte",
    ".xml": "xml", ".config": "xml", ".csproj": "xml", ".json": "json", ".yml": "yaml", ".yaml": "yaml",
    ".toml": "toml", ".ini": "ini", ".properties": "properties", ".env": "dotenv", ".tf": "hcl",
    ".gradle": "groovy", ".proto": "protobuf", ".graphql": "graphql", ".md": "markdown", ".rpgle": "rpgle",
}


def mascarar_valor(v):
    return v[:4] + "****"


def mascarar_linhas(linhas, ext):
    """Mascara segredos conhecidos. Devolve (linhas mascaradas, quantidade de mascaramentos)."""
    saida, total, dentro_chave = [], 0, False
    for linha in linhas:
        if dentro_chave:
            if RE_FIM_CHAVE.search(linha):
                dentro_chave = False
                saida.append(linha)
            else:
                saida.append("****")
                total += 1
            continue
        if RE_INICIO_CHAVE.search(linha):
            dentro_chave = True
            saida.append(linha)
            continue
        n = 0
        linha, k = _sub_contando(RE_CHAVE_ASPAS, linha,
                                 lambda m: m.group(1) + m.group(2) + mascarar_valor(m.group(3)) + m.group(2))
        n += k
        linha, k = _sub_contando(RE_ATRIBUTO_XML, linha, lambda m: m.group(1) + mascarar_valor(m.group(2)) + m.group(3))
        n += k
        if ext in EXT_CONFIG_SEM_ASPAS:
            linha, k = _sub_contando(RE_CHAVE_LIVRE, linha, lambda m: m.group(1) + mascarar_valor(m.group(2)))
            n += k
        linha, k = _sub_contando(RE_CONN_PWD, linha, lambda m: m.group(1) + mascarar_valor(m.group(2)))
        n += k
        linha, k = _sub_contando(RE_URL_CRED, linha, lambda m: m.group(1) + mascarar_valor(m.group(2)) + m.group(3))
        n += k
        linha, k = _sub_contando(RE_BEARER, linha, lambda m: m.group(1) + mascarar_valor(m.group(2)))
        n += k
        for rx in RE_TOKENS:
            linha, k = _sub_contando(rx, linha, lambda m: mascarar_valor(m.group(0)))
            n += k
        total += n
        saida.append(linha)
    return saida, total


def _sub_contando(rx, texto, funcao):
    contador = [0]
    def f(m):
        if "****" in m.group(0):
            return m.group(0)
        contador[0] += 1
        return funcao(m)
    return rx.sub(f, texto), contador[0]


def ler_linhas(caminho):
    dados = caminho.read_bytes()
    try:
        texto = dados.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = dados.decode("latin-1")
    return texto.splitlines()


def hash_trecho(linhas):
    return hashlib.sha256("\n".join(linhas).encode("utf-8")).hexdigest()


def permalink(remoto, commit, rel, ini=None, fim=None):
    if not remoto or not commit:
        return ""
    url = remoto.strip()
    m = re.match(r"^[\w.-]+@([^:]+):(.+)$", url)          # git@host:org/repo.git
    if m:
        url = f"https://{m.group(1)}/{m.group(2)}"
    url = re.sub(r"^ssh://(?:[\w.-]+@)?([^/:]+)(?::\d+)?/", r"https://\1/", url)
    url = re.sub(r"^http://", "https://", url)
    url = re.sub(r"//[^@/]+@", "//", url)
    url = re.sub(r"\.git$", "", url).rstrip("/")
    if not url.startswith("https://"):
        return ""
    caminho = quote(rel)
    host = url.split("/")[2].lower()
    if "dev.azure.com" in host or "visualstudio.com" in host:
        linhas = f"&line={ini}&lineEnd={fim}&lineStartColumn=1&lineEndColumn=1" if ini else ""
        return f"{url}?path=/{caminho}&version=GC{commit}{linhas}"
    if "bitbucket" in host:
        return f"{url}/src/{commit}/{caminho}" + (f"#lines-{ini}:{fim}" if ini else "")
    if "gitlab" in host:
        return f"{url}/-/blob/{commit}/{caminho}" + (f"#L{ini}-{fim}" if ini else "")
    return f"{url}/blob/{commit}/{caminho}" + (f"#L{ini}-L{fim}" if ini else "")


def contexto_projeto(raiz, base):
    """Commit, remoto, nome e modo de evidência, do inventário (ou direto do Git)."""
    inv_path = base / "_apoio" / "inventario.json"
    if inv_path.exists():
        inv = json.loads(inv_path.read_text(encoding="utf-8"))
        g = inv.get("git") or {}
        amb = inv.get("ambiente") or {}
        return {"projeto": inv.get("projeto", raiz.name), "commit": g.get("commit") or "",
                "remoto": g.get("remoto") or "", "modo_evidencias": amb.get("modo_evidencias", "completa")}
    return {"projeto": raiz.name, "commit": git(raiz, "rev-parse", "HEAD"),
            "remoto": re.sub(r"//[^@/]+@", "//", git(raiz, "config", "--get", "remote.origin.url")),
            "modo_evidencias": "completa"}


def carregar_evidencias(base):
    p = base / "_apoio" / "evidencias.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"xray_versao": XRAY_VERSAO, "evidencias": {}}


def salvar_evidencias(base, dados):
    (base / "_apoio").mkdir(parents=True, exist_ok=True)
    (base / "_apoio" / "evidencias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")


def lista_ids(texto):
    return [x.strip() for x in re.split(r"[,;\s]+", texto or "") if x.strip()]


def evidencia(raiz, base, a):
    if not a.id or not re.fullmatch(r"EVD-\d{3,}", a.id):
        sys.exit("Informe --id no formato EVD-001.")
    if not a.tipo:
        sys.exit("Informe --tipo: codigo, configuracao, documento, git ou ausencia.")
    if not a.comprova:
        sys.exit("Informe --comprova: uma frase dizendo o que a evidência prova.")
    ctx = contexto_projeto(raiz, base)
    modo = a.evidencias or ctx["modo_evidencias"]
    dados = carregar_evidencias(base)
    anterior = dados["evidencias"].get(a.id, {})
    citado = list(dict.fromkeys(anterior.get("citado_por", []) + lista_ids(a.citado_por)))
    evd = {"id": a.id, "tipo": a.tipo, "comprova": a.comprova, "citado_por": citado,
           "modulo": a.modulo or anterior.get("modulo", ""), "commit": ctx["commit"] or "sem-git",
           "extraido_por": "script", "modo": modo,
           "registrado_em": dt.datetime.now().isoformat(timespec="seconds")}
    avisos = []

    if a.tipo in ("ausencia", "git"):
        if not a.busca or not a.resultado:
            sys.exit(f"Evidência do tipo {a.tipo}: informe --busca e --resultado (e --escopo, para ausência).")
        evd.update({"busca": a.busca, "escopo": a.escopo or "", "resultado": a.resultado})
    elif a.tipo == "documento" and a.citacao is not None:
        if not a.arquivo:
            sys.exit("Informe --arquivo do documento.")
        evd.update({"arquivo": a.arquivo.replace("\\", "/"), "local": a.local or "", "citacao": a.citacao,
                    "link": permalink(ctx["remoto"], ctx["commit"], a.arquivo.replace("\\", "/"))})
    else:
        if a.tipo not in ("codigo", "configuracao", "documento"):
            sys.exit("Tipo inválido. Use codigo, configuracao, documento, git ou ausencia.")
        if not a.arquivo or not a.linhas:
            sys.exit("Informe --arquivo (relativo à raiz) e --linhas (ex.: 40-58).")
        rel = a.arquivo.replace("\\", "/").lstrip("./") if not a.arquivo.startswith("../") else a.arquivo
        caminho = (raiz / rel).resolve()
        try:
            caminho.relative_to(raiz)
        except ValueError:
            sys.exit(f"O arquivo precisa estar dentro do projeto: {a.arquivo}")
        if not caminho.is_file():
            sys.exit(f"Arquivo não encontrado: {rel}")
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", a.linhas.strip())
        if not m:
            sys.exit("--linhas deve ser N ou INICIO-FIM (ex.: 40-58).")
        ini, fim = int(m.group(1)), int(m.group(2) or m.group(1))
        todas = ler_linhas(caminho)
        if ini < 1 or fim < ini or fim > len(todas):
            sys.exit(f"Intervalo {ini}-{fim} fora do arquivo ({len(todas)} linhas).")
        qtd = fim - ini + 1
        if qtd > MAX_LINHAS_EVD_ABSOLUTO and not a.forcar:
            sys.exit(f"Trecho de {qtd} linhas. Recorte as linhas decisivas (até {MAX_LINHAS_EVD}) "
                     f"ou use --forcar.")
        if qtd > MAX_LINHAS_EVD:
            avisos.append(f"trecho com {qtd} linhas (recomendado: até {MAX_LINHAS_EVD})")
        originais = todas[ini - 1:fim]
        mascaradas, n_masc = mascarar_linhas(originais, caminho.suffix.lower())
        if n_masc:
            avisos.append(f"{n_masc} valor(es) mascarado(s) — confira o trecho")
        if git(raiz, "status", "--porcelain", "--", rel):
            avisos.append("o arquivo tem alterações não commitadas: o trecho pode não corresponder ao commit")
            evd["alterado_desde_commit"] = True
        nome = caminho.name
        evd.update({"arquivo": rel, "inicio": ini, "fim": fim, "hash": hash_trecho(originais),
                    "linguagem": LINGUAGEM_BLOCO.get(caminho.suffix.lower(),
                                                     "dockerfile" if nome.startswith("Dockerfile") else "text"),
                    "link": permalink(ctx["remoto"], ctx["commit"], rel, ini, fim),
                    "mascaramentos": n_masc})
        if modo != "referencia":
            evd["trecho"] = mascaradas

    dados["xray_versao"] = XRAY_VERSAO
    dados["evidencias"][a.id] = evd
    salvar_evidencias(base, dados)
    onde = (f"{evd['arquivo']}:{evd['inicio']}-{evd['fim']}" if "inicio" in evd
            else evd.get("arquivo") or evd.get("busca", ""))
    print(f"{a.id} {'atualizada' if anterior else 'registrada'} ({a.tipo}) — {onde}"
          + (f" — citada por {', '.join(citado)}" if citado else ""))
    for av in avisos:
        print(f"  AVISO: {av}")


def _cerca(linhas):
    maior = max((len(x) for l in linhas for x in re.findall(r"`+", l)), default=0)
    return "`" * max(3, maior + 1)


def _ordem_id(i):
    return int(re.sub(r"\D", "", i) or 0)


def _render_evd(e):
    onde = (f"`{e['arquivo']}:{e['inicio']}-{e['fim']}`" if "inicio" in e
            else (f"`{e['arquivo']}`" + (f" — {e['local']}" if e.get("local") else "")) if e.get("arquivo") else "—")
    titulo = e["comprova"].rstrip(".")
    if len(titulo) > 90:
        titulo = titulo[:87].rstrip() + "…"
    out = [f"## {e['id']} {titulo}", f"- **Tipo:** {e['tipo']}"]
    if e["tipo"] in ("ausencia", "git"):
        out += [f"- **Busca:** `{e['busca']}`"]
        if e.get("escopo"):
            out += [f"- **Escopo:** {e['escopo']}"]
        out += [f"- **Resultado:** {e['resultado']}"]
    else:
        out += [f"- **Onde:** {onde}"]
    out += [f"- **Commit:** `{e['commit']}`"]
    if e.get("link"):
        out += [f"- **Link:** {e['link']}"]
    out += [f"- **Comprova:** {e['comprova']}",
            f"- **Citado por:** {', '.join(e['citado_por']) or '—'}",
            f"- **Módulo:** {e.get('modulo') or '—'}",
            f"- **Extraído por:** {e.get('extraido_por', 'script')}"]
    if e.get("hash"):
        out += [f"- **Hash do trecho (sha256):** `{e['hash'][:16]}`"]
    if e.get("alterado_desde_commit"):
        out += ["- **Atenção:** o arquivo tinha alterações não commitadas no momento da extração."]
    if e.get("mascaramentos"):
        out += [f"- **Segredos mascarados no trecho:** {e['mascaramentos']}"]
    if e.get("citacao"):
        out += ["", "> " + e["citacao"].replace("\n", "\n> ")]
    elif e.get("trecho"):
        larg = len(str(e["fim"]))
        cerca = _cerca(e["trecho"])
        out += ["", f"{cerca}{e.get('linguagem', 'text')}"]
        out += [f"{str(n).rjust(larg)}  {l}" for n, l in zip(range(e["inicio"], e["fim"] + 1), e["trecho"])]
        out += [cerca]
    elif "inicio" in e:
        out += ["", "_Modo de evidência `referencia`: trecho não incluído por confidencialidade._"]
    return out + [""]


def _frontmatter(ctx, documento, titulo, ids, resumo):
    return ["---", f'xray_versao: "{XRAY_VERSAO}"', f'sistema: "{ctx["projeto"]}"', f'documento: "{documento}"',
            f'titulo: "{titulo}"', f'commit: "{ctx["commit"] or "sem-git"}"',
            f'gerado_em: "{dt.date.today().isoformat()}"', 'fontes: ["codigo", "documentos", "git"]',
            "ids: [" + ", ".join(f'"{i}"' for i in ids) + "]", 'confianca: "alta"', f'resumo: "{resumo}"', "---",
            "<!-- gerado por inventario.py montar-evidencias: não edite à mão -->", ""]


def montar_evidencias(raiz, base, args=None):
    dados = carregar_evidencias(base)
    evds = sorted(dados["evidencias"].values(), key=lambda e: _ordem_id(e["id"]))
    if not evds:
        sys.exit("Nenhuma evidência em _apoio/evidencias.json. Registre com o comando 'evidencia'.")
    ctx = contexto_projeto(raiz, base)
    for antigo in base.glob("15-evidencias-*.md"):
        if "gerado por inventario.py" in antigo.read_text(encoding="utf-8", errors="replace")[:2000]:
            antigo.unlink()
    blocos = {e["id"]: _render_evd(e) for e in evds}
    total_linhas = sum(len(b) for b in blocos.values())
    dividir = total_linhas > LIMITE_ARQUIVO_EVD
    arquivo_de = {}
    if dividir:
        grupos = defaultdict(list)
        for e in evds:
            grupos[e.get("modulo") or "geral"].append(e)
        for mod, itens in sorted(grupos.items()):
            nome = f"15-evidencias-{mod}"
            for e in itens:
                arquivo_de[e["id"]] = nome + ".md"
            linhas = _frontmatter(ctx, nome, f"Evidências — {mod}", [e["id"] for e in itens],
                                  f"Evidências (trechos literais) do {'módulo ' + mod if mod != 'geral' else 'sistema, sem módulo específico'}.")
            linhas += [f"Evidências do {'módulo **' + mod + '**' if mod != 'geral' else 'sistema (sem módulo específico)'} "
                       f"da base X-Ray do sistema **{ctx['projeto']}**, commit `{(ctx['commit'] or 'sem-git')[:10]}`. "
                       f"Índice completo em `15-evidencias.md`.", ""]
            for e in itens:
                linhas += blocos[e["id"]]
            (base / f"{nome}.md").write_text("\n".join(linhas), encoding="utf-8")

    modo = ctx["modo_evidencias"]
    linhas = _frontmatter(ctx, "15-evidencias", "Evidências", [e["id"] for e in evds],
                          f"Catálogo de {len(evds)} evidências (EVD) que comprovam as afirmações da base.")
    linhas += [f"Evidências da base X-Ray do sistema **{ctx['projeto']}**, analisado no commit "
               f"`{(ctx['commit'] or 'sem-git')[:10]}`. Modo de evidência: `{modo}`. Extraídas por: `script`.", "",
               "Cada evidência traz o trecho literal (com os números de linha originais), o arquivo, o commit e, quando",
               "há repositório remoto, o link para as linhas. Segredos aparecem mascarados (`abcd****`).", "",
               "## Índice",
               "| ID | Tipo | Onde | Comprova | Citado por | Módulo |" + (" Arquivo |" if dividir else ""),
               "|---|---|---|---|---|---|" + ("---|" if dividir else "")]
    for e in evds:
        onde = (f"`{e['arquivo']}:{e['inicio']}-{e['fim']}`" if "inicio" in e
                else f"`{e['arquivo']}`" if e.get("arquivo") else f"busca: `{e.get('busca', '')}`")
        comprova = e["comprova"].replace("|", "\\|")
        linhas.append(f"| {e['id']} | {e['tipo']} | {onde.replace('|', '¦')} | {comprova} | "
                      f"{', '.join(e['citado_por']) or '—'} | {e.get('modulo') or '—'} |"
                      + (f" `{arquivo_de[e['id']]}` |" if dividir else ""))
    linhas.append("")
    if not dividir:
        for e in evds:
            linhas += blocos[e["id"]]
    (base / "15-evidencias.md").write_text("\n".join(linhas), encoding="utf-8")
    partes = sorted(set(arquivo_de.values()))
    print(f"15-evidencias.md gerado com {len(evds)} evidências"
          + (f"; dividido em {len(partes)} arquivo(s): {', '.join(partes)}" if dividir else "."))


# ---------------------------------------------------------------------------
# Checagem das evidências (usada pela cobertura)
# ---------------------------------------------------------------------------

DONO_PREFIXO = {"SEG": "08", "CTL": "08", "QLD": "09", "DIV": "14", "RN": "06", "ENT": "04",
                "API": "05", "INT": "05", "JOB": "07"}
OBRIGATORIOS = {"SEG", "CTL", "QLD", "DIV"}
RE_ITEM_TITULO = re.compile(r"^(#{2,4})\s+\[?((?:" + "|".join(DONO_PREFIXO) + r")-\d{3,})\b")
RE_ITEM_TABELA = re.compile(r"^\|\s*((?:" + "|".join(DONO_PREFIXO) + r")-\d{3,})\s*\|")
RE_EVD = re.compile(r"\bEVD-\d{3,}\b")


def checar_evidencias(raiz, base):
    dados = carregar_evidencias(base)
    catalogo = dict(dados["evidencias"])
    manuais = set()
    for md in base.glob("15-evidencias*.md"):
        for linha in md.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^##\s+(EVD-\d{3,})\b", linha)
            if m:
                manuais.add(m.group(1))
    existentes = set(catalogo) | manuais

    itens = defaultdict(lambda: {"evd": False, "arquivo": ""})
    citados = set()
    for md in sorted(base.rglob("*.md")):
        rel = md.relative_to(base)
        if "_apoio" in rel.parts or md.name.startswith("15-evidencias") or md.name == "99-cobertura.md":
            continue
        linhas = md.read_text(encoding="utf-8", errors="replace").splitlines()
        citados.update(RE_EVD.findall("\n".join(linhas)))
        i = 0
        while i < len(linhas):
            linha = linhas[i]
            mt, mr = RE_ITEM_TITULO.match(linha), RE_ITEM_TABELA.match(linha)
            if mt and md.name.startswith(DONO_PREFIXO[mt.group(2).split("-")[0]]):
                nivel, ident = len(mt.group(1)), mt.group(2)
                j = i + 1
                while j < len(linhas):
                    h = re.match(r"^(#{1,6})\s", linhas[j])
                    if h and len(h.group(1)) <= nivel:
                        break
                    j += 1
                secao = "\n".join(linhas[i:j])
                itens[ident]["arquivo"] = str(rel.as_posix())
                itens[ident]["evd"] |= bool(RE_EVD.search(secao))
            elif mr and md.name.startswith(DONO_PREFIXO[mr.group(1).split("-")[0]]):
                ident = mr.group(1)
                itens[ident]["arquivo"] = itens[ident]["arquivo"] or str(rel.as_posix())
                itens[ident]["evd"] |= bool(RE_EVD.search(linha))
            i += 1
    for e in catalogo.values():
        for ident in e.get("citado_por", []):
            if ident in itens:
                itens[ident]["evd"] = True

    sem_obrig = sorted((k for k, v in itens.items() if not v["evd"] and k.split("-")[0] in OBRIGATORIOS),
                       key=lambda k: (k.split("-")[0], _ordem_id(k)))
    sem_recom = sorted((k for k, v in itens.items() if not v["evd"] and k.split("-")[0] not in OBRIGATORIOS),
                       key=lambda k: (k.split("-")[0], _ordem_id(k)))
    inexistentes = sorted(citados - existentes, key=_ordem_id)
    orfas = sorted(existentes - citados - {i for e in catalogo.values() if e.get("citado_por") for i in [e["id"]]},
                   key=_ordem_id)

    divergentes = []
    for e in catalogo.values():
        if "inicio" not in e or not e.get("hash"):
            continue
        caminho = raiz / e["arquivo"]
        if not caminho.is_file():
            divergentes.append((e["id"], "arquivo não existe mais"))
            continue
        todas = ler_linhas(caminho)
        if e["fim"] > len(todas) or hash_trecho(todas[e["inicio"] - 1:e["fim"]]) != e["hash"]:
            divergentes.append((e["id"], "o trecho não bate mais com o arquivo"))
    divergentes.sort(key=lambda x: _ordem_id(x[0]))
    por_tipo = Counter(e["tipo"] for e in catalogo.values())
    return {"total": len(existentes), "catalogo": len(catalogo), "manuais": len(manuais - set(catalogo)),
            "por_tipo": por_tipo, "itens": itens, "sem_obrig": sem_obrig, "sem_recom": sem_recom,
            "inexistentes": inexistentes, "orfas": orfas, "divergentes": divergentes}


def lacunas_existentes(base):
    p = base / "99-cobertura.md"
    if not p.exists():
        return ""
    t = p.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"^## Lacunas declaradas\s*\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    if not m:
        return ""
    corpo = re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip()
    return corpo



def cobertura(raiz, base, args=None):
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
    ev = checar_evidencias(raiz, base)
    amb = inv.get("ambiente") or {}
    linhas += ["", "## Ambiente da análise",
               "| Item | Valor |", "|---|---|",
               f"| Python | {amb.get('python', 'n/d')} |",
               f"| Git | {amb.get('git', 'n/d')} |",
               f"| Sistema operacional | {amb.get('sistema_operacional', 'n/d')} |",
               f"| Modo de extração das evidências | {amb.get('modo_extracao', 'script')} |",
               f"| Modo de evidência | {amb.get('modo_evidencias', 'completa')} |"]
    linhas += ["", "## Evidências",
               "| Situação | Quantidade |", "|---|---:|",
               f"| Evidências no catálogo (EVD) | {ev['total']} |"]
    for tipo, qtd in sorted(ev["por_tipo"].items()):
        linhas.append(f"| — do tipo `{tipo}` | {qtd} |")
    if ev["manuais"]:
        linhas.append(f"| — escritas à mão em 15-evidencias (fora do JSON) | {ev['manuais']} |")
    linhas += [f"| **Itens obrigatórios sem evidência** (SEG, CTL, QLD, DIV) | **{len(ev['sem_obrig'])}** |",
               f"| Itens a verificar sem evidência (RN, ENT, API, INT, JOB) | {len(ev['sem_recom'])} |",
               f"| **EVD citado que não existe** | **{len(ev['inexistentes'])}** |",
               f"| **Trecho que não bate mais com o código** | **{len(ev['divergentes'])}** |",
               f"| EVD sem nenhuma citação | {len(ev['orfas'])} |", ""]
    if ev["sem_obrig"]:
        linhas += ["### Itens obrigatórios sem evidência", "| Item | Arquivo |", "|---|---|"]
        linhas += [f"| {k} | `{ev['itens'][k]['arquivo']}` |" for k in ev["sem_obrig"]]
        linhas.append("")
    if ev["sem_recom"]:
        linhas += ["### Itens a verificar sem evidência",
                   "Obrigatório para RN de criticidade alta/média, ENT centrais, toda API, INT e JOB (contrato, regra 4.11.3).",
                   "", ", ".join(ev["sem_recom"]), ""]
    if ev["inexistentes"]:
        linhas += ["### EVD citados que não existem no catálogo", ", ".join(ev["inexistentes"]), ""]
    if ev["divergentes"]:
        linhas += ["### Trechos que não batem mais com o código", "| EVD | Problema |", "|---|---|"]
        linhas += [f"| {i} | {motivo} |" for i, motivo in ev["divergentes"]]
        linhas.append("")
    if ev["orfas"]:
        linhas += ["### Evidências sem citação", ", ".join(ev["orfas"]), ""]

    lacunas = lacunas_existentes(base)
    linhas += ["## Lacunas declaradas"]
    linhas += [lacunas] if lacunas else [
        "<!-- Preencha com LAC-xxx: o que não pôde ser analisado e por quê (binários sem fonte, codificação ilegível,",
        "     arquivos grandes demais, tecnologia não suportada). Este conteúdo é preservado quando a cobertura roda de novo. -->"]
    linhas.append("")
    (base / "99-cobertura.md").write_text("\n".join(linhas), encoding="utf-8")

    print(f"Cobertura: {cobertos}/{total} ({pct:.1f}%) — caminho={len(resultado['caminho'])} "
          f"nome={len(resultado['nome'])} pasta={len(resultado['pasta'])} não citados={len(resultado['nao'])}")
    for a in sorted(resultado["nao"], key=lambda a: -a["linhas"])[:40]:
        print(f"  NÃO CITADO: {a['caminho']} ({a['linhas']} linhas)")
    if len(resultado["nao"]) > 40:
        print(f"  … e mais {len(resultado['nao']) - 40} (ver 99-cobertura.md)")
    print(f"Evidências: {ev['total']} EVD — obrigatórios sem EVD={len(ev['sem_obrig'])} "
          f"a verificar={len(ev['sem_recom'])} inexistentes={len(ev['inexistentes'])} "
          f"divergentes={len(ev['divergentes'])} sem citação={len(ev['orfas'])}")
    for k in ev["sem_obrig"][:40]:
        print(f"  SEM EVIDÊNCIA: {k} ({ev['itens'][k]['arquivo']})")
    for k in ev["inexistentes"][:20]:
        print(f"  EVD INEXISTENTE: {k}")
    for k, motivo in ev["divergentes"][:20]:
        print(f"  EVD DIVERGENTE: {k} — {motivo}")
    print(f"Relatório gravado em: {base / '99-cobertura.md'}")


def main():
    ap = argparse.ArgumentParser(description="BRQ Software X-Ray — inventário, evidências e cobertura")
    ap.add_argument("modo", choices=["ambiente", "inventario", "evidencia", "montar-evidencias", "cobertura"])
    ap.add_argument("raiz", help="raiz do projeto analisado")
    ap.add_argument("--base", help="pasta da base (padrão: xray-<projeto>, ao lado da raiz)")
    ap.add_argument("--evidencias", choices=["completa", "referencia"],
                    help="modo de evidência: completa (com trecho, padrão) ou referencia (sem trecho)")
    g = ap.add_argument_group("evidencia")
    g.add_argument("--id", help="ID da evidência, ex.: EVD-017")
    g.add_argument("--tipo", choices=["codigo", "configuracao", "documento", "git", "ausencia"])
    g.add_argument("--arquivo", help="caminho relativo à raiz do projeto")
    g.add_argument("--linhas", help="N ou INICIO-FIM")
    g.add_argument("--comprova", help="uma frase: o que a evidência prova")
    g.add_argument("--citado-por", dest="citado_por", help="IDs que usam a evidência, separados por vírgula")
    g.add_argument("--modulo", help="MOD-xxx a que a evidência pertence")
    g.add_argument("--busca", help="ausencia/git: comando ou padrão usado")
    g.add_argument("--escopo", help="ausencia: pastas e tipos de arquivo pesquisados")
    g.add_argument("--resultado", help="ausencia/git: o que a busca devolveu")
    g.add_argument("--local", help="documento binário: página, seção")
    g.add_argument("--citacao", help="documento binário: texto exato citado")
    g.add_argument("--forcar", action="store_true", help=f"aceita trecho com mais de {MAX_LINHAS_EVD_ABSOLUTO} linhas")
    a = ap.parse_args()
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    raiz = Path(a.raiz).resolve()
    if not raiz.is_dir():
        sys.exit(f"Pasta não encontrada: {raiz}")
    base = Path(a.base).resolve() if a.base else raiz.parent / f"xray-{raiz.name}"
    {"ambiente": ambiente, "inventario": inventario, "evidencia": evidencia,
     "montar-evidencias": montar_evidencias, "cobertura": cobertura}[a.modo](raiz, base, a)


if __name__ == "__main__":
    main()

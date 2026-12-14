---
name: brq-software-xray
description: BRQ Software X-Ray. Lê todo o código-fonte de qualquer sistema (pasta local ou repositório Git), moderno ou legado, em qualquer linguagem, e os documentos dentro dele, e gera uma base de conhecimento completa em Markdown estruturado (pasta xray-<projeto>), com evidência de código (trecho literal, arquivo, linhas e commit) para cada afirmação. A base cobre domínio, arquitetura, módulos, dados, interfaces, regras de negócio em pseudocódigo, fluxos, segurança (controles e vulnerabilidades), qualidade, testes, infraestrutura, dependências, licenças, histórico e pessoas, e permite responder qualquer pergunta técnica e gerar relatórios de segurança e arquitetura sem acesso ao código. Use para auditoria técnica e due diligence de software, ou quando o usuário pedir para "avaliar", "analisar", "mapear", "fazer o raio-x", "fazer uma avaliação completa" ou "gerar a base de conhecimento" de um código ou repositório. Also triggers on "software x-ray", "code audit", "codebase knowledge base".
---

# BRQ Software X-Ray

Gera a **base de conhecimento** de qualquer sistema (moderno ou legado, de qualquer linguagem ou arquitetura)
a partir do seu código e dos documentos dentro do repositório.

**Para que serve:** a base é consultada depois por outras skills ou por um chat do Claude, que **não terão
acesso ao código**. Tudo o que for preciso para responder perguntas sobre o sistema (maturidade, arquitetura,
qualidade, segurança, integração, custo de assimilação…) e para **gerar relatórios de segurança da informação,
arquitetura e due diligence com evidência** tem que estar na base — inclusive o trecho de código que prova
cada afirmação.

**O que esta skill NÃO faz:** relatórios, pareceres, recomendações de compra ou planos de migração. Ela só
registra fatos, com evidência. Quem consulta a base tira as conclusões.

Antes de começar, leia `references/estrutura-da-base.md`: é o contrato da base (versão 1.1). Siga-o à risca,
em especial a regra 4.11 (evidências).

Arquivos de apoio (caminhos relativos à pasta desta skill):
- `references/estrutura-da-base.md` — arquivos, frontmatter, IDs, regras de escrita e evidências (**obrigatório**)
- `references/modelos/` — modelo de cada arquivo da base, incluindo `15-evidencias.md`
- `references/perguntas-auditoria.md` — perguntas que a base precisa permitir responder
- `references/guia-tecnologias.md` — onde procurar entradas, dados, regras e configuração em cada tecnologia, das atuais (Node, Python, Java/Spring, .NET, Go, front-ends, mobile, nuvem) às legadas (COBOL, Delphi, VB6, PL/SQL…)
- `scripts/inventario.py` — inventário, extração de evidências e checagem de cobertura (Python 3.8+, só biblioteca padrão)

Nos comandos abaixo, `python` é o comando encontrado na Fase 0 (`python`, `python3` ou `py`).

---

## Fase 0 — Ambiente e código

### 0.1 Verificar o ambiente (antes de tudo)
Rode e anote o resultado:
```
python --version      (se falhar: python3 --version; no Windows também: py --version)
git --version
```

- **Python 3.8 ou superior encontrado** → modo de extração `script`. Siga normalmente.
- **Python ausente ou anterior a 3.8** → **avise o usuário antes de começar**, numa mensagem curta:
  - o que foi encontrado ("Python não encontrado" ou "Python 3.6 encontrado; a skill precisa de 3.8+");
  - o que fica pior sem ele: os trechos de evidência deixam de ser recortados e conferidos por script, e o
    inventário e a cobertura passam a ser feitos manualmente (mais lentos e menos exatos);
  - como instalar: Windows `winget install Python.Python.3.12` (ou python.org — marcar "Add to PATH");
    macOS `brew install python`; Linux pelo gerenciador de pacotes (`apt install python3`, `dnf install python3`);
  - a pergunta: instalar agora e continuar depois, ou seguir no modo alternativo.
  Se o usuário não responder ou pedir para seguir: modo `git` (se houver Git) ou `leitura-manual`.
- **Git ausente** → avise da mesma forma: sem Git não há histórico (arquivo 13), hash de commit nem permalink
  nas evidências. Instalação: Windows `winget install Git.Git`; macOS `xcode-select --install` ou `brew install git`;
  Linux `apt install git`. Pode seguir sem ele; o commit fica `sem-git`.
- **Modo de evidência:** `completa` (padrão — trecho literal em cada EVD). Use `referencia` só se o usuário
  disser que o código do cliente não pode sair do ambiente (o EVD guarda local, commit, link e hash, sem o trecho).

Registre o ambiente (versões, modo de extração, modo de evidência) — ele vai para `01-visao-geral.md` e
`99-cobertura.md` (contrato, seção 5).

### 0.2 Obter o código
- **Pasta local:** use como está. **Não altere nenhum arquivo do projeto**; só crie a pasta da base.
- **URL Git:** `git clone <url> <destino>` (histórico completo, se possível, para a Fase 4). Sem destino
  informado, use `~/xray-workspace/<nome-do-repo>` e avise o usuário. Nunca coloque credenciais na URL.
- Pasta da base: `xray-<nome-do-projeto>`, **ao lado** da pasta do projeto (ex.: `~/xray-workspace/xray-px-operations/`
  junto de `~/xray-workspace/px-operations/`). Outro local só se o usuário indicar, sempre com esse nome.
- Se já existir uma base de outro commit, avise e pergunte se deve refazer do zero ou atualizar.

## Fase 1 — Inventário

**Com Python:**
```
python "<pasta-da-skill>/scripts/inventario.py" inventario "<raiz>" [--evidencias referencia]
```
Lê-se o resumo impresso: ambiente, tamanho, linguagens, pastas principais, manifestos, documentos, binários,
arquivos não UTF-8 e dados do Git. O inventário completo fica em `xray-<projeto>/_apoio/inventario.json`.

**Sem Python:** liste os arquivos com `git ls-files` (ou com as ferramentas de busca do Claude, ignorando
`node_modules`, `bin`, `obj`, `target`, `dist` e semelhantes), conte arquivos por extensão e anote o mesmo
resumo à mão.

Com isso, **planeje a análise**: liste os módulos prováveis (pelas pastas e projetos) e as tecnologias.
Para cada tecnologia encontrada, abra a seção correspondente de `references/guia-tecnologias.md`.

## Fase 2 — Documentos

Leia todos os documentos do inventário (README, docs, manuais, especificações, diagramas, comentários de
cabeçalho). Para cada um, anote o que afirma: isso será confrontado com o código. Documentos binários
(Word, PDF, Excel) devem ser lidos se houver ferramenta disponível; senão, registre a lacuna.

## Fase 3 — Mapa do sistema

1. Pontos de entrada, configuração e build.
2. Módulos e suas fronteiras; dependências entre módulos.
3. Camadas, estilo de arquitetura e forma de comunicação.

**Projeto grande** (mais de ~300 arquivos de código ou vários sistemas): depois do mapa, divida por módulo
e use subagentes em paralelo (quando disponíveis), um por módulo. Dê a cada um: o caminho do módulo,
o contrato (`references/estrutura-da-base.md`), o modelo `references/modelos/MOD-modelo.md`, o modo de
extração e de evidência da Fase 0, e a faixa de IDs que pode usar (ex.: MOD-003 usa RN-300 a RN-399 e
EVD-300 a EVD-399). Cada subagente devolve o arquivo do módulo pronto, as evidências extraídas (pelo script,
no mesmo `_apoio/evidencias.json`) e a lista de regras, entidades, APIs, controles e achados com seus EVDs.
Você consolida os arquivos transversais.

## Fase 4 — Análise em profundidade

Para cada módulo, **leia o código de verdade**. Não deduza pelo nome dos arquivos. Levante:

- **Componentes:** comportamento, entradas, saídas, efeitos colaterais, erros tratados, quem chama.
- **Regras de negócio:** cada uma com ID, evidência e **pseudocódigo fiel** (ver regra 4.4 do contrato).
  Procure também em telas, procedures, triggers, configuração e tabelas de parâmetro.
- **Dados:** entidades, campos, relacionamentos, quem lê e quem grava, lógica no banco, dados pessoais.
- **Interfaces:** o que o sistema expõe e o que consome; protocolos; autenticação; tratamento de falha.
- **Fluxos:** jornadas ponta a ponta, estados das entidades, processos automáticos, recuperação de erro.
- **Segurança — controles (CTL):** o que o sistema faz para se proteger: autenticação, autorização, hash de
  senha, criptografia, validação de entrada, CORS, headers, sessão, logs de auditoria, mascaramento de dados.
- **Segurança — achados (SEG):** injeção, falta de autenticação/autorização, segredos, criptografia fraca,
  configuração insegura, dados pessoais em log. Confirme cada indício no código; descarte os falsos positivos.
  Para cada vulnerabilidade, rastreie o **caminho da entrada até o ponto vulnerável** e registre os dois trechos.
- **Qualidade:** tamanho e complexidade, duplicação, código morto, acoplamento, padrões, débito técnico.
- **Testes:** o que existe, o que cobre, como roda, regras críticas sem teste.
- **Infra e operação:** build, implantação, ambientes, parâmetros, CI/CD, logs e monitoramento.
- **Dependências e licenças:** versões, situação de suporte, licença, componentes sem origem clara.
- **Histórico (Git):** linha do tempo, autores, concentração de conhecimento por módulo, áreas que mais mudam.
  Comandos úteis: `git shortlog -sn`, `git log --format='%cs %an' -- <pasta>`, `git log --name-only`.
- **Divergências:** onde o código contradiz os documentos da Fase 2.

Profundidade conforme a importância (regra 4.5 do contrato): o núcleo do negócio em detalhe, o código
repetitivo só listado.

### 4.1 Registrar as evidências enquanto analisa
Ao confirmar um fato que a regra 4.11.3 do contrato exige comprovar, **extraia a evidência na hora**,
sem digitar o código de cabeça:

**Com Python (modo `script`):**
```
python "<pasta-da-skill>/scripts/inventario.py" evidencia "<raiz>" --id EVD-017 --tipo codigo \
  --arquivo src/api/LoginController.java --linhas 40-58 \
  --comprova "Parâmetro 'user' concatenado na consulta SQL sem parametrização" \
  --citado-por SEG-004 --modulo MOD-002
```
- Tipos: `codigo`, `configuracao`, `documento`, `git`, `ausencia`.
- Ausência: `--tipo ausencia --busca "<comando ou padrão>" --escopo "<pastas e tipos>" --resultado "<ex.: 0 ocorrências em 412 arquivos>"`
  (faça a busca de verdade antes, com grep/Select-String/ferramenta de busca, e registre o que ela devolveu).
- Documento binário (PDF, Word): `--tipo documento --arquivo docs/Especificacao.pdf --local "pág. 12, §3.2" --citacao "<texto exato>"`.
- Git: `--tipo git --busca "git log --format='%cs %an' -- src/faturamento" --resultado "<resumo da saída>"`.
- Para acrescentar um ID a uma evidência que já existe: `--citado-por` com o novo ID e o mesmo `--id`
  (os IDs são somados; o trecho é extraído de novo).
- O script mascara segredos conhecidos e avisa quando um trecho passa de 30 linhas.

**Sem Python (modos `git` e `leitura-manual`):** siga a regra 4.11.4 do contrato e escreva o EVD direto no
`15-evidencias.md`, no formato do modelo `references/modelos/15-evidencias.md`.

## Fase 5 — Escrever a base

Escreva cada arquivo a partir do modelo em `references/modelos/`, nesta ordem:
`modulos/MOD-*.md` → `04` a `14` → `03-arquitetura` → `02-dominio` → `01-visao-geral` → `00-LEIA-PRIMEIRO`.
(Os arquivos gerais ficam por último porque resumem os outros.)

Depois, gere o catálogo de evidências:
```
python "<pasta-da-skill>/scripts/inventario.py" montar-evidencias "<raiz>"
```
(sem Python, o `15-evidencias.md` já foi escrito à mão na Fase 4).

Regras inegociáveis (detalhes no contrato):
- Frontmatter completo em todo arquivo (`xray_versao: "1.1"`) e primeira linha com o contexto.
- **Todo fato relevante cita um EVD** (regra 4.11.3): achados, controles, arquitetura, dados, interfaces,
  regras críticas, jobs, infra, dependências, divergências e ausências.
- Inferência marcada com "Provável:"; ausências ditas explicitamente (e comprovadas por EVD `ausencia` quando relevantes).
- A base não é cópia do código: comportamento e pseudocódigo explicam; o trecho literal fica no EVD, como prova.
- Segredos e dados pessoais **sempre mascarados**, também nos trechos.
- Nenhum parecer final; só fatos, indicadores e severidades com critério.

## Fase 6 — Cobertura e fechamento

1. **Com Python**, rode:
   ```
   python "<pasta-da-skill>/scripts/inventario.py" cobertura "<raiz>"
   ```
   Ele confere os arquivos citados e também as evidências:
   - SEG, CTL, QLD e DIV sem EVD; RN, ENT, API e JOB sem EVD (a corrigir quando forem centrais ou de criticidade alta/média);
   - EVD citado na base que não existe no catálogo;
   - EVD cujo trecho não bate mais com o arquivo (o arquivo mudou depois da extração).
   As lacunas `LAC-xxx` já escritas em `99-cobertura.md` são preservadas entre execuções.

   **Sem Python:** compare `git ls-files` (ou a listagem da Fase 1) com os caminhos citados na base; percorra
   os IDs SEG, CTL, QLD, DIV e RN e confira que cada um cita um EVD; releia por amostragem (ao menos 1 em cada 5)
   os trechos dos EVDs contra o arquivo. Escreva `99-cobertura.md` à mão e declare que a checagem foi manual.
2. Para cada arquivo **não citado**: analise e inclua na base (no módulo certo) ou, se não for possível,
   registre uma lacuna `LAC-xxx` com o motivo na seção "Lacunas declaradas" de `99-cobertura.md`.
   Para cada item **sem evidência**: extraia o EVD ou explique em `99-cobertura.md` por que não há.
   Rode de novo até que tudo esteja coberto ou justificado.
3. Percorra `references/perguntas-auditoria.md`: cada pergunta precisa ter resposta, "não se aplica" ou
   "não encontrado" no arquivo indicado. Complete o que faltar.
4. Confira se `00-LEIA-PRIMEIRO.md` lista todos os módulos e partes de arquivos divididos (inclusive
   `15-evidencias-MOD-*.md`, se o catálogo foi dividido).
5. Confira os trechos de evidência à procura de segredos ou dados pessoais que o mascaramento automático não pegou.

Ao terminar, informe ao usuário em poucas linhas: caminho da base, ambiente usado (Python/Git, modo de extração
e de evidência), quantidade de arquivos gerados, cobertura final, módulos, contagem de regras (RN), entidades (ENT),
pontos expostos (API), controles (CTL), achados de segurança por severidade, evidências (EVD) e itens sem
evidência, e as principais lacunas. Lembre que a pasta `xray-<projeto>/` contém informação e trechos de código do
cliente: não deve ser versionada no repositório analisado nem compartilhada sem autorização.

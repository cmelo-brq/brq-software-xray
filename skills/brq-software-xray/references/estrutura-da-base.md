# Estrutura da base X-Ray — o contrato

Este documento define **exatamente** como a base é gerada. Outras skills e chats do Claude dependem
dessa estrutura: siga-a sempre, em qualquer sistema analisado. Não invente arquivos, não renomeie
seções, não mude o esquema de IDs. Se um tema não se aplica ao sistema, o arquivo existe mesmo assim
e diz isso explicitamente.

Versão do contrato: **1.1** (vai no frontmatter de todo arquivo como `xray_versao`).

Novidades da 1.1: evidência de código real (`15-evidencias.md`, IDs `EVD-`), evidência obrigatória em todo
fato relevante (achados, controles, arquitetura, dados, interfaces, infra, dependências e ausências),
controles de segurança existentes (IDs `CTL-`), extração fiel dos trechos (regra 4.11) e registro do
ambiente da análise (seção 5).

---

## 1. Onde a base fica

Pasta `xray-<nome-do-projeto>` (ex.: `xray-px-operations`), criada **ao lado** da pasta do projeto analisado,
não dentro dele. Assim a base nunca vai parar no Git do cliente e pode ser compactada e entregue sozinha.
Se o usuário indicar outro local, use-o, mantendo o nome `xray-<nome-do-projeto>`.

O nome do projeto é o nome da pasta raiz (ou do repositório), em minúsculas, sem espaços nem acentos.

```
xray-<nome-do-projeto>/
├── 00-LEIA-PRIMEIRO.md            porta de entrada para qualquer Claude que consulte a base
├── 01-visao-geral.md              propósito, ficha técnica, números, escopo e ambiente da análise
├── 02-dominio.md                  mapa de domínio, contextos, glossário, atores
├── 03-arquitetura.md              estilo, camadas, componentes, diagramas, decisões observadas
├── 04-dados.md                    bancos, entidades, relacionamentos, procedures, dados pessoais
├── 05-interfaces-integracoes.md   APIs expostas, integrações consumidas, arquivos, filas, telas
├── 06-regras-de-negocio.md        catálogo de regras (RN-xxx) com pseudocódigo
├── 07-fluxos-e-ciclo-de-vida.md   jornadas ponta a ponta, máquinas de estado, jobs, tratamento de erro
├── 08-seguranca.md                controles (CTL-xxx), achados (SEG-xxx), segredos, LGPD
├── 09-qualidade.md                métricas, padrões, problemas de código, débito técnico
├── 10-testes.md                   o que existe, tipos, como roda, cobertura estimada, lacunas
├── 11-infra-operacao.md           build, deploy, ambientes, configuração, CI/CD, observabilidade
├── 12-dependencias-licencas.md    bibliotecas (DEP-xxx), versões, fim de suporte, licenças
├── 13-historico-pessoas.md        evolução pelo Git, autores, concentração de conhecimento
├── 14-documentacao-e-divergencias.md  documentos encontrados, o que dizem, onde divergem do código
├── 15-evidencias.md               catálogo de evidências (EVD-xxx) com o trecho literal do código
├── 99-cobertura.md                gerado pelo script: arquivos cobertos, evidências, ambiente, lacunas
├── modulos/
│   ├── MOD-001-<nome>.md          um arquivo por módulo (ver modelo MOD-modelo.md)
│   └── ...
└── _apoio/                        arquivos de máquina, não fazem parte da leitura da base
    ├── inventario.json            gerado pelo script: todos os arquivos do projeto e o ambiente
    ├── evidencias.json            gerado pelo script: evidências extraídas (fonte do 15-evidencias.md)
    └── parciais/                  rascunhos dos subagentes antes da consolidação (pode ser apagada no fim)
```

Os modelos de cada arquivo estão em `references/modelos/`. Copie a estrutura de seções do modelo
e preencha. Seções sem conteúdo ficam com a frase "Não se aplica — <motivo>" ou
"Não encontrado no código analisado" (e, quando a ausência é relevante, com um EVD do tipo `ausencia`).

---

## 2. Frontmatter obrigatório

Todo arquivo `.md` da base começa com:

```yaml
---
xray_versao: "1.1"
sistema: "<nome do sistema>"
documento: "03-arquitetura"          # nome do arquivo sem .md
titulo: "Arquitetura"
commit: "<hash completo ou 'sem-git'>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo", "documentos", "git"]   # as que foram usadas neste arquivo
ids: ["MOD-001", "MOD-002"]               # IDs definidos neste arquivo (não os citados)
confianca: "alta"                         # alta | media | baixa — para o arquivo como um todo
resumo: "Uma frase dizendo o que este arquivo contém."
---
```

Logo depois do frontmatter, a **primeira linha** do corpo repete o contexto em texto
(ex.: "Arquitetura do sistema **Faturamento-X**, analisado no commit `a1b2c3d`."). Isso permite
que um trecho isolado seja entendido sem o resto da base.

---

## 3. Esquema de IDs

IDs são estáveis dentro de uma base e sempre com 3 dígitos. Cada ID é **definido** em um único lugar
(o arquivo "dono") e pode ser **citado** em qualquer outro.

| Prefixo | O que identifica | Arquivo dono |
|---|---|---|
| `MOD-` | Módulo / subsistema / projeto | `modulos/MOD-xxx-*.md` (índice em `03-arquitetura`) |
| `CMP-` | Componente relevante (classe, programa, unit, procedure central) | arquivo do módulo |
| `ENT-` | Entidade / tabela / arquivo de dados | `04-dados` |
| `API-` | Ponto exposto pelo sistema (endpoint, serviço, transação, tela, arquivo de saída) | `05-interfaces-integracoes` |
| `INT-` | Integração consumida (sistema externo, API de terceiro, arquivo de entrada) | `05-interfaces-integracoes` |
| `RN-` | Regra de negócio | `06-regras-de-negocio` |
| `FLX-` | Fluxo ponta a ponta / ciclo de vida | `07-fluxos-e-ciclo-de-vida` |
| `JOB-` | Processo automático (job, batch, agendamento, gatilho, consumidor de fila) | `07-fluxos-e-ciclo-de-vida` |
| `CTL-` | Controle de segurança existente (autenticação, hash de senha, criptografia, validação…) | `08-seguranca` |
| `SEG-` | Achado de segurança (vulnerabilidade ou fraqueza) | `08-seguranca` |
| `QLD-` | Achado de qualidade / débito técnico | `09-qualidade` |
| `DEP-` | Dependência externa (biblioteca, runtime, banco, ferramenta) | `12-dependencias-licencas` |
| `DOC-` | Documento encontrado no repositório | `14-documentacao-e-divergencias` |
| `DIV-` | Divergência documentação × código | `14-documentacao-e-divergencias` |
| `EVD-` | Evidência: trecho literal de código, configuração, documento, Git ou registro de busca | `15-evidencias` |
| `LAC-` | Lacuna: algo que não pôde ser analisado | `99-cobertura` / `01-visao-geral` |

Ao citar, escreva o ID e o nome: `RN-012 (Cálculo de desconto progressivo)`, `EVD-017 (SQL montado por concatenação)`.

---

## 4. Regras de escrita (obrigatórias)

### 4.1 Evidência
- A base será usada para gerar **relatórios de segurança, arquitetura e due diligence**, que precisam
  provar o que afirmam. Por isso, todo fato relevante é comprovado por um **EVD com o trecho literal**
  (regra 4.11). O EVD fica em `15-evidencias.md`; o item que ele comprova cita o ID no campo
  **Evidência:** ou na coluna "Evidência" da tabela.
- A referência curta `caminho/relativo/arquivo.ext:linha` (ou `:inicio-fim`) continua sendo usada no texto
  para localizar fatos menores. `DOC-003 §2.1` para documentos, `git log` para histórico.
- Caminhos sempre relativos à raiz do projeto, com `/`.

### 4.2 Fato × inferência
- **Fato**: visto diretamente no código, configuração, documento ou Git. Escreva sem marcador.
- **Inferência**: dedução razoável sem prova direta. Comece com **"Provável:"** e diga em que se baseia.
- Nunca apresente inferência como fato.

### 4.3 Ausência é informação
Diga explicitamente o que **não existe**: "Não há testes automatizados.", "Nenhuma API HTTP é exposta.",
"Não há controle de autorização por perfil nas telas X e Y." O leitor não tem o código: se a base
não diz, ele não sabe. Ausência relevante (de segurança, de testes, de autenticação, de validação, de log)
é comprovada por um EVD do tipo `ausencia`, que registra a busca feita.

### 4.4 Código: descrição, pseudocódigo e trecho de evidência
A base **não é uma cópia do código**: comportamento e pseudocódigo explicam o sistema. Mas **todo fato
relevante, achado, controle, regra crítica e ausência é comprovado pelo trecho literal** que o sustenta,
guardado como EVD. As quatro formas:

| Forma | Quando usar |
|---|---|
| **Descrição de comportamento** | Para todo componente relevante: o que faz, entradas, saídas, efeitos colaterais (grava, envia, apaga), erros tratados, quem chama, o que chama |
| **Pseudocódigo** | Lógica de negócio, cálculos, decisões com vários caminhos, algoritmos, validações compostas |
| **Trecho literal curto no texto** (até ~15 linhas) | Onde o detalhe exato ajuda a leitura: SQL, fórmulas, expressões regulares, constantes, enumerações, limites |
| **Evidência (EVD)** — trecho literal extraído | Prova de cada item listado na regra 4.11.3; até ~30 linhas por trecho |

Pseudocódigo em português estruturado, num bloco ` ```pseudo `:

```pseudo
FUNÇÃO calcularDesconto(pedido)            -- src/Pedido/Desconto.pas:40-88 (EVD-021)
  SE cliente.categoria = "OURO" E pedido.total > 1000 ENTÃO
     desconto ← pedido.total × 0,10
  SENÃO SE pedido.qtdItens ≥ 20 ENTÃO
     desconto ← pedido.total × 0,05
  SENÃO
     desconto ← 0
  FIM SE
  desconto ← MÍNIMO(desconto, PARAM_DESCONTO_MAX)   -- tabela PARAMETROS, chave 'DESC_MAX'
  RETORNA arredondar(desconto, 2 casas, para baixo)
FIM
```

### 4.5 Profundidade por importância
- **Núcleo do negócio** (regras, cálculos, fluxos principais, dados centrais): máximo detalhe, pseudocódigo, EVD.
- **Código de apoio** (serviços, integrações, utilitários): descrição de comportamento; EVD quando sustentar
  um fato de arquitetura, segurança ou integração.
- **Código repetitivo** (getters/setters, DTOs, mapeamentos, telas CRUD triviais, código gerado):
  só listado, com caminho e quantidade. Ex.: "42 classes DTO em `src/dto/` — apenas estruturas de dados".

### 4.6 Segredos e dados pessoais
- **Nunca** copie senhas, tokens, chaves, strings de conexão completas ou dados pessoais reais — nem no
  texto, nem nos trechos de evidência.
- Mostre só os 4 primeiros caracteres + `****` e o local: `senha do banco hardcoded (Sup3****) em cfg/db.ini:7`.
- O script mascara automaticamente os padrões conhecidos; **confira** cada trecho antes de fechar a base e
  mascare à mão o que escapou (dados pessoais em massa de teste, chaves em formatos incomuns).

### 4.7 Arquivos autossuficientes
- Cada arquivo faz sentido sozinho: frontmatter + primeira linha de contexto + seções com títulos claros.
- Cada seção `##` deve ser compreensível isoladamente (quem consulta pode receber só aquele trecho).
- Ao citar um ID de outro arquivo, inclua o nome dele e uma frase de contexto, não só o ID.

### 4.8 Tamanho
- Um arquivo passa de ~1.500 linhas? Divida por subtema mantendo o prefixo
  (`06-regras-de-negocio-faturamento.md`, `06-regras-de-negocio-estoque.md`) e liste as partes no `00-LEIA-PRIMEIRO`.
  O `15-evidencias.md` é dividido pelo script, por módulo (`15-evidencias-MOD-001.md`…), e o arquivo principal
  vira o índice.
- Prefira tabelas para listas (endpoints, entidades, dependências, achados).

### 4.9 Neutralidade
A base registra fatos e indicadores medidos. **Não** dá parecer final ("o sistema é ruim", "recomendamos
comprar"). Severidade de achados de segurança e qualidade é permitida, com critério explícito.

### 4.10 Idioma
Português do Brasil. Nomes técnicos (classes, tabelas, campos) ficam como estão no código.

### 4.11 Evidências (EVD)

#### 4.11.1 O que cada EVD contém
| Campo | Conteúdo |
|---|---|
| ID | `EVD-xxx` (3 dígitos; subagentes usam a faixa do seu módulo, ex.: MOD-003 → EVD-300 a EVD-399) |
| Tipo | `codigo` · `configuracao` · `documento` · `git` · `ausencia` |
| Onde | `arquivo:inicio-fim` (para `documento` binário: arquivo + página/seção; para `git`: o comando) |
| Commit | hash do commit analisado (ou `sem-git`) |
| Link | permalink para as linhas, quando há remoto Git: `<url>/blob/<commit>/<arquivo>#L<ini>-L<fim>` |
| Comprova | uma frase: o que este trecho prova |
| Citado por | IDs que usam esta evidência (`SEG-004`, `CTL-002`, `RN-012`, `ENT-003`…) |
| Módulo | `MOD-xxx` a que pertence (usado para dividir o arquivo) |
| Extraído por | `script` · `git` · `leitura-manual` |
| Trecho | bloco de código com a linguagem e os **números de linha originais**, segredos mascarados |

Em evidências do tipo `ausencia`, no lugar do trecho vão: **Busca** (comando ou padrão usado),
**Escopo** (pastas e tipos de arquivo) e **Resultado** (ex.: "0 ocorrências em 412 arquivos").
Assim a conclusão "não existe" fica verificável.

#### 4.11.2 Tamanho do trecho
Até ~30 linhas. Se a lógica for maior, recorte as linhas decisivas (podem ser dois EVDs: a entrada e o ponto
crítico) e cite o intervalo completo no campo Onde ou no texto do item.

#### 4.11.3 Onde a evidência é obrigatória
| Arquivo | Itens que precisam de EVD |
|---|---|
| `08-seguranca` | Todo achado `SEG` — com o caminho da **entrada até o ponto vulnerável** (ex.: o parâmetro recebido no controller + a linha que monta o SQL), CWE/OWASP e severidade. Todo controle `CTL`: autenticação, autorização, hash de senha, criptografia, validação de entrada, CORS, headers de segurança, sessão, logs de auditoria, mascaramento de dados pessoais. Segredos encontrados (mascarados). |
| `03-arquitetura` e `modulos/` | Estilo e camadas (o trecho que mostra a dependência entre camadas — ou a violação), padrões usados, pontos de entrada, comunicação entre módulos, decisões observadas. |
| `04-dados` | DDL, mapeamento ou migration de cada `ENT` central; onde ficam os dados pessoais; lógica no banco. |
| `05-interfaces-integracoes` | A definição de cada `API` (rota, anotação, contrato) e a chamada de cada `INT` (cliente HTTP, fila, arquivo). |
| `06-regras-de-negocio` | Toda `RN` de criticidade alta ou média (o pseudocódigo continua; o trecho vai junto como prova). |
| `07-fluxos-e-ciclo-de-vida` | O agendamento, consumidor ou gatilho de cada `JOB`; as transições de estado centrais. |
| `09-qualidade` | Todo `QLD`. |
| `10-testes` | Exemplo dos testes existentes e da configuração de execução; ausência de testes (tipo `ausencia`). |
| `11-infra-operacao` | Dockerfile, pipeline de CI/CD, configuração por ambiente. |
| `12-dependencias-licencas` | A linha do manifesto com a versão de cada `DEP` relevante (runtime, framework, bibliotecas com risco). |
| `14-documentacao-e-divergencias` | Cada `DIV`: um EVD do código e um EVD (tipo `documento`) da passagem do documento. |
| Qualquer arquivo | Ausências relevantes (sem autenticação no endpoint X, sem validação, sem testes, sem log): EVD do tipo `ausencia`. |

#### 4.11.4 Extração fiel — nunca digitar código de cabeça
O trecho de um EVD é **extraído do arquivo**, não escrito pelo Claude. Ordem de preferência, conforme o
ambiente detectado na Fase 0 (seção 5):

1. **Python 3.8+** → `inventario.py evidencia` recorta as linhas, mascara segredos, calcula o hash do trecho e
   grava em `_apoio/evidencias.json`; `inventario.py montar-evidencias` gera o `15-evidencias.md`.
   `extraido_por: script`.
2. **Sem Python, com Git** → `git show <commit>:<arquivo>` e recorte das linhas com `sed -n '<ini>,<fim>p'` /
   `awk` (Git Bash, Linux, macOS) ou PowerShell
   (`git show <commit>:<arquivo> | Select-Object -Skip (<ini>-1) -First (<fim>-<ini>+1)`).
   Cole a saída **sem alterar** no `15-evidencias.md`, numere as linhas e mascare segredos à mão.
   `extraido_por: git`.
3. **Sem nenhum dos dois** → leia o arquivo com a ferramenta de leitura do Claude (que mostra as linhas
   numeradas como estão no arquivo), copie o intervalo, **releia o mesmo intervalo e confira linha a linha**
   antes de gravar. `extraido_por: leitura-manual`.

Nos modos 2 e 3, o `15-evidencias.md` é escrito à mão seguindo o modelo `references/modelos/15-evidencias.md`.

#### 4.11.5 Confidencialidade
Modo de evidência `completa` (padrão) ou `referencia`. Em `referencia` — quando o cliente não autoriza que
código saia do ambiente — o EVD guarda tudo **menos o trecho** (onde, commit, link, comprova, hash). O modo
é escolhido pelo usuário no início e registrado no ambiente da análise.

---

## 5. Ambiente da análise

Na Fase 0 a skill verifica o ambiente e registra o resultado em `01-visao-geral.md` (seção "Ambiente da
análise") e em `99-cobertura.md`:

| Item | Como verificar | Exigência |
|---|---|---|
| Python | `python --version`, `python3 --version`, `py --version` (Windows) | 3.8 ou superior — recomendado |
| Git | `git --version` | recomendado (histórico, commit, permalink) |
| Modo de extração | resultado das verificações acima | `script` · `git` · `leitura-manual` |
| Modo de evidência | escolha do usuário | `completa` (padrão) · `referencia` |

Python ou Git ausente **não impede** a análise, mas o usuário é avisado antes de começar (ver SKILL.md, Fase 0).

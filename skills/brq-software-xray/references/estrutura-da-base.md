# Estrutura da base X-Ray — o contrato

Este documento define **exatamente** como a base é gerada. Outras skills e chats do Claude dependem
dessa estrutura: siga-a sempre, em qualquer sistema analisado. Não invente arquivos, não renomeie
seções, não mude o esquema de IDs. Se um tema não se aplica ao sistema, o arquivo existe mesmo assim
e diz isso explicitamente.

Versão do contrato: **1.0** (vai no frontmatter de todo arquivo como `xray_versao`).

---

## 1. Onde a base fica

Pasta `xray-<nome-do-projeto>` (ex.: `xray-px-operations`), criada **ao lado** da pasta do projeto analisado,
não dentro dele. Assim a base nunca vai parar no Git do cliente e pode ser compactada e entregue sozinha.
Se o usuário indicar outro local, use-o, mantendo o nome `xray-<nome-do-projeto>`.

O nome do projeto é o nome da pasta raiz (ou do repositório), em minúsculas, sem espaços nem acentos.

```
xray-<nome-do-projeto>/
├── 00-LEIA-PRIMEIRO.md            porta de entrada para qualquer Claude que consulte a base
├── 01-visao-geral.md              propósito, ficha técnica, números, escopo da análise
├── 02-dominio.md                  mapa de domínio, contextos, glossário, atores
├── 03-arquitetura.md              estilo, camadas, componentes, diagramas, decisões observadas
├── 04-dados.md                    bancos, entidades, relacionamentos, procedures, dados pessoais
├── 05-interfaces-integracoes.md   APIs expostas, integrações consumidas, arquivos, filas, telas
├── 06-regras-de-negocio.md        catálogo de regras (RN-xxx) com pseudocódigo
├── 07-fluxos-e-ciclo-de-vida.md   jornadas ponta a ponta, máquinas de estado, jobs, tratamento de erro
├── 08-seguranca.md                autenticação, autorização, achados (SEG-xxx), segredos, LGPD
├── 09-qualidade.md                métricas, padrões, problemas de código, débito técnico
├── 10-testes.md                   o que existe, tipos, como roda, cobertura estimada, lacunas
├── 11-infra-operacao.md           build, deploy, ambientes, configuração, CI/CD, observabilidade
├── 12-dependencias-licencas.md    bibliotecas (DEP-xxx), versões, fim de suporte, licenças
├── 13-historico-pessoas.md        evolução pelo Git, autores, concentração de conhecimento
├── 14-documentacao-e-divergencias.md  documentos encontrados, o que dizem, onde divergem do código
├── 99-cobertura.md                gerado pelo script: arquivos cobertos e não cobertos
├── modulos/
│   ├── MOD-001-<nome>.md          um arquivo por módulo (ver modelo MOD-modelo.md)
│   └── ...
└── _apoio/                        arquivos de máquina, não fazem parte da leitura da base
    ├── inventario.json            gerado pelo script: todos os arquivos do projeto
    └── parciais/                  rascunhos dos subagentes antes da consolidação (pode ser apagada no fim)
```

Os modelos de cada arquivo estão em `references/modelos/`. Copie a estrutura de seções do modelo
e preencha. Seções sem conteúdo ficam com a frase "Não se aplica — <motivo>" ou
"Não encontrado no código analisado".

---

## 2. Frontmatter obrigatório

Todo arquivo `.md` da base começa com:

```yaml
---
xray_versao: "1.0"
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
| `SEG-` | Achado de segurança | `08-seguranca` |
| `QLD-` | Achado de qualidade / débito técnico | `09-qualidade` |
| `DEP-` | Dependência externa (biblioteca, runtime, banco, ferramenta) | `12-dependencias-licencas` |
| `DOC-` | Documento encontrado no repositório | `14-documentacao-e-divergencias` |
| `DIV-` | Divergência documentação × código | `14-documentacao-e-divergencias` |
| `LAC-` | Lacuna: algo que não pôde ser analisado | `99-cobertura` / `01-visao-geral` |

Ao citar, escreva o ID e o nome: `RN-012 (Cálculo de desconto progressivo)`.

---

## 4. Regras de escrita (obrigatórias)

### 4.1 Evidência
- Todo fato técnico relevante tem evidência: `caminho/relativo/arquivo.ext:linha` (ou `:inicio-fim`),
  `DOC-003 §2.1` para documentos, ou `git log` para histórico.
- Caminhos sempre relativos à raiz do projeto, com `/`.

### 4.2 Fato × inferência
- **Fato**: visto diretamente no código, configuração, documento ou Git. Escreva sem marcador.
- **Inferência**: dedução razoável sem prova direta. Comece com **"Provável:"** e diga em que se baseia.
- Nunca apresente inferência como fato.

### 4.3 Ausência é informação
Diga explicitamente o que **não existe**: "Não há testes automatizados.", "Nenhuma API HTTP é exposta.",
"Não há controle de autorização por perfil nas telas X e Y." O leitor não tem o código: se a base
não diz, ele não sabe.

### 4.4 Código: descrever, pseudocódigo, trecho literal
A base **não é uma cópia do código**. Use três formas, conforme a importância:

| Forma | Quando usar |
|---|---|
| **Descrição de comportamento** | Para todo componente relevante: o que faz, entradas, saídas, efeitos colaterais (grava, envia, apaga), erros tratados, quem chama, o que chama |
| **Pseudocódigo** | Lógica de negócio, cálculos, decisões com vários caminhos, algoritmos, validações compostas |
| **Trecho literal curto** (até ~15 linhas) | Só onde o detalhe exato importa: SQL, fórmulas, expressões regulares, constantes, valores de enumerações, limites, configurações |

Pseudocódigo em português estruturado, num bloco ` ```pseudo `:

```pseudo
FUNÇÃO calcularDesconto(pedido)            -- src/Pedido/Desconto.pas:40-88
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
- **Núcleo do negócio** (regras, cálculos, fluxos principais, dados centrais): máximo detalhe, pseudocódigo.
- **Código de apoio** (serviços, integrações, utilitários): descrição de comportamento.
- **Código repetitivo** (getters/setters, DTOs, mapeamentos, telas CRUD triviais, código gerado):
  só listado, com caminho e quantidade. Ex.: "42 classes DTO em `src/dto/` — apenas estruturas de dados".

### 4.6 Segredos e dados pessoais
- **Nunca** copie senhas, tokens, chaves, strings de conexão completas ou dados pessoais reais.
- Mostre só os 4 primeiros caracteres + `****` e o local: `senha do banco hardcoded (Sup3****) em cfg/db.ini:7`.

### 4.7 Arquivos autossuficientes
- Cada arquivo faz sentido sozinho: frontmatter + primeira linha de contexto + seções com títulos claros.
- Cada seção `##` deve ser compreensível isoladamente (quem consulta pode receber só aquele trecho).
- Ao citar um ID de outro arquivo, inclua o nome dele e uma frase de contexto, não só o ID.

### 4.8 Tamanho
- Um arquivo passa de ~1.500 linhas? Divida por subtema mantendo o prefixo
  (`06-regras-de-negocio-faturamento.md`, `06-regras-de-negocio-estoque.md`) e liste as partes no `00-LEIA-PRIMEIRO`.
- Prefira tabelas para listas (endpoints, entidades, dependências, achados).

### 4.9 Neutralidade
A base registra fatos e indicadores medidos. **Não** dá parecer final ("o sistema é ruim", "recomendamos
comprar"). Severidade de achados de segurança e qualidade é permitida, com critério explícito.

### 4.10 Idioma
Português do Brasil. Nomes técnicos (classes, tabelas, campos) ficam como estão no código.

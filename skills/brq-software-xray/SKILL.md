---
name: brq-software-xray
description: BRQ Software X-Ray. Lê todo o código-fonte de qualquer sistema (pasta local ou repositório Git), moderno ou legado, em qualquer linguagem, e os documentos dentro dele, e gera uma base de conhecimento completa em Markdown estruturado (pasta xray-<projeto>). A base cobre domínio, arquitetura, módulos, dados, interfaces, regras de negócio em pseudocódigo, fluxos, segurança, qualidade, testes, infraestrutura, dependências, licenças, histórico e pessoas, e permite responder qualquer pergunta técnica sem acesso ao código. Use para auditoria técnica e due diligence de software, ou quando o usuário pedir para "avaliar", "analisar", "mapear", "fazer o raio-x", "fazer uma avaliação completa" ou "gerar a base de conhecimento" de um código ou repositório. Also triggers on "software x-ray", "code audit", "codebase knowledge base".
---

# BRQ Software X-Ray

Gera a **base de conhecimento** de qualquer sistema (moderno ou legado, de qualquer linguagem ou arquitetura)
a partir do seu código e dos documentos dentro do repositório.

**Para que serve:** a base é consultada depois por outras skills ou por um chat do Claude, que **não terão
acesso ao código**. Tudo o que for preciso para responder perguntas sobre o sistema (maturidade, arquitetura,
qualidade, segurança, integração, custo de assimilação…) tem que estar na base.

**O que esta skill NÃO faz:** relatórios, pareceres, recomendações de compra ou planos de migração. Ela só
registra fatos, com evidência. Quem consulta a base tira as conclusões.

Antes de começar, leia `references/estrutura-da-base.md`: é o contrato da base. Siga-o à risca.

Arquivos de apoio (caminhos relativos à pasta desta skill):
- `references/estrutura-da-base.md` — arquivos, frontmatter, IDs e regras de escrita (**obrigatório**)
- `references/modelos/` — modelo de cada arquivo da base
- `references/perguntas-auditoria.md` — perguntas que a base precisa permitir responder
- `references/guia-tecnologias.md` — onde procurar entradas, dados, regras e configuração em cada tecnologia, das atuais (Node, Python, Java/Spring, .NET, Go, front-ends, mobile, nuvem) às legadas (COBOL, Delphi, VB6, PL/SQL…)
- `scripts/inventario.py` — inventário de arquivos e checagem de cobertura (Python 3, só biblioteca padrão)

No Windows o Python pode ser `py` em vez de `python`.

---

## Fase 0 — Obter o código

- **Pasta local:** use como está. **Não altere nenhum arquivo do projeto**; só crie a pasta da base.
- **URL Git:** `git clone <url> <destino>` (histórico completo, se possível, para a Fase 4). Sem destino
  informado, use `~/xray-workspace/<nome-do-repo>` e avise o usuário. Nunca coloque credenciais na URL.
- Pasta da base: `xray-<nome-do-projeto>`, **ao lado** da pasta do projeto (ex.: `~/xray-workspace/xray-px-operations/`
  junto de `~/xray-workspace/px-operations/`). Outro local só se o usuário indicar, sempre com esse nome.
- Se já existir uma base de outro commit, avise e pergunte se deve refazer do zero ou atualizar.

## Fase 1 — Inventário

```
python "<pasta-da-skill>/scripts/inventario.py" inventario "<raiz>"
```

Lê-se o resumo impresso: tamanho, linguagens, pastas principais, manifestos, documentos, binários,
arquivos não UTF-8 e dados do Git. O inventário completo fica em `xray-<projeto>/_apoio/inventario.json`.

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
o contrato (`references/estrutura-da-base.md`), o modelo `references/modelos/MOD-modelo.md` e a faixa de
IDs que pode usar (ex.: MOD-003 usa RN-300 a RN-399). Cada subagente devolve o arquivo do módulo pronto e
a lista de regras, entidades, APIs e achados com evidência. Você consolida os arquivos transversais.

## Fase 4 — Análise em profundidade

Para cada módulo, **leia o código de verdade**. Não deduza pelo nome dos arquivos. Levante:

- **Componentes:** comportamento, entradas, saídas, efeitos colaterais, erros tratados, quem chama.
- **Regras de negócio:** cada uma com ID, evidência e **pseudocódigo fiel** (ver regra 4.4 do contrato).
  Procure também em telas, procedures, triggers, configuração e tabelas de parâmetro.
- **Dados:** entidades, campos, relacionamentos, quem lê e quem grava, lógica no banco, dados pessoais.
- **Interfaces:** o que o sistema expõe e o que consome; protocolos; autenticação; tratamento de falha.
- **Fluxos:** jornadas ponta a ponta, estados das entidades, processos automáticos, recuperação de erro.
- **Segurança:** autenticação, autorização, injeção, segredos, criptografia, configuração insegura,
  dados pessoais em log. Confirme cada indício no código; descarte os falsos positivos.
- **Qualidade:** tamanho e complexidade, duplicação, código morto, acoplamento, padrões, débito técnico.
- **Testes:** o que existe, o que cobre, como roda, regras críticas sem teste.
- **Infra e operação:** build, implantação, ambientes, parâmetros, CI/CD, logs e monitoramento.
- **Dependências e licenças:** versões, situação de suporte, licença, componentes sem origem clara.
- **Histórico (Git):** linha do tempo, autores, concentração de conhecimento por módulo, áreas que mais mudam.
  Comandos úteis: `git shortlog -sn`, `git log --format='%cs %an' -- <pasta>`, `git log --name-only`.
- **Divergências:** onde o código contradiz os documentos da Fase 2.

Profundidade conforme a importância (regra 4.5 do contrato): o núcleo do negócio em detalhe, o código
repetitivo só listado.

## Fase 5 — Escrever a base

Escreva cada arquivo a partir do modelo em `references/modelos/`, nesta ordem:
`modulos/MOD-*.md` → `04` a `14` → `03-arquitetura` → `02-dominio` → `01-visao-geral` → `00-LEIA-PRIMEIRO`.
(Os arquivos gerais ficam por último porque resumem os outros.)

Regras inegociáveis (detalhes no contrato):
- Frontmatter completo em todo arquivo e primeira linha com o contexto.
- Evidência `arquivo:linha` em todo fato relevante; inferência marcada com "Provável:".
- Ausências ditas explicitamente.
- Pseudocódigo e descrições, **nunca cópia do código**; trechos literais só curtos e quando a precisão exige.
- Segredos e dados pessoais **sempre mascarados**.
- Nenhum parecer final; só fatos, indicadores e severidades com critério.

## Fase 6 — Cobertura e fechamento

1. Rode:
   ```
   python "<pasta-da-skill>/scripts/inventario.py" cobertura "<raiz>"
   ```
2. Para cada arquivo **não citado**: analise e inclua na base (no módulo certo) ou, se não for possível,
   registre uma lacuna `LAC-xxx` com o motivo na seção "Lacunas declaradas" de `99-cobertura.md`.
   Rode de novo até que todo arquivo esteja coberto ou justificado.
3. Percorra `references/perguntas-auditoria.md`: cada pergunta precisa ter resposta, "não se aplica" ou
   "não encontrado" no arquivo indicado. Complete o que faltar.
4. Confira se `00-LEIA-PRIMEIRO.md` lista todos os módulos e partes de arquivos divididos.

Ao terminar, informe ao usuário em poucas linhas: caminho da base, quantidade de arquivos gerados,
cobertura final, módulos, contagem de regras (RN), entidades (ENT), pontos expostos (API), achados de
segurança por severidade e as principais lacunas. Lembre que a pasta `xray-<projeto>/` contém informação do
cliente: não deve ser versionada no repositório analisado sem autorização.

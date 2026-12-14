# BRQ Software X-Ray

📄 Página do projeto: https://cmelo-brq.github.io/brq-software-xray/

**Um sistema inteiro explicado, sem precisar abrir o código.**

Você aponta o código de um sistema, numa pasta ou num repositório Git. A skill lê tudo, do código aos documentos,
e monta uma **base de conhecimento** que explica como o sistema funciona, com a prova de cada afirmação. Funciona
com sistemas modernos (Node, Python, Java/Spring, .NET, Go, front-ends, mobile, microsserviços, nuvem) e legados
(COBOL, Delphi, VB6, PL/SQL, Java/.NET antigos…).

Depois, qualquer Claude (outra skill ou um chat) responde perguntas técnicas sobre o sistema **sem acesso ao código**.
Foi criada para **auditoria técnica e due diligence**: saber se um software adquirido é maduro, como é construído,
qual a qualidade e o que é preciso para assimilá-lo.

## Por que usar

| Vantagem | Na prática |
|---|---|
| **Resposta mais rápida** | Arquitetura, regras de negócio, dados e segurança já estão organizados. Você pergunta em vez de navegar pelo repositório. |
| **Menos tokens, menor custo** | O Claude não relê milhares de arquivos de código a cada pergunta: consulta só o trecho da base que responde. A economia cresce com o tamanho do sistema. |
| **Prova em cada afirmação** | Achados de segurança, controles, decisões de arquitetura e até ausências trazem o trecho literal do código, com arquivo, linhas, commit e link. |
| **Nada fica de fora** | Um script confere se todo arquivo de código aparece na base. O que não deu para analisar fica registrado, com o motivo. |
| **Código e segredos protegidos** | O projeto analisado não é alterado. Senhas, tokens e dados pessoais aparecem mascarados. O modo `referencia` guarda a evidência sem o trecho, para clientes que não permitem que código saia do ambiente. |
| **Fato separado de dedução** | O que foi visto no código é fato. Deduções aparecem marcadas com "Provável:" e dizem em que se baseiam. |

## Exemplo do começo ao fim (caso fictício)

Uma empresa vai comprar o Faturamento-X, um sistema em Delphi com banco Oracle e uma API em .NET.

1. **Você pede:** "Faça o raio-x do sistema em `C:\clientes\faturamento`."
2. **A skill lê** o código, os documentos e o histórico do Git, módulo por módulo, sem alterar nada no projeto.
3. **Você recebe** a pasta `xray-faturamento`: 9 módulos, 84 regras de negócio, 46 tabelas, 23 pontos de API e
   11 achados de segurança, cada um com a prova no código.
4. **Você pergunta**, num chat com acesso à base:

| Pergunta | Tipo de resposta |
|---|---|
| Onde é calculado o desconto e qual é a regra? | Na regra RN-012, em `src/Pedido/Desconto.pas:40-88`: cliente OURO com pedido acima de 1.000 ganha 10%; 20 itens ou mais, 5%; limitado ao parâmetro DESC_MAX. Pseudocódigo e trecho original como prova `[EVD-031]`. |
| O sistema tem testes automatizados? | Não. Nenhum projeto de testes ou framework de teste foi encontrado `[10-testes]`. A base registra ausências, não só o que existe. |
| Quais dados pessoais são armazenados e como são protegidos? | CPF e e-mail na tabela CLIENTES, gravados sem criptografia `[ENT-004; db/schema.sql:22-31]`; o achado SEG-003 mostra o caminho da entrada até a gravação. |
| O que seria preciso para integrar com o nosso SSO? | A autenticação é própria, com usuário e senha na tabela USUARIOS `[API-001; EVD-002]`; a base mostra onde o login acontece e o que depende dele. |

**Sobre a precisão:** cada fato traz o arquivo e as linhas de onde veio, e os trechos de prova são extraídos por
script, nunca digitados. A base não dá parecer: ela entrega os fatos para quem vai decidir.

## O que a base contém

Uma pasta `xray-<projeto>` (ex.: `xray-px-operations`), criada ao lado da pasta do projeto analisado:

| Arquivo | Conteúdo |
|---|---|
| `00-LEIA-PRIMEIRO.md` | Porta de entrada: o que é o sistema e como consultar a base |
| `01-visao-geral.md` | Propósito, ficha técnica, números, escopo |
| `02-dominio.md` | Mapa de domínio, atores, glossário |
| `03-arquitetura.md` | Estilo, camadas, módulos, diagramas |
| `modulos/MOD-*.md` | Um arquivo por módulo, com componentes e pseudocódigo |
| `04-dados.md` | Bancos, entidades, relacionamentos, dados pessoais |
| `05-interfaces-integracoes.md` | APIs, telas, integrações, arquivos trocados |
| `06-regras-de-negocio.md` | Catálogo de regras com pseudocódigo |
| `07-fluxos-e-ciclo-de-vida.md` | Jornadas ponta a ponta, estados, jobs |
| `08-seguranca.md` | Autenticação, autorização, achados, LGPD |
| `09-qualidade.md` | Métricas, problemas, débito técnico |
| `10-testes.md` | Testes existentes, cobertura, lacunas |
| `11-infra-operacao.md` | Build, deploy, ambientes, CI/CD |
| `12-dependencias-licencas.md` | Bibliotecas, versões, suporte, licenças |
| `13-historico-pessoas.md` | Evolução pelo Git, concentração de conhecimento |
| `14-documentacao-e-divergencias.md` | Documentos encontrados e divergências com o código |
| `15-evidencias.md` | Evidências (EVD): o trecho literal do código que comprova cada afirmação, com arquivo, linhas, commit e link |
| `99-cobertura.md` | Arquivos cobertos, evidências conferidas, ambiente da análise e o que ficou de fora |
| `_apoio/` | Arquivos de máquina (inventário), fora da leitura da base |

Princípios:
- **Evidência de código em todo fato relevante.** Achados de segurança (da entrada ao ponto vulnerável),
  controles existentes, decisões de arquitetura, entidades, APIs, regras críticas, infra, dependências e até
  ausências ("não há autorização") trazem um `EVD-xxx` com o trecho literal, arquivo, linhas, commit e link.
  Pronto para relatórios de segurança da informação, arquitetura e due diligence.
- **Trechos extraídos por script, nunca digitados**, com hash para conferir se ainda batem com o código.
- **Pseudocódigo e descrições explicam; o trecho comprova.** Inferências marcadas, nenhum parecer.
- **Segredos e dados pessoais mascarados**, também nos trechos.
- **Modo `referencia`** para clientes que não permitem que código saia do ambiente (evidência sem o trecho).
- **Estrutura fixa** (IDs `MOD`, `ENT`, `RN`, `API`, `SEG`…), igual para qualquer sistema.
- **Cobertura verificada:** todo arquivo de código precisa aparecer na base ou ter a ausência justificada.

## Instalação

### Claude Code: como plugin (recomendado)
No Claude Code, rode:
```
/plugin marketplace add cmelo-brq/brq-software-xray
/plugin install brq-software-xray@brq-software-xray
```

### Claude Code: cópia manual
Copie a pasta `skills/brq-software-xray` para `~/.claude/skills/` (Windows: `%USERPROFILE%\.claude\skills\`).

### Claude.ai (Claude Desktop e web)
1. Compacte a pasta `skills/brq-software-xray` num arquivo `.zip` (a pasta inteira, com o `SKILL.md` dentro).
2. Em **Configurações → Capacidades → Skills**, envie o `.zip`.
3. No chat, envie o código do sistema (zip) ou conecte o repositório.

O Claude Code é o ambiente mais indicado: ele lê pastas e repositórios grandes diretamente.

## Requisitos
- **Python 3.8 ou superior** (só a biblioteca padrão) — recomendado. É o que extrai os trechos de evidência,
  mascara segredos e confere a cobertura.
- **Git** — recomendado, para clonar repositórios, analisar o histórico e gerar o commit e o link das evidências.

A skill verifica os dois no início. Se faltar algum, ela avisa, mostra como instalar e pergunta se você quer
instalar ou seguir num modo alternativo: com Git, os trechos são recortados com `git show`; sem nenhum dos
dois, o Claude lê o arquivo, copia o trecho e confere linha a linha. O modo usado fica registrado na base.

## Como usar
Exemplos de pedidos:
- "Faça o raio-x do sistema em `C:\clientes\faturamento`."
- "Faça uma avaliação completa deste repositório: https://github.com/empresa/sistema."
- "Gere a base de conhecimento X-Ray deste código."
- "Faça o raio-x, com evidências só por referência: o cliente não permite que o código saia daqui."

Depois, para consultar, abra um chat do Claude com acesso à pasta `xray-<projeto>/` (ou envie os arquivos para um
projeto) e pergunte o que quiser: "qual a arquitetura?", "tem testes?", "onde é calculado o desconto?",
"quais dados pessoais são armazenados?", "o que seria preciso para integrar com SSO?".

## Família de skills BRQ

| Skill | Lê | Gera |
|---|---|---|
| **BRQ Software X-Ray** | Código-fonte de qualquer sistema | `xray-<projeto>` |
| [BRQ Knowledge Builder](https://github.com/cmelo-brq/brq-knowledge-base) | Documentos de uma pasta local ou do SharePoint | `kb-<nome>`, em versões que não mudam |
| *Em breve* | As duas bases | Os documentos que as equipes mais pedem |

As skills seguem a mesma filosofia: só fatos, com fonte e estrutura fixa, para que as bases possam ser usadas juntas.

## Estrutura do repositório
```
.claude-plugin/            manifestos para instalar como plugin
docs/                      página do GitHub Pages (com cartão para links compartilhados)
skills/brq-software-xray/
  SKILL.md                 fluxo da análise (fases 0 a 6)
  references/              contrato da base, modelos, perguntas de auditoria, guia de tecnologias
  scripts/inventario.py    inventário, extração de evidências e checagem de cobertura
```

## Confidencialidade
A base contém informação e trechos de código do sistema analisado. A pasta `xray-<projeto>/` **não deve ser
versionada** no repositório do cliente nem compartilhada sem autorização. Se o cliente não permitir que código
saia do ambiente, peça o modo de evidência `referencia`.

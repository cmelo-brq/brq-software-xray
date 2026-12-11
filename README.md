# BRQ Software X-Ray

📄 Página do projeto: https://cmelo-brq.github.io/brq-software-xray/

Skill do Claude que faz o **raio-X de qualquer software**. Ela lê todo o código-fonte de um sistema, seja
moderno (Node, Python, Java/Spring, .NET, Go, front-ends, mobile, microsserviços, nuvem) ou legado (COBOL,
Delphi, VB6, PL/SQL, Java/.NET antigos…), e os documentos dentro do repositório, e gera uma
**base de conhecimento completa** em Markdown estruturado.

Com essa base, qualquer Claude (outra skill ou um chat) consegue responder perguntas técnicas sobre o
sistema **sem acesso ao código**. Foi criada para **auditoria técnica e due diligence**: saber se um
software adquirido é maduro, como é construído, qual a qualidade e o que é preciso para assimilá-lo.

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
| `99-cobertura.md` | Quais arquivos foram cobertos e o que ficou de fora |
| `_apoio/` | Arquivos de máquina (inventário), fora da leitura da base |

Princípios:
- **Fatos com evidência** (`arquivo:linha`), inferências marcadas, nenhum parecer.
- **Pseudocódigo e descrições, não cópia do código.** Trechos literais só onde a precisão exige.
- **Segredos e dados pessoais mascarados.**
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
- Python 3.8 ou superior (só a biblioteca padrão) para o script de inventário e cobertura.
- Git, para clonar repositórios e analisar o histórico.

## Como usar
Exemplos de pedidos:
- "Faça o raio-x do sistema em `C:\clientes\faturamento`."
- "Faça uma avaliação completa deste repositório: https://github.com/empresa/sistema."
- "Gere a base de conhecimento X-Ray deste código."

Depois, para consultar, abra um chat do Claude com acesso à pasta `xray-<projeto>/` (ou envie os arquivos para um
projeto) e pergunte o que quiser: "qual a arquitetura?", "tem testes?", "onde é calculado o desconto?",
"quais dados pessoais são armazenados?", "o que seria preciso para integrar com SSO?".

## Estrutura do repositório
```
.claude-plugin/            manifestos para instalar como plugin
skills/brq-software-xray/
  SKILL.md                 fluxo da análise (fases 0 a 6)
  references/              contrato da base, modelos, perguntas de auditoria, guia de tecnologias
  scripts/inventario.py    inventário de arquivos e checagem de cobertura
```

## Confidencialidade
A base contém informação do sistema analisado. A pasta `xray-<projeto>/` **não deve ser versionada** no repositório
do cliente sem autorização.

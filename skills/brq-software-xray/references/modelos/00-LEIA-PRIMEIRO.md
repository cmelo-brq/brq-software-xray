---
xray_versao: "1.1"
sistema: "<nome do sistema>"
documento: "00-LEIA-PRIMEIRO"
titulo: "Leia primeiro"
commit: "<hash>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo", "documentos", "git"]
ids: []
confianca: "alta | media | baixa"
resumo: "Porta de entrada da base: o que é o sistema, como a base está organizada e como consultá-la."
---

Base de conhecimento X-Ray do sistema **<nome>**, analisado no commit `<hash curto>` em <data>.

## O que é esta base
Documentação reconstruída a partir do código-fonte e dos documentos do repositório, gerada pela skill
BRQ Software X-Ray. Foi feita para ser consultada por IA. Quem consulta **não tem acesso ao código**:
tudo o que se sabe do sistema está aqui.

## O sistema em 5 linhas
<propósito, usuários, tecnologia principal, arquitetura, tamanho>

## Como consultar
| Para saber sobre… | Leia |
|---|---|
| O que o sistema faz, números gerais, escopo da análise | `01-visao-geral.md` |
| Conceitos de negócio, glossário, atores | `02-dominio.md` |
| Como está construído, camadas, módulos | `03-arquitetura.md` e `modulos/` |
| Banco de dados, tabelas, dados pessoais | `04-dados.md` |
| APIs, telas, integrações, arquivos trocados | `05-interfaces-integracoes.md` |
| Regras de negócio e cálculos | `06-regras-de-negocio.md` |
| Fluxos ponta a ponta, estados, jobs, erros | `07-fluxos-e-ciclo-de-vida.md` |
| Segurança e LGPD | `08-seguranca.md` |
| Qualidade e débito técnico | `09-qualidade.md` |
| Testes | `10-testes.md` |
| Build, deploy, ambientes, configuração | `11-infra-operacao.md` |
| Bibliotecas, versões, licenças, fim de suporte | `12-dependencias-licencas.md` |
| Histórico, autores, concentração de conhecimento | `13-historico-pessoas.md` |
| Documentos existentes e divergências com o código | `14-documentacao-e-divergencias.md` |
| Trechos de código que comprovam cada afirmação | `15-evidencias.md` (ou `15-evidencias-MOD-*.md`) |
| O que foi e o que não foi analisado | `99-cobertura.md` |

## Módulos
| ID | Módulo | Arquivo | Responsabilidade |
|---|---|---|---|
| MOD-001 | | `modulos/MOD-001-<nome>.md` | |

## Convenções
- IDs: `MOD` módulo · `CMP` componente · `ENT` entidade · `API` ponto exposto · `INT` integração consumida ·
  `RN` regra de negócio · `FLX` fluxo · `JOB` processo automático · `CTL` controle de segurança ·
  `SEG` achado de segurança · `QLD` qualidade · `DEP` dependência · `DOC` documento · `DIV` divergência ·
  `EVD` evidência · `LAC` lacuna.
- Evidências no formato `caminho/arquivo:linha`, relativas à raiz do projeto.
- "Provável:" marca inferência; o resto é fato observado.
- Blocos ` ```pseudo ` são pseudocódigo fiel à lógica do código, não o código original.
- Segredos aparecem mascarados (`abcd****`).
- Cada afirmação relevante cita um `EVD-xxx`: o trecho literal do código (com arquivo, linhas, commit e link)
  está em `15-evidencias.md`. Ao gerar relatórios, cite o EVD e reproduza o trecho como prova.
  Evidências do tipo `ausencia` mostram a busca que comprova que algo não existe.
- Modo de evidência desta base: `<completa | referencia>` (em `referencia`, os EVDs não trazem o trecho).

## Limites desta análise
<o que ficou de fora e por quê — resumo das lacunas LAC-xxx de 99-cobertura.md>

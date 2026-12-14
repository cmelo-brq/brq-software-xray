# Catálogo de perguntas de auditoria (due diligence)

A base precisa conter os **fatos** para responder cada pergunta abaixo, sem acesso ao código.
Use este catálogo de duas formas:
1. **Durante a análise:** como checklist do que procurar.
2. **Ao final:** para cada pergunta, confirme que existe resposta (ou um "não encontrado"/"não se aplica"
   explícito) no arquivo indicado. Pergunta sem resposta é lacuna: volte ao código ou registre um `LAC-xxx`.

A base não responde com parecer ("é maduro: sim"). Ela traz os fatos que permitem a quem consulta formar o parecer.

**Evidência:** a resposta a cada pergunta de segurança (7), arquitetura (3), dados (5), interfaces (6),
qualidade (8), testes (9) e licenças (12) precisa citar ao menos um `EVD-xxx` em `15-evidencias.md`,
inclusive quando a resposta é "não existe" (EVD do tipo `ausencia`).

Catálogo inicial. Substitua ou complemente com o checklist da BRQ quando disponível.

---

## 1. Visão geral e maturidade
| # | Pergunta | Onde a resposta deve estar |
|---|---|---|
| 1.1 | O que o sistema faz e para quem? | 01, 02 |
| 1.2 | Qual o tamanho (arquivos, linhas, módulos)? | 01 |
| 1.3 | Há quanto tempo existe e ainda é desenvolvido ativamente? | 13 |
| 1.4 | Há indícios de processo de engenharia (CI, testes, revisão, versionamento, padrões)? | 09, 10, 11, 13 |
| 1.5 | Existe documentação? Está atualizada? | 14 |
| 1.6 | Que partes não puderam ser analisadas? | 99, 01 |

## 2. Tecnologia e obsolescência
| # | Pergunta | Onde |
|---|---|---|
| 2.1 | Quais linguagens, frameworks e versões? | 01, 12 |
| 2.2 | Alguma tecnologia está sem suporte do fabricante ou é rara no mercado? | 12 |
| 2.3 | Quais dependências estão desatualizadas ou abandonadas? | 12 |
| 2.4 | O sistema depende de sistema operacional, banco ou fornecedor específico? | 11, 04, 03 |

## 3. Arquitetura
| # | Pergunta | Onde |
|---|---|---|
| 3.1 | Qual o estilo de arquitetura? | 03 |
| 3.2 | Quais são os módulos e suas responsabilidades? | 03, modulos/ |
| 3.3 | As camadas são respeitadas? Há acoplamento excessivo? | 03, 09 |
| 3.4 | Onde está a lógica de negócio (código, banco, telas)? | 03, 06, 04 |
| 3.5 | O sistema escala? Há estado em memória, sessões, travas? | 03, 11 |

## 4. Funcionalidades e regras de negócio
| # | Pergunta | Onde |
|---|---|---|
| 4.1 | Quais funcionalidades existem? | 01, modulos/ |
| 4.2 | Onde e como é feita a regra X? | 06, modulos/ |
| 4.3 | O que acontece de ponta a ponta no processo Y? | 07 |
| 4.4 | Quais processos rodam sozinhos (jobs, lotes)? | 07 |
| 4.5 | Há regras duplicadas ou hardcoded? | 06, 09 |

## 5. Dados
| # | Pergunta | Onde |
|---|---|---|
| 5.1 | Que bancos e entidades existem? Como se relacionam? | 04 |
| 5.2 | Há lógica em procedures e triggers? | 04 |
| 5.3 | Que dados pessoais são tratados e como são protegidos? | 04, 08 |
| 5.4 | É fácil extrair e migrar os dados? | 04 |
| 5.5 | O esquema é versionado (migrations)? | 04, 11 |

## 6. Interfaces e integração com o ecossistema
| # | Pergunta | Onde |
|---|---|---|
| 6.1 | O sistema expõe API? De que tipo, quantos pontos, com qual autenticação? | 05 |
| 6.2 | Com que sistemas externos se integra e como? | 05 |
| 6.3 | Usa padrões de mercado (REST/JSON, OAuth/SSO, mensageria)? | 05, 08 |
| 6.4 | URLs, credenciais e parâmetros de integração são configuráveis? | 05, 11 |
| 6.5 | Que fatos indicam esforço para integrar o sistema a outro ecossistema? | 05, 03, 11, 04 |

## 7. Segurança
| # | Pergunta | Onde |
|---|---|---|
| 7.1 | Como funcionam autenticação e autorização? | 08 |
| 7.2 | Há vulnerabilidades? Quais e com que severidade? | 08 |
| 7.3 | Há segredos no código ou na configuração? | 08 |
| 7.4 | Senhas são armazenadas com hash forte? | 08 |
| 7.5 | Há dependências com vulnerabilidades conhecidas? | 12, 08 |
| 7.6 | Há aderência a LGPD (consentimento, retenção, anonimização, registro de acesso)? | 08, 04 |
| 7.7 | Que controles de segurança existem (CTL) e onde se aplicam? | 08 |
| 7.8 | Para cada vulnerabilidade, qual o trecho de código que a comprova e como o dado chega até ele? | 08, 15 |

## 8. Qualidade
| # | Pergunta | Onde |
|---|---|---|
| 8.1 | O código é legível e segue padrões? | 09 |
| 8.2 | Há código duplicado, morto ou muito complexo? | 09 |
| 8.3 | Qual o débito técnico principal? | 09 |
| 8.4 | Erros e logs são tratados de forma consistente? | 09, 07, 11 |

## 9. Testes
| # | Pergunta | Onde |
|---|---|---|
| 9.1 | Existem testes automatizados? De que tipo? | 10 |
| 9.2 | Quanto do código e das regras críticas está coberto? | 10 |
| 9.3 | Os testes rodam no CI e passam? | 10, 11 |

## 10. Operação
| # | Pergunta | Onde |
|---|---|---|
| 10.1 | Como compilar, implantar e executar? | 11 |
| 10.2 | Quais ambientes e configurações existem? | 11 |
| 10.3 | Há CI/CD? | 11 |
| 10.4 | Há monitoramento, logs e alertas? | 11 |

## 11. Pessoas e conhecimento
| # | Pergunta | Onde |
|---|---|---|
| 11.1 | Quantas pessoas trabalharam no código e quem ainda está ativo? | 13 |
| 11.2 | Há módulos que só uma pessoa conhece? | 13 |
| 11.3 | O conhecimento está documentado ou só no código? | 14, 13 |

## 12. Jurídico e licenças
| # | Pergunta | Onde |
|---|---|---|
| 12.1 | Que licenças têm as dependências? Há copyleft (GPL/AGPL)? | 12 |
| 12.2 | Há componentes comerciais ou de origem desconhecida? | 12 |
| 12.3 | Há código copiado de terceiros sem atribuição evidente? | 12, 09 |

## 13. Custo de assimilação (fatos de apoio)
| # | Pergunta | Onde |
|---|---|---|
| 13.1 | Que competências técnicas são necessárias para manter o sistema? | 01, 12 |
| 13.2 | Quais partes são mais arriscadas de mexer? | 09, 10, 13 |
| 13.3 | O que precisaria mudar para rodar em outra infraestrutura? | 11, 03 |
| 13.4 | O que precisaria mudar para integrar com SSO, APIs ou dados corporativos? | 05, 08, 04 |

## 14. Evidências
| # | Pergunta | Onde |
|---|---|---|
| 14.1 | Cada achado, controle e regra crítica tem o trecho de código que o comprova? | 15, 99 |
| 14.2 | As evidências ainda batem com o código no commit analisado? | 99 |
| 14.3 | Em que modo as evidências foram extraídas (script, git, leitura manual) e em que modo de confidencialidade? | 01, 99 |

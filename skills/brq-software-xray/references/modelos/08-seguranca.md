---
xray_versao: "1.0"
sistema: "<nome do sistema>"
documento: "08-seguranca"
titulo: "Segurança"
commit: "<hash>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo", "documentos", "git"]
ids: []
confianca: "alta | media | baixa"
resumo: "Autenticação, autorização, proteção de dados, achados de segurança e LGPD."
---

Segurança do sistema **<nome>**.

## Resumo
| Severidade | Quantidade |
|---|---|
| Crítica | |
| Alta | |
| Média | |
| Baixa | |

Critério: Crítica = exploração direta com impacto grave (ex.: chave privada exposta, SQL injection em
ponto público); Alta = segredo no código, falta de autenticação, injeção possível; Média = configuração
insegura, criptografia fraca; Baixa = boas práticas ausentes.

## Autenticação
<como funciona, onde; senhas armazenadas como? hash/algoritmo>

## Autorização
<perfis, verificação por tela/endpoint, lacunas>

## Proteção de dados
<criptografia em trânsito e repouso, máscara, logs com dados sensíveis>

## Achados
### SEG-001 [ALTA] <título>
- **Onde:** `arquivo:linha`
- **O quê:** <descrição; segredos mascarados>
- **Referência:** OWASP <A0x> / CWE-<n>
- **Impacto:** <…>
- **Correção sugerida:** <…>

## Segredos e configuração sensível
| Local | Tipo | Valor mascarado |
|---|---|---|

## LGPD
<dados pessoais tratados (ver 04-dados), consentimento, retenção, anonimização, registro de acesso>

## Dependências com risco conhecido
<referência a DEP-xxx em 12-dependencias-licencas.md>

## Falsos positivos descartados
| Indício | Onde | Por que foi descartado |
|---|---|---|

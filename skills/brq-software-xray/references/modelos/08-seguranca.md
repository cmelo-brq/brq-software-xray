---
xray_versao: "1.1"
sistema: "<nome do sistema>"
documento: "08-seguranca"
titulo: "Segurança"
commit: "<hash>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo", "documentos", "git"]
ids: []
confianca: "alta | media | baixa"
resumo: "Controles de segurança existentes, achados de segurança, segredos e LGPD, todos com evidência de código."
---

Segurança do sistema **<nome>**.

## Resumo
| Severidade | Quantidade |
|---|---|
| Crítica | |
| Alta | |
| Média | |
| Baixa | |

Controles existentes catalogados (CTL): <n>. Achados (SEG): <n>.

Critério: Crítica = exploração direta com impacto grave (ex.: chave privada exposta, SQL injection em
ponto público); Alta = segredo no código, falta de autenticação, injeção possível; Média = configuração
insegura, criptografia fraca; Baixa = boas práticas ausentes.

## Controles existentes
Tudo o que o sistema **faz** para se proteger, com a prova. Um relatório de segurança precisa mostrar o que
está certo, não só o que está errado. Controle esperado e não encontrado vira achado SEG (com EVD tipo `ausencia`).

| ID | Controle | Categoria (autenticação, autorização, senha, criptografia, validação, sessão, CORS/headers, auditoria, mascaramento) | Como é feito | Abrangência (onde se aplica / onde falta) | Evidência |
|---|---|---|---|---|---|

### CTL-001 <nome>
- **Como funciona:** <mecanismo, biblioteca, algoritmo, parâmetros (ex.: bcrypt custo 10)>
- **Onde se aplica:** <API-xxx, telas, módulos>
- **Onde não se aplica:** <exceções encontradas, ou "aplicado em todos os pontos verificados">
- **Evidência:** EVD-xxx

## Autenticação
<como funciona, onde; senhas armazenadas como? hash/algoritmo> — CTL-xxx / SEG-xxx

## Autorização
<perfis, verificação por tela/endpoint, lacunas> — CTL-xxx / SEG-xxx

## Proteção de dados
<criptografia em trânsito e repouso, máscara, logs com dados sensíveis> — CTL-xxx / SEG-xxx

## Achados
### SEG-001 [ALTA] <título>
- **Onde:** `arquivo:linha`
- **O quê:** <descrição; segredos mascarados>
- **Caminho de exploração:** <de onde vem o dado controlado pelo atacante até o ponto vulnerável;
  condições necessárias (precisa estar autenticado? qual perfil?)>
- **Evidência:** EVD-xxx (entrada) · EVD-yyy (ponto vulnerável) — para ausência de controle, EVD tipo `ausencia`
- **Referência:** OWASP <A0x> / CWE-<n>
- **Impacto:** <…>
- **Correção sugerida:** <…>

## Segredos e configuração sensível
| Local | Tipo | Valor mascarado | Evidência |
|---|---|---|---|

## LGPD
<dados pessoais tratados (ver 04-dados), consentimento, retenção, anonimização, registro de acesso> — Evidência: EVD-xxx

## Dependências com risco conhecido
<referência a DEP-xxx em 12-dependencias-licencas.md>

## Falsos positivos descartados
| Indício | Onde | Por que foi descartado | Evidência |
|---|---|---|---|

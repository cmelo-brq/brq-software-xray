---
xray_versao: "1.1"
sistema: "<nome do sistema>"
documento: "10-testes"
titulo: "Testes"
commit: "<hash>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo", "documentos", "git"]
ids: []
confianca: "alta | media | baixa"
resumo: "Testes existentes, tipos, execução, cobertura estimada e lacunas."
---

Testes do sistema **<nome>**.

## Resumo
- Há testes automatizados? <sim/não>
- Frameworks: <…>
- Quantidade: <arquivos / casos>
- Como executar: <comando>
- Rodam no CI? <sim/não> — Evidência: EVD-xxx (etapa do pipeline ou busca do tipo ausencia)
- Exemplo de teste existente: EVD-xxx · Sem testes: EVD-xxx (tipo ausencia, com a busca feita)

## Inventário
| Tipo (unitário, integração, e2e, carga, manual) | Quantidade | Local | O que cobre |
|---|---|---|---|

## Cobertura estimada por módulo
| Módulo | Tem testes? | Áreas cobertas | Regras críticas sem teste |
|---|---|---|---|

## Qualidade dos testes
<asserções reais ou só execução, dados de teste, testes quebrados ou desativados>

## Lacunas

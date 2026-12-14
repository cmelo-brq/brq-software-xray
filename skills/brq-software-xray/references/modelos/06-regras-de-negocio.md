---
xray_versao: "1.1"
sistema: "<nome do sistema>"
documento: "06-regras-de-negocio"
titulo: "Regras de negócio"
commit: "<hash>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo", "documentos", "git"]
ids: []
confianca: "alta | media | baixa"
resumo: "Catálogo de regras de negócio com pseudocódigo e evidência."
---

Regras de negócio do sistema **<nome>**.

## Índice
| ID | Regra | Módulo | Criticidade (alta/média/baixa) |
|---|---|---|---|

## RN-001 <nome da regra>
- **O que é:** <explicação de negócio em 1–3 frases>
- **Onde:** `caminho/arquivo:linha-linha`
- **Evidência:** EVD-xxx (trecho original; obrigatório para criticidade alta e média)
- **Gatilho:** <quando é aplicada>
- **Entradas / saídas:** <…>
- **Parâmetros:** <constantes, tabelas de parâmetro>
- **Usada por:** <API-xxx, FLX-xxx, JOB-xxx>

```pseudo
<lógica fiel ao código>
```

- **Observações:** <regra duplicada em outro lugar, regra hardcoded, divergência com documento (DIV-xxx)>

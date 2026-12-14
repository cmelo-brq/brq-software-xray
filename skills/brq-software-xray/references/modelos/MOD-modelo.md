---
xray_versao: "1.1"
sistema: "<nome do sistema>"
documento: "modulos/MOD-001-<nome>"
titulo: "Módulo <nome>"
commit: "<hash>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo"]
ids: ["MOD-001", "CMP-001"]
confianca: "alta | media | baixa"
resumo: "Responsabilidade do módulo em uma frase."
---

Módulo **MOD-001 <nome>** do sistema **<nome>**, analisado no commit `<hash curto>`.

## Responsabilidade
## Localização
<pastas, projetos, quantidade de arquivos e linhas>

## Dependências
- Usa: <MOD-xxx, DEP-xxx, INT-xxx>
- É usado por: <MOD-xxx>

## Componentes
| ID | Componente | Tipo | Responsabilidade | Evidência |
|---|---|---|---|---|

### CMP-001 <nome>
- **Faz:** <comportamento>
- **Entradas / saídas:** <…>
- **Efeitos colaterais:** <grava ENT-xxx, envia INT-xxx, gera arquivo>
- **Erros tratados:** <…>
- **Chamado por / chama:** <…>
- **Evidência:** EVD-xxx

```pseudo
<lógica, se for núcleo do negócio>
```

## Dados que manipula
| Entidade | Lê | Grava | Apaga |
|---|---|---|---|

## Regras de negócio deste módulo
<RN-xxx com nome>

## Pontos expostos e integrações
<API-xxx, INT-xxx>

## Código de apoio e repetitivo
<lista resumida: "15 DTOs em …", "telas CRUD em …">

## Testes deste módulo
## Observações
<problemas, riscos, partes difíceis de entender>

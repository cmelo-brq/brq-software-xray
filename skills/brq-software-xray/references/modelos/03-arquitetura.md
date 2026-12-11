---
xray_versao: "1.0"
sistema: "<nome do sistema>"
documento: "03-arquitetura"
titulo: "Arquitetura"
commit: "<hash>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo", "documentos", "git"]
ids: []
confianca: "alta | media | baixa"
resumo: "Estilo arquitetural, camadas, módulos, componentes, comunicação e decisões observadas."
---

Arquitetura do sistema **<nome>**, analisado no commit `<hash curto>`.

## Estilo arquitetural
<monólito, monólito modular, cliente-servidor, camadas, MVC, microsserviços, SOA, batch, hexagonal…> — evidência.

## Visão de componentes
```mermaid
flowchart TB
  UI[Interface] --> APP[Aplicação] --> DB[(Banco)]
```

## Camadas
| Camada | Responsabilidade | Onde fica | Observação (respeita a separação?) |
|---|---|---|---|

## Módulos
| ID | Módulo | Caminho | Responsabilidade | Depende de |
|---|---|---|---|---|

## Pontos de entrada
| Entrada | Tipo (main, servidor web, tela inicial, job, trigger) | Evidência |
|---|---|---|

## Comunicação entre componentes
<chamadas diretas, HTTP, filas, banco compartilhado, arquivos, RPC…>

## Padrões e decisões observadas
| Decisão / padrão | Onde | Consequência observada |
|---|---|---|

## Configuração e acoplamentos
<configuração externa ou hardcoded, acoplamento a plataforma, banco ou fornecedor>

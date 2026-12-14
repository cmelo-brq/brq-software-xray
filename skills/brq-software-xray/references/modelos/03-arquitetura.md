---
xray_versao: "1.1"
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
<monólito, monólito modular, cliente-servidor, camadas, MVC, microsserviços, SOA, batch, hexagonal…>
- **Evidência:** EVD-xxx (trecho que mostra o estilo: ponto de entrada, injeção de dependências, chamada entre camadas)

## Visão de componentes
```mermaid
flowchart TB
  UI[Interface] --> APP[Aplicação] --> DB[(Banco)]
```

## Camadas
| Camada | Responsabilidade | Onde fica | Observação (respeita a separação?) | Evidência |
|---|---|---|---|---|

## Módulos
| ID | Módulo | Caminho | Responsabilidade | Depende de |
|---|---|---|---|---|

## Pontos de entrada
| Entrada | Tipo (main, servidor web, tela inicial, job, trigger) | Evidência |
|---|---|---|

## Comunicação entre componentes
<chamadas diretas, HTTP, filas, banco compartilhado, arquivos, RPC…> — Evidência: EVD-xxx

## Padrões e decisões observadas
| Decisão / padrão | Onde | Consequência observada | Evidência |
|---|---|---|---|

## Configuração e acoplamentos
<configuração externa ou hardcoded, acoplamento a plataforma, banco ou fornecedor> — Evidência: EVD-xxx

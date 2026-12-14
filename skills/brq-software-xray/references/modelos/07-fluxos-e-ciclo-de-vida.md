---
xray_versao: "1.1"
sistema: "<nome do sistema>"
documento: "07-fluxos-e-ciclo-de-vida"
titulo: "Fluxos e ciclo de vida"
commit: "<hash>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo", "documentos", "git"]
ids: []
confianca: "alta | media | baixa"
resumo: "Jornadas ponta a ponta, estados das entidades, processos automáticos e tratamento de erros."
---

Fluxos, ciclo de vida e processos automáticos do sistema **<nome>**.

## Fluxos principais
| ID | Fluxo | Início | Fim | Módulos |
|---|---|---|---|---|

## FLX-001 <nome>
```mermaid
sequenceDiagram
  Usuario->>Tela: ação
  Tela->>Servico: chamada
  Servico->>Banco: grava
```
Passo a passo:
1. <passo> — `arquivo:linha` — regras RN-xxx
2. …

Caminhos de erro: <o que acontece quando cada passo falha>

## Ciclo de vida das entidades
### ENT-001 <nome>
```mermaid
stateDiagram-v2
  [*] --> Criado
  Criado --> Pago: pagamento confirmado
```
| Transição | Gatilho | Regra | Evidência |
|---|---|---|---|

## Processos automáticos
| ID | Processo | Tipo (agendado, lote, fila, trigger) | Frequência / gatilho | O que faz | Evidência (EVD do agendamento/gatilho) |
|---|---|---|---|---|---|

## Tratamento de erros e recuperação
<padrão de exceções, novas tentativas, compensação, transações, logs de erro> — Evidência: EVD-xxx

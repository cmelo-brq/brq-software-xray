---
xray_versao: "1.1"
sistema: "<nome do sistema>"
documento: "04-dados"
titulo: "Dados"
commit: "<hash>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo", "documentos", "git"]
ids: []
confianca: "alta | media | baixa"
resumo: "Bancos, entidades, relacionamentos, acesso a dados, procedures e dados pessoais."
---

Modelo e acesso a dados do sistema **<nome>**.

## Armazenamentos
| Tipo | Produto e versão | Uso | Evidência |
|---|---|---|---|

## Entidades
| ID | Entidade / tabela | Descrição | Campos-chave | Módulos que usam | Evidência |
|---|---|---|---|---|---|

## Relacionamentos
```mermaid
erDiagram
  CLIENTE ||--o{ PEDIDO : faz
```

## Detalhe das entidades centrais
### ENT-001 <nome>
- **Evidência:** EVD-xxx (DDL, mapeamento ORM ou migration)

| Campo | Tipo | Significado | Obrigatório | Dado pessoal? |
|---|---|---|---|---|

## Acesso a dados
<ORM, SQL embutido, procedures, DAO; transações; quem lê e quem grava cada entidade> — Evidência: EVD-xxx

## Lógica no banco
| Objeto (procedure, trigger, view, job) | O que faz | Evidência |
|---|---|---|

## Migrations e versionamento do esquema
## Dados pessoais e sensíveis (LGPD)
| Entidade.campo | Tipo de dado | Protegido? (criptografia, máscara) | Evidência |
|---|---|---|---|

## Portabilidade
<recursos proprietários do banco usados, facilidade de extrair os dados>

---
xray_versao: "1.1"
sistema: "<nome do sistema>"
documento: "05-interfaces-integracoes"
titulo: "Interfaces e integrações"
commit: "<hash>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo", "documentos", "git"]
ids: []
confianca: "alta | media | baixa"
resumo: "O que o sistema expõe (APIs, telas, arquivos) e o que consome de terceiros."
---

Interfaces expostas e integrações do sistema **<nome>**.

## Resumo
- Expõe API? <sim/não, tipo>
- Interface com usuário? <web, desktop, terminal, nenhuma>
- Integrações externas: <quantidade>

## Pontos expostos
| ID | Tipo (REST, SOAP, gRPC, tela, transação, arquivo de saída, evento) | Método / identificador | Rota / nome | Autenticação | Descrição | Evidência |
|---|---|---|---|---|---|---|

### API-001 <nome>
- Entrada: <parâmetros, corpo, formato>
- Saída: <retorno, códigos de erro>
- Regras aplicadas: <RN-xxx>
- Componentes envolvidos: <CMP-xxx>
- Evidência: EVD-xxx (definição da rota/serviço/tela e verificação de autenticação, se houver)

## Integrações consumidas
| ID | Sistema / serviço | Protocolo | Direção | Para quê | Tratamento de falha | Evidência |
|---|---|---|---|---|---|---|

## Arquivos e lotes trocados
| Arquivo / layout | Direção | Formato | Frequência | Evidência |
|---|---|---|---|---|

## Contratos e especificações
<OpenAPI, WSDL, layouts documentados>

## Facilidade de integração
Fatos que ajudam a avaliar a assimilação no ecossistema de outra empresa: padrões usados (REST/JSON,
SOAP, arquivos posicionais), suporte a SSO/OAuth, versionamento de API, configuração externa de URLs,
acoplamento a sistemas específicos.

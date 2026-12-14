---
xray_versao: "1.1"
sistema: "<nome do sistema>"
documento: "15-evidencias"
titulo: "Evidências"
commit: "<hash>"
gerado_em: "AAAA-MM-DD"
fontes: ["codigo", "documentos", "git"]
ids: []
confianca: "alta"
resumo: "Catálogo de evidências (EVD): trechos literais de código, configuração e documentos que comprovam as afirmações da base."
---

Evidências da base X-Ray do sistema **<nome>**, analisado no commit `<hash curto>`.
Modo de evidência: `<completa | referencia>`. Extraídas por: `<script | git | leitura-manual>`.

> Com Python disponível, este arquivo é **gerado** por `inventario.py montar-evidencias` a partir de
> `_apoio/evidencias.json` — não edite à mão. Sem Python, escreva-o seguindo exatamente este formato.

## Índice
| ID | Tipo | Onde | Comprova | Citado por | Módulo |
|---|---|---|---|---|---|

## EVD-001 <o que comprova, em poucas palavras>
- **Tipo:** codigo
- **Onde:** `src/caminho/Arquivo.java:40-52`
- **Commit:** `<hash>`
- **Link:** <permalink, se houver remoto>
- **Comprova:** <uma frase>
- **Citado por:** SEG-001, RN-003
- **Módulo:** MOD-001
- **Extraído por:** script

```java
   40  <linha 40 exatamente como no arquivo>
   41  <linha 41>
```

## EVD-002 <ausência de autenticação no endpoint X>
- **Tipo:** ausencia
- **Busca:** `grep -rnE "@PreAuthorize|@Secured|authorize" src/`
- **Escopo:** `src/` — arquivos .java (412 arquivos)
- **Resultado:** 0 ocorrências
- **Comprova:** <uma frase>
- **Citado por:** SEG-002
- **Módulo:** MOD-001
- **Extraído por:** script

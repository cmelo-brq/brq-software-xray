# Guia de leitura de código legado

Onde procurar pontos de entrada, dados, regras e configuração em cada tecnologia. Use a seção da
tecnologia encontrada no inventário. Sistemas legados costumam misturar várias: leia todas as que se aplicam.

---

## Princípios gerais
- **Comece pelos pontos de entrada** (programa principal, telas iniciais, jobs, endpoints) e siga as chamadas.
- **A regra de negócio pode estar em qualquer lugar:** em telas (eventos de botão), em procedures do banco,
  em arquivos de configuração ou em tabelas de parâmetros. Procure nos quatro.
- **Código gerado** (designers, proxies, WSDL, ORM) é listado, não analisado linha a linha.
- **Comentários e cabeçalhos antigos** contam a história: autor, data, número de chamado e motivo da alteração.
  Registre os relevantes em `14-documentacao-e-divergencias`.
- **Arquivos binários** (DLL, JAR, OCX, EXE) não são lidos: registre nome, versão (se aparecer) e a lacuna `LAC-xxx`.
- **Codificação:** fontes antigas podem estar em Latin-1/Windows-1252 ou EBCDIC. Se o texto vier corrompido,
  registre a lacuna em vez de adivinhar.

---

## COBOL (mainframe e afins)
- **Estrutura:** `IDENTIFICATION`, `ENVIRONMENT` (arquivos: `SELECT … ASSIGN`), `DATA` (`FILE SECTION`,
  `WORKING-STORAGE`, `LINKAGE`), `PROCEDURE` (parágrafos e seções).
- **Copybooks** (`COPY nome`, arquivos `.cpy`/`.cob`/`.CBL`): são os layouts de registros. Viram entidades `ENT-` em `04-dados`.
- **Entrada e orquestração:** JCL (`//JOB`, `//STEP EXEC PGM=`, `//DD`) mostra a ordem dos programas e os arquivos. Cada job vira um `JOB-`.
- **Online:** CICS (`EXEC CICS … END-EXEC`, mapas BMS) ou IMS; transações viram `API-` do tipo "transação".
- **Banco:** `EXEC SQL … END-EXEC` (DB2), arquivos VSAM/sequenciais.
- **Regras:** `EVALUATE`, `IF`, `COMPUTE` em `PROCEDURE DIVISION`. Atenção a `PIC` (tamanho, decimais, sinal) e a `ROUNDED`.
- **Chamadas:** `CALL 'PROGRAMA' USING …`.

## Delphi / Object Pascal
- **Entrada:** arquivo `.dpr` (programa) → `Application.CreateForm` → formulário principal.
- **Telas:** `.pas` + `.dfm`. Eventos (`OnClick`, `OnExit`, `BeforePost`) costumam conter regra de negócio.
- **Dados:** `TDataModule` com `TQuery`, `TADOQuery`, `TFDQuery`, `TClientDataSet`; SQL na propriedade `SQL.Text` (às vezes dentro do `.dfm`).
- **Configuração:** arquivos `.ini` (`TIniFile`), registro do Windows (`TRegistry`).
- **Componentes de terceiros:** `uses` com units externas, pacotes `.bpl`/`.dcu` sem fonte — registre como `DEP-`.

## Visual Basic 6 / VBA / ASP clássico
- **VB6:** projeto `.vbp` → `Startup` (`Sub Main` ou formulário). Formulários `.frm`, módulos `.bas`, classes `.cls`.
- **Dados:** ADO (`ADODB.Connection`, `Recordset`), SQL concatenado em strings (risco de injeção).
- **Componentes:** `Reference=` e `Object=` no `.vbp` (DLLs/OCX COM) — registre como `DEP-`.
- **ASP clássico:** `.asp` com `<% %>`, `Request.Form`/`Request.QueryString` (entrada), `Server.CreateObject`, `#include`.
- **VBA:** macros em planilhas e documentos — liste os arquivos e registre se o conteúdo não puder ser extraído.

## PL/SQL, T-SQL e lógica no banco
- **Objetos:** `CREATE [OR REPLACE] PROCEDURE|FUNCTION|PACKAGE|TRIGGER|VIEW`, jobs (`DBMS_SCHEDULER`, SQL Agent).
- Packages costumam concentrar regras: trate cada package relevante como componente `CMP-` e as regras como `RN-`.
- **Triggers** são lógica escondida: registre todas em `04-dados` e os efeitos em `07-fluxos`.
- **Esquema:** scripts DDL, migrations, dumps. Chaves estrangeiras definem os relacionamentos do diagrama.

## Java antigo (J2EE, Struts, EJB, Spring XML)
- **Entrada:** `web.xml` (servlets, filtros, mapeamentos), `struts-config.xml` (actions), `ejb-jar.xml`, `applicationContext.xml`.
- **Camadas:** Action/Servlet → Service/EJB → DAO; JSP como tela.
- **Dados:** JDBC direto, Hibernate (`*.hbm.xml`), JPA (`persistence.xml`, `@Entity`).
- **Build:** Ant (`build.xml`), Maven (`pom.xml`); JARs soltos em `lib/` ou `WEB-INF/lib` são dependências sem gerenciador.
- **Servidor:** WebLogic, WebSphere, JBoss, Tomcat — configurações específicas indicam acoplamento.

## .NET Framework antigo (WebForms, WCF, WinForms)
- **Entrada:** `Global.asax`, `Web.config`/`App.config` (connection strings, `appSettings`, bindings WCF), `Program.cs`.
- **WebForms:** `.aspx` + code-behind `.aspx.cs`/`.vb`; eventos `Page_Load`, `Button_Click` com regras.
- **WCF:** `.svc`, `[ServiceContract]`, `[OperationContract]` → pontos `API-` do tipo SOAP.
- **Dados:** ADO.NET (`SqlCommand`), DataSets tipados (`.xsd`), Entity Framework (`.edmx`).
- **Dependências:** `packages.config`, referências a DLLs em `lib/` ou no GAC.

## PHP antigo
- **Entrada:** `index.php`, includes (`include`/`require`), frameworks antigos (CodeIgniter, Zend 1, CakePHP).
- **Dados:** `mysql_*` (obsoleto), `mysqli`, PDO; SQL concatenado com `$_GET`/`$_POST` (risco de injeção).
- **Configuração:** `config.php`, `.htaccess`.

## Progress/OpenEdge, Natural/Adabas, RPG (AS/400), Clipper/xBase, Oracle Forms
- Identifique: programa principal, telas, acesso a dados e a forma como os programas se chamam.
- **Oracle Forms/Reports:** `.fmb`/`.rdf` são binários. Se houver exportação texto (`.fmt`, `.xml`), leia; senão, registre a lacuna.
- **RPG:** especificações F (arquivos), D (dados), C (cálculo); DDS para arquivos e telas.
- Se a tecnologia for desconhecida, descreva o que for possível observar e registre a limitação.

## Front-ends web antigos
- jQuery, AngularJS 1.x, Backbone, JSF, GWT: identifique rotas e telas, chamadas ao backend (`$.ajax`, `$http`) e regras no cliente.
- Bibliotecas JavaScript copiadas no repositório (`jquery-1.x.min.js`) são dependências com versão — registre como `DEP-` e verifique a idade.

## Sistemas modernos
Para stacks atuais (Node, Python, Java/Spring Boot, .NET Core, Go etc.) siga a mesma lógica: manifestos
de dependência, ponto de entrada, rotas e controladores, serviços, repositórios e ORM, configuração por
ambiente, testes e CI.

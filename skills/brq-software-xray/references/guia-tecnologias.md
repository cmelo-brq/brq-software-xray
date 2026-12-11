# Guia de leitura por tecnologia

Onde procurar pontos de entrada, dados, regras e configuração em cada tecnologia. A skill serve para
**qualquer software**: moderno ou legado, monólito ou microsserviços, web, mobile, desktop, batch ou
biblioteca. Use as seções das tecnologias encontradas no inventário. É comum um sistema misturar várias
(ex.: front-end React + API .NET + procedures no banco): leia todas as que se aplicam.

Se a tecnologia não estiver aqui, aplique os princípios gerais: entrada → camadas → dados → configuração.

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

# Tecnologias legadas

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

---

# Tecnologias atuais

## Node.js / TypeScript (Express, NestJS, Fastify, Next.js)
- **Entrada:** `package.json` (`main`, `scripts.start`), `server.ts`/`main.ts`/`index.js`; NestJS: `main.ts` → `AppModule`.
- **Rotas:** `app.get/post…`, `router.*`, decorators `@Controller`/`@Get`; Next.js: pastas `pages/api` e `app/**/route.ts`.
- **Camadas:** controller → service → repository; módulos NestJS (`@Module`) costumam ser os `MOD-`.
- **Dados:** Prisma (`schema.prisma`), TypeORM (`@Entity`), Sequelize, Mongoose (schemas), Knex (migrations).
- **Configuração:** `.env`, `process.env.*`, `config/`; validação de env (zod, joi).
- **Testes e build:** Jest, Vitest, Mocha, Cypress, Playwright; `tsconfig.json`, bundlers (webpack, vite).

## Python (Django, Flask, FastAPI, scripts e dados)
- **Entrada:** `manage.py`, `wsgi.py`/`asgi.py`, `app.py`, `main.py`, `__main__.py`, `pyproject.toml` (`[project.scripts]`).
- **Rotas:** Django `urls.py` → `views.py`; Flask `@app.route`; FastAPI `@app.get` / `APIRouter`.
- **Dados:** Django ORM (`models.py`, `migrations/`), SQLAlchemy (models, Alembic), consultas SQL diretas.
- **Assíncrono e jobs:** Celery (`tasks.py`), RQ, APScheduler, Airflow (`dags/`).
- **Dados e ML:** notebooks (`.ipynb`), pipelines pandas/Spark, modelos treinados (arquivos binários = lacuna ou `DEP-`).
- **Testes:** pytest (`conftest.py`, `test_*.py`), unittest.

## Java / Kotlin moderno (Spring Boot, Quarkus, Micronaut)
- **Entrada:** classe com `@SpringBootApplication` / `main`; `application.yml`/`application.properties` (perfis por ambiente).
- **Rotas:** `@RestController`, `@GetMapping`…; JAX-RS `@Path`; clientes Feign (`@FeignClient`) = `INT-`.
- **Camadas:** controller → service → repository (`JpaRepository`); pacotes por domínio costumam ser os `MOD-`.
- **Dados:** JPA `@Entity`, Flyway/Liquibase (`db/migration`), MyBatis (XML mappers).
- **Mensageria:** `@KafkaListener`, `@RabbitListener`, `@Scheduled` = `JOB-`.
- **Segurança:** Spring Security (`SecurityFilterChain`, `@PreAuthorize`).
- **Testes e build:** JUnit 5, Mockito, Testcontainers; Maven/Gradle.

## .NET moderno (ASP.NET Core, Worker Services, Blazor, MAUI)
- **Entrada:** `Program.cs` (minimal hosting), `Startup.cs` em versões 3.x/5; `.sln` e `.csproj` definem os projetos (geralmente os `MOD-`).
- **Rotas:** controllers `[ApiController]`, `[HttpGet]`, minimal APIs `app.MapGet`; gRPC `.proto`; SignalR hubs.
- **Camadas:** comuns Clean Architecture / DDD (`Domain`, `Application`, `Infrastructure`, `Api`); MediatR (handlers = casos de uso).
- **Dados:** Entity Framework Core (`DbContext`, `Migrations/`), Dapper.
- **Jobs:** `BackgroundService`, Hangfire, Quartz.
- **Configuração:** `appsettings.json` + `appsettings.{Ambiente}.json`, user secrets, Key Vault.
- **Testes:** xUnit, NUnit, MSTest, Moq, FluentAssertions.

## Go
- **Entrada:** `cmd/<app>/main.go`; `internal/` e `pkg/` organizam os módulos.
- **Rotas:** `net/http` (`HandleFunc`), Gin, Echo, Fiber, chi; gRPC (`.proto`).
- **Dados:** `database/sql`, sqlx, GORM; migrations (golang-migrate).
- **Testes:** `_test.go`, testify.

## Outras linguagens de backend
- **PHP moderno (Laravel, Symfony):** `routes/*.php`, controllers, Eloquent/Doctrine, `database/migrations`, `.env`.
- **Ruby on Rails:** `config/routes.rb`, `app/controllers`, `app/models` (ActiveRecord), `db/migrate`, `db/schema.rb`.
- **Rust:** `src/main.rs`, Actix/Axum (rotas), Diesel/SQLx; `Cargo.toml`.
- **Elixir/Phoenix:** `router.ex`, contexts (são os módulos de domínio), Ecto schemas e migrations.

## Front-end (React, Angular, Vue, Svelte)
- **Entrada:** `main.tsx`/`index.tsx`, `main.ts` + `app.module.ts`/`app.config.ts` (Angular), `main.js` (Vue).
- **Telas:** rotas (`react-router`, `app-routing.module.ts`, `vue-router`, pastas `app/`/`pages/` em Next/Nuxt) viram `API-` do tipo tela.
- **Estado e regras no cliente:** Redux, Zustand, NgRx, Pinia, hooks e services. Registre as regras de negócio duplicadas no front.
- **Chamadas ao backend:** `fetch`, axios, `HttpClient`, GraphQL clients — ligam telas às `API-` do backend.
- **Segurança:** armazenamento de token (localStorage × cookie), rotas protegidas, dados sensíveis expostos no bundle.

## Mobile (Android, iOS, Flutter, React Native)
- **Android:** `AndroidManifest.xml` (activities, permissões), Kotlin/Java, Gradle; Room (dados locais).
- **iOS:** `Info.plist`, Swift/Objective-C, Xcode project; Core Data.
- **Flutter:** `lib/main.dart`, `pubspec.yaml`; **React Native:** `App.tsx`, `package.json`.
- Registre permissões, armazenamento local de dados pessoais, chamadas de API e integrações nativas (push, pagamento).

## Microsserviços e sistemas distribuídos
- Cada serviço é um `MOD-`; descreva o contrato entre eles (REST, gRPC, eventos) em `05-interfaces-integracoes`.
- Procure: API gateway, service discovery, mensageria (Kafka, RabbitMQ, SQS, Service Bus), sagas e compensações, banco por serviço.
- Monte o mapa de dependências entre serviços em `03-arquitetura` (diagrama Mermaid).

## Nuvem, serverless e infraestrutura como código
- **Containers:** `Dockerfile`, `docker-compose.yml`, manifests Kubernetes, Helm charts.
- **IaC:** Terraform (`.tf`), CloudFormation/SAM, Bicep/ARM, Pulumi, CDK — descrevem a infra real: registre em `11-infra-operacao`.
- **Serverless:** `serverless.yml`, funções Lambda/Azure Functions/Cloud Functions: cada função é um ponto de entrada (`API-` ou `JOB-`).
- **Serviços gerenciados** usados (filas, storage, bancos, IA) são `DEP-` e indicam acoplamento a fornecedor.

## Dados e analytics
- Pipelines (Airflow, dbt, Spark, Data Factory, Glue), notebooks e SQL analítico: trate cada pipeline como `FLX-`/`JOB-` e cada modelo dbt/tabela como `ENT-`.

## Plataformas low-code e pacotes
- Salesforce (Apex, metadata), SAP (ABAP), OutSystems, Power Platform, WordPress/plugins: identifique o que é customização
  (analise) e o que é a plataforma (registre como `DEP-`).

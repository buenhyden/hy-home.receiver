---
title: "Purpose Reference: Service"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Purpose Reference: Service

## Purpose

A long-running process that serves requests (HTTP, gRPC, queue consumer). Its contract is the
API schema plus operational behaviour (config, health, logs, shutdown).

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when intake records the purpose `service`. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.

### Recommended tree (generic, ports-and-adapters flavour)
```
<root>/
  <manifest>  README.md  Dockerfile  .env.example (no secrets)
  src/
    main / entry        # composition root: build config, wire adapters, start server
    config              # typed settings loaded from env (12-factor), validated at startup
    api/ (or http/)     # transport: routes, request/response DTOs, auth middleware
    domain/             # entities, value objects, use-case services, ports (interfaces)
    infra/              # adapters: db repositories, external clients, queues, migrations glue
  migrations/           # schema migrations (tool-specific)
  tests/
    unit/               # domain + api with fakes, no I/O
    integration/        # real db/queue via containers; api end-to-end through test client
  api/openapi.yaml      # if contract-first (optional)
```

### Layering and dependency direction
- `api -> domain <- infra`. `main` depends on all three and wires them together.
- `domain` imports no framework, ORM or HTTP client. It defines ports (interfaces) that `infra` implements.
  This is hexagonal / ports-and-adapters [V1].
- DTOs stay in `api`. Persistence models stay in `infra`. Map them to domain types at the boundary.
- Config is read once, in `config`, from environment variables [V2]. Inject it everywhere else.
  Fail fast on invalid config.
- Small services can merge `domain` and `api` into feature folders
  (`src/<feature>/{routes,service,repo}`). Keep the import direction even then.

### Tests
- Unit: domain services with in-memory fakes of the ports. Route handlers with stubbed services.
- Integration: real database and broker through ephemeral containers. One HTTP test client per suite.
- Contract: validate responses against the OpenAPI schema when one exists.
- Mark integration tests so the default local run stays fast. CI runs both.

### Config, lint, format placement
- Lint, format and type config at the service root (or inherited from the monorepo root).
- Type-checking is strict. Typed lint rules for async misuse matter here
  (TS `no-floating-promises`, Ruff `ASYNC`, clippy `await_holding_lock`).
- Keep the secret-free `.env.example` in git. Real `.env*` files are git-ignored.

### Anti-patterns
- Business logic in route handlers or ORM models ("fat controllers"). Domain importing the framework.
- `os.environ` / `process.env` read all over the codebase. Defaults that hide missing production config.
- Unit tests hitting a real DB. Integration tests sharing mutable state across tests.
- Folders by technical type only at large scale (`controllers/`, `models/`, `services/`) with
  cross-feature coupling. Prefer feature modules inside the layers.

### Stack matrix

| Concern | TypeScript (Node) | Python (FastAPI) | Rust (axum etc.) |
| --- | --- | --- | --- |
| Entry | `src/main.ts` (`module: nodenext`) | `src/<svc>/main.py`, `[tool.fastapi] entrypoint` [V3] | `src/main.rs` thin; logic in `lib.rs` or workspace crates |
| Routing | `src/api/routes/*` | `api/routers/*` with `APIRouter` + `include_router` [V3] | `api` module with `Router` |
| Config | zod/valibot-validated env | pydantic-settings | `serde` + `figment`/`config` |
| Domain | `src/domain` (no framework imports) | `domain/` (no `fastapi` import) | `<svc>-core` crate (no axum, no sqlx) |
| Tests | Vitest unit + integration (supertest or fetch) | pytest `tests/unit`, `tests/integration` (TestClient/httpx) | inline unit + `tests/` integration |
| Lint | ESLint+tseslint typed (or Biome) | Ruff default + `ASYNC`, `S` | clippy -D warnings |

#### JVM matrix (Java, Kotlin)

| Concern | Java (Spring Boot 4 / Quarkus 4) | Kotlin (Ktor 3 / Spring Boot 4) |
| --- | --- | --- |
| Entry | `@SpringBootApplication` class in the root package [V4] | Ktor `Application` modules via `EngineMain` + `application.yaml` [V5]; Spring `runApplication<App>()` |
| Routing | feature packages: `order/OrderController` | Ktor `fun Application.ordersModule()` / `Route` extensions per feature [V5] |
| Config | `@ConfigurationProperties` records, `application.yaml` | Ktor `ApplicationConfig`; Spring data-class properties |
| Domain | feature packages without web/JPA types; Spring Modulith to enforce boundaries [V4] | domain package with no Ktor/Spring imports [V5] |
| Tests | JUnit 6 + AssertJ; `integrationTest` suite with Testcontainers 2 | JUnit 6 or kotest; Ktor `testApplication`; MockK/SpringMockK |
| Lint | Error Prone + NullAway (Spring uses JSpecify) | detekt (+ `coroutines` rule set) |

Stack specifics live in the stack documents listed in the [Reference Index](../README.md).

### Sources
- [V1] https://alistair.cockburn.us/hexagonal-architecture/ (Alistair Cockburn, Ports and Adapters; concept source, undated), accessed 2026-12-15
- [V2] https://12factor.net/config (The Twelve-Factor App, III. Config, undated), accessed 2026-12-15
- [V3] https://fastapi.tiangolo.com/tutorial/bigger-applications/ (FastAPI 0.16x), accessed 2026-12-15
- [V4] https://docs.spring.io/spring-boot/reference/using/structuring-your-code.html (Spring Boot 4.2.0), accessed 2026-12-15
- [V5] https://ktor.io/docs/server-application-structure.html (Ktor 3.6.2), accessed 2026-12-15

### Applicability
HTTP/gRPC/worker services of any size. For a single-endpoint function (serverless), collapse
into `handler + domain` and skip `infra` until there is a second adapter.

### Review by
2027-06-15

### Refresh trigger
A major framework release (FastAPI 1.0, a new axum major, Node LTS change). Changes in the stack documents. Spring Boot 5, Ktor 4, Quarkus/Micronaut majors.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)

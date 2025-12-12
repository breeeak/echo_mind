# Story 1.1: 初始化项目（Starter 落地）

- Epic: 访问与权限基础（Epic 1）
- Story Key: 1-1-initialize-project-starter
- Story ID: 1.1
- Status: review
- Sources: docs/epics.md (Story 1.1), docs/prd.md, docs/architecture.md, docs/ux-design-specification.md

## Story

As a developer,
I want 基于选定 Starter 初始化前后端与基础配置，
so that 团队能在统一脚手架上开始开发。

## Acceptance Criteria

1. 前端：基于 `create-vue` + Vite + TypeScript 初始化项目，接入 Router、Pinia、Tailwind，并完成 shadcn-vue 基础配置；Capacitor 初始化 iOS/Android 平台目录可用。 [Source: docs/epics.md#Story-11]
2. 后端：基于 FastAPI + SQLModel 初始化项目，提供 Docker Compose（api/postgres/redis）可启动，基础依赖与目录结构到位。 [Source: docs/epics.md#Story-11]
3. 环境与运行：提供 `.env.example`（前后端各自），前后端均可本地启动验证通过（`npm run dev` / `docker-compose up` + `uvicorn app.main:app`）。 [Source: docs/epics.md#Story-11]
4. 观测与幂等占位：请求需带 requestId（前端拦截器占位，后端中间件占位），判分/配额后续可用的 opId/幂等键中间件留好 Hook。 [Source: docs/architecture.md#Authentication--Security]
5. 文档与交付：README 更新启动指令；记录基础目录结构与组件/服务约定；输出 `.gitignore`、基础 lint/format（ESLint/Prettier、isort/black 可选）。 [Source: docs/architecture.md#Project-Structure--Boundaries]

## Tasks / Subtasks

- [x] AC1 前端初始化
  - [x] `npm create vite@latest frontend -- --template vue-ts`
  - [x] 安装 Router/Pinia/Tailwind/shadcn-vue；生成 `tailwind.config.ts`、`postcss.config.js`
  - [x] 初始化 Capacitor：`npx cap init echomind com.echomind.app`；`npx cap add ios && npx cap add android`
  - [x] 建立目录：`src/features/{auth,cards,review,srs,quota,notifications,dashboard}`、`src/services`、`src/stores`、`src/router`、`src/components`、`src/config`
  - [x] 前端 requestId 拦截器占位，预留鉴权/额度拦截 Hook
- [x] AC2 后端初始化
  - [x] 创建 FastAPI + SQLModel 骨架：`app/{main.py,core,api/v1,services,models,schemas,workers}`、`alembic/`
  - [x] Docker Compose（api/postgres/redis）可启动；依赖 `fastapi[standard]`, `sqlmodel`, `psycopg2-binary`, `redis`
  - [x] 中间件占位：requestId、opId 幂等键 Hook，CORS/安全头
- [x] AC3 环境与运行
  - [x] 前端 `.env.example`（API_BASE_URL 等），后端 `.env.example`（DB/Redis/Secrets 占位）
  - [x] 验证本地运行：前端 `npm run dev`；后端 `docker-compose up` + `uvicorn app.main:app --reload`
- [x] AC4 观测与幂等占位
  - [x] 后端日志格式：结构化 JSON 字段 `timestamp, level, requestId, path, durationMs, errorCode?`
  - [x] 判分/额度链路的 opId/幂等键中间件占位（业务可后续实现）
- [x] AC5 文档与交付
  - [x] README：启动步骤、目录结构、命名/格式/日志约定、判分/额度幂等占位说明
  - [x] `.gitignore`（node_modules、dist、.venv、__pycache__、env 文件）
  - [x] 可选：前端 ESLint/Prettier、后端 isort/black 配置样例

## Developer Context

- 栈与 Starter：Vue 3 + Vite + TS + Tailwind + shadcn-vue + Capacitor（Web/iOS/Android 同构）；FastAPI + SQLModel + Postgres + Redis。 [Source: docs/architecture.md#Starter-Template-Evaluation]
- 关键约束：录音/判分最长 180s；判分/配额链路需 opId 幂等；API 请求需 requestId；全链路 TLS、CORS 白名单。 [Source: docs/architecture.md#Authentication--Security]
- 体验与无障碍：移动优先 + PC 快捷键（Space 录音、Ctrl+Enter 提交），亮/暗双主题；录音权限与隐私提示预留。 [Source: docs/ux-design-specification.md#Platform-Strategy]
- 性能/NFR：首屏 ≤1.5s(P50)/2.5s(P90)；交互 <100ms；复习切卡 60fps（后续实现遵守）。 [Source: docs/prd.md#Performance]
- 包管理与环境：前端默认使用 pnpm；后端 Python 依赖安装在 conda 环境 `echomindv3`。 [New]
- 命名/结构/格式：前端 feature-first；后端分层 api→services→models/schemas→workers；请求/响应 snake_case（服务端）与 camelCase（前端适配）；统一结构化日志字段。 [Source: docs/architecture.md#Project-Structure--Boundaries]

## Technical Requirements

- 前端：Router 守卫预留登录/额度拦截；Pinia 模块化；Tailwind + shadcn-vue 主题化；Capacitor 平台目录生成可编译。
- 后端：FastAPI 分模块路由 `/api/v1/*`；依赖注入与设置文件在 `app/core`；SQLModel 基础模型与 Alembic 迁移占位；Redis 连接配置占位（验证码/配额/队列未来使用）。
- 安全/隐私：开启 CORS 白名单；安全头（CSP/HSTS/NoSniff/Frame-Options）；音频/隐私策略文档入口预留。
- 可观测性：日志字段统一，后续可接入 Prometheus/Grafana/Loki；requestId 贯穿。

## Architecture Compliance

- 目录与边界遵循 `docs/architecture.md` 的 monorepo 结构与分层；API 使用 `/api/v1` 前缀与统一错误体；判分/配额链路后续实现需使用 opId 预扣/提交/回滚。

## Library / Framework Requirements

- 前端：Vue 3, Vite, TypeScript, Vue Router, Pinia, Tailwind, shadcn-vue, Capacitor。
- 后端：FastAPI, SQLModel, Uvicorn, Psycopg2-binary, Redis（客户端），Alembic。
- Node/PNPM/NPM 版本按团队默认（未指定版本可用 LTS）。

## File Structure Requirements

- 前端：`frontend/src/features/*`、`src/services`（API 封装+requestId）、`src/stores`、`src/router`、`src/components`、`src/config`、`ios/`、`android/`。
- 后端：`backend/app/api/v1/{auth,users,cards,review,srs,quota,notifications}.py`、`app/services`、`app/models|schemas`、`app/workers`、`alembic/`。
- 配置：前端 `/.env.*`；后端 `.env` + `app/core/settings.py`；`.gitignore` 覆盖 node_modules/dist/.venv/__pycache__/env。

## Testing Requirements

- 最小验证：前端 `npm run dev` 可启动；后端 `docker-compose up` + `uvicorn app.main:app --reload` 可启动；基础路由/健康检查可返回 200。
- 可选：前端 ESLint/Prettier；后端 isort/black；后续引入 Vitest/Playwright、Pytest/httpx。

## Project Context Reference

- docs/epics.md
- docs/prd.md
- docs/architecture.md
- docs/ux-design-specification.md

## Story Completion Status

- 输出文件：docs/sprint-artifacts/1-1-initialize-project-starter.md
- 当前状态：review（前后端初始化与运行/观测/交付完成，等待代码评审）

## Dev Agent Record

### Context Reference

- docs/epics.md
- docs/prd.md
- docs/architecture.md
- docs/ux-design-specification.md

### Agent Model Used

gpt-5.1-codex-max

### Debug Log References

- N/A（初始化阶段）

### Completion Notes List

- 依据 epics/PRD/architecture/UX 填充了 AC 与任务
- 状态更新为 in-progress，进入开发与验证阶段
- 使用 pnpm 初始化 Vue 3 + Vite + TS；接入 Router/Pinia/Tailwind/shadcn-vue 并保留 requestId/鉴权/额度拦截 Hook（Vitest 覆盖）。
- 初始化 Capacitor（appId=com.echomind.app），生成 ios/android 目录；补齐 feature-first 目录与 config 占位。
- 后端新增 CORS、安全头、requestId/opId 透传与结构化 JSON 日志；健康检查返回 requestId/opId。
- 新增 docker-compose（api/postgres/redis）与后端/前端 `.env.example`；README 补充启动指令与目录约定。
- 覆盖安全头/CORS/日志与 compose、env 样例的 Pytest（全绿）。

### File List

- docs/sprint-artifacts/sprint-status.yaml
- frontend/package.json
- frontend/pnpm-lock.yaml
- frontend/capacitor.config.ts
- frontend/components.json
- frontend/tailwind.config.ts
- frontend/postcss.config.js
- frontend/src/main.ts
- frontend/src/router/index.ts
- frontend/src/services/http.ts
- frontend/src/services/http.spec.ts
- frontend/src/assets/main.css
- frontend/src/config/index.ts
- frontend/src/features/auth/.gitkeep
- frontend/src/features/cards/.gitkeep
- frontend/src/features/review/.gitkeep
- frontend/src/features/srs/.gitkeep
- frontend/src/features/quota/.gitkeep
- frontend/src/features/notifications/.gitkeep
- frontend/src/features/dashboard/.gitkeep
- frontend/ios/** (Capacitor iOS scaffold)
- frontend/android/** (Capacitor Android scaffold)
- backend/app/core/settings.py
- backend/app/core/logging.py
- backend/app/main.py
- backend/app/middleware/request_context.py
- backend/app/middleware/security_headers.py
- backend/tests/test_security.py
- backend/tests/test_compose_env.py
- backend/.env.example
- frontend/.env.example
- docker-compose.yml
- README.md

### Change Log

- 添加 CORS/安全头/结构化日志与 requestId/opId 透传；补充安全性与 compose/env 样例测试。
- 新增 docker-compose（api/postgres/redis）与前后端 `.env.example`；README 更新启动指令与目录约定。

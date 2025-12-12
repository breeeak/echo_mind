---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8]
inputDocuments:
  - docs/prd.md
  - docs/archive/myPRD.md
workflowType: 'architecture'
lastStep: 8
status: 'complete'
completedAt: '2025-12-10'
project_name: 'EchoMind'
user_name: 'Marshall'
date: '2025-12-10'
---

# Architecture Decision Document

_This document builds collaboratively through step-by-step discovery. Sections are appended as we work through each architectural decision together._

## Project Context Analysis

### Requirements Overview

**Functional Requirements:**
- 账号与配额：短信/邮箱登录，展示 AI 配额，免费/会员差异，配额用尽走手动路径。
- 卡片与学习：卡片组/卡片 CRUD，今日学习队列，显隐答案，已学入复习队列，断点恢复。
- 复习与判分：语音录音≤180s，异步判分（ASR+LLM），低置信度重录，不通过回流学习队列；配额用尽显示“已学会/我不会”。
- SRS 调度：SM-2 变体，基于分数/质量安排 nextReviewAt，失败归零，手动通过写 6h 回访且需后续 AI 验证。
- 队列与同步：今日待学习/待复习/待判分合并，跨端幂等同步，PendingScore 续传。
- 额度与商业化：日配额、预扣-提交-回滚（opId 幂等），额度用尽拦截与购买入口埋点。
- 通知：本地晨/晚提醒，静音窗口，时区变更重建计划。
- 仪表盘与数据：今日计数与趋势，可跳转学习/复习，完成/掌握口径区分。
- 安全与兜底：录音权限引导、超时/静音不扣额度、服务失败回退“我不会/已学会”，崩溃/同步成功率要求。

**Non-Functional Requirements:**
- 性能：短语音判分 P90 ≤6s，长语音 ≤20s；首屏加载 ≤1.5s(P50)/2.5s(P90)；交互 <100ms；复习切卡 60fps。
- 可靠性：崩溃率 ≥99.5%；多端同步成功率 ≥99.5%；判分超时/失败不扣额度并可重试。
- 安全/隐私：全链路 TLS；opId 幂等预扣额度；音频云端保留 7 天，客户端仅存最近一次并覆盖；最小化采集；验证码频控。
- 可用性/可访问：键盘可操作、ARIA/标签正确；多端一致，PC 支持快捷键。
- 可扩展/集成：ASR（阿里云等）、LLM（Qwen 等）可配置与降级；网关多维限流；对象存储+CDN；日志/APM/埋点字段固定。
- 时区与日切：按用户时区日切与提醒；异常回退 UTC 并提示。

**Scale & Complexity:**
- Primary domain: 多端 Web+移动（单代码库响应式，录音能力封装）
- Complexity level: 中-高（多端一致性 + 异步判分 + 配额幂等 + SRS 调度）
- Estimated architectural components: 6-8 个核心子系统（Auth/Identity、Cards & SRS、Recording & Scoring、Quota & Billing Intent、Sync & Storage、Notifications、Observability/Analytics、Web+Mobile UI Shell）

### Technical Constraints & Dependencies
- 单代码库服务 iOS/Android/H5/PC Web，响应式 + 媒体查询，PC 居中布局；录音适配 MediaRecorder/原生，统一转码 Opus 16kHz，静音/噪音检测。
- 判分链路必须预扣额度（reserve/commit/rollback），同一 opId 幂等；网关多维限流（用户/IP/设备+突发）。
- 异步判分：提交即跳下一卡，PendingScore 队列需持久化并可续传；结果回插/回流需幂等。
- 数据与存储：关系/文档库（卡片/队列/SRS/配额）、对象存储（音频 7 天）、缓存（计数/队列），时间统一 ISO UTC，前端按时区渲染。
- 依赖：阿里云 ASR、LLM 服务、对象存储+CDN、本地通知（推送可选）。

### Cross-Cutting Concerns Identified
- 身份与配额：鉴权、额度展示、预扣幂等、配额用尽降级。
- 录音与多端一致性：权限引导、格式/兼容、静音检测、超时保护；PC 快捷键。
- 异步工作流：PendingScore 本地持久与重试、回插队尾逻辑、弱网/杀进程恢复。
- SRS 与时间：日切/时区一致性、6h 回访不被日切吞掉、EF/interval 计算幂等。
- 可观测性：埋点/日志字段固定，判分/录音/配额/同步全链路可观测。
- 安全/隐私：音频留存策略、限流防滥用、最小化采集、隐私告知。
- 失败与降级：判分超时/失败不扣额度，重录/手动通过/我不会路径；服务繁忙降级提示。

## Starter Template Evaluation

### Primary Technology Domain
- 全栈：前端 Vue 3 + Vite + TS + Capacitor（Web+iOS+Android 同构），后端 FastAPI + SQLModel/PostgreSQL + Redis，Docker 化部署。

### Starter Options Considered
- 前端方案：`create-vue`（Vite 官方脚手架，内置 TS/Router/Pinia/Tailwind 友好），再接入 Capacitor；UI 组件优先 shadcn-vue（Tailwind 原子化一致性），可备选 Naive UI。
- 后端方案：FastAPI 标准骨架（Pydantic/SQLModel/Alembic），Docker Compose 统一 Postgres/Redis，保留 Celery 插槽（MVP 可先用 BackgroundTasks）。

### Selected Starter: create-vue (+ Capacitor) & FastAPI baseline

**Rationale for Selection:**
- 一套代码多端：Capacitor 插件满足录音/文件系统需求，Vite+TS+Pinia/Router 生态成熟。
- Tailwind + shadcn-vue 降低表单/弹窗/列表开发成本；Naive UI 作为数据密集场景备选。
- FastAPI 异步模型适配 ASR/LLM I/O；SQLModel 复用 schema；Docker Compose 便于环境一致。

**Initialization Command:**
- 前端：
  - `npm create vite@latest app-frontend -- --template vue-ts`
  - `npm i vue-router pinia tailwindcss postcss autoprefixer @shadcn/ui`（若用 Naive UI：`npm i naive-ui`）
  - `npx tailwindcss init -p`
  - `npm i @capacitor/core @capacitor/cli` → `npx cap init echomind com.echomind.app` → `npx cap add ios && npx cap add android`
- 后端：
  - `pip install "fastapi[standard]" sqlmodel psycopg2-binary redis celery`
  - Docker Compose（简版）：
    ```yaml
    version: '3.9'
    services:
      api:
        build: .
        command: uvicorn app.main:app --host 0.0.0.0 --port 8000
        ports: ["8000:8000"]
        env_file: .env
        depends_on: [db, redis]
      db:
        image: postgres:15-alpine
        environment:
          POSTGRES_DB: echomind
          POSTGRES_USER: echouser
          POSTGRES_PASSWORD: echopass
        volumes: [db_data:/var/lib/postgresql/data]
      redis:
        image: redis:7-alpine
    volumes:
      db_data:
    ```
  - 预留任务队列：MVP 可用 FastAPI BackgroundTasks，后续接入 Celery worker/beat。

**Architectural Decisions Provided by Starter:**
- Language & Runtime：TypeScript + Vue 3 `<script setup>`；Python 3.11+/FastAPI 异步。
- Styling Solution：Tailwind；shadcn-vue 组件（Naive UI 备选）。
- Build Tooling：Vite（HMR），Capacitor 打包原生；后端 Uvicorn + Docker。
- Testing Framework：前端可加 Vitest/Playwright；后端 Pytest + httpx（按需）。
- Code Organization：前端 `src/router` `src/stores` `src/components` `src/features`，平台目录 `ios/` `android/`；后端 `app/main.py` `app/models` `app/api` `app/services` `app/core` `app/workers`。
- Development Experience：HMR、类型检查、可选 ESLint/Prettier；Swagger/Redoc 自动文档；Compose 一键起服务。

## Core Architectural Decisions

### Decision Priority Analysis

**Critical Decisions (Block Implementation):**
- 数据建模：SQLModel（Pydantic + SQLAlchemy 结合，强类型，前后端模式复用）
- 迁移：Alembic（标准迁移工具，支持异步项目）
- 缓存策略：Redis 增强型（验证码/配额速率/队列计数/PendingScore 元数据/SRS 逾期扫描游标）
- 幂等与并发：配额/判分使用幂等键（opId）+ 乐观锁/必要行锁；PostgreSQL 默认 READ COMMITTED，可对关键事务提升至 REPEATABLE READ

**Important Decisions (Shape Architecture):**
- Celery 引入时机（MVP 后补齐 worker/beat 以支撑高并发判分重试）
- 观测性栈（Prometheus/Grafana/Loki 或等效方案）

**Deferred Decisions (Post-MVP):**
- 分布式任务/队列（Kafka/RabbitMQ）是否需要
- 全链路追踪（OTel Collector 部署）

### Data Architecture
- 数据库：PostgreSQL（Prod），SQLite（Dev 快速启动）
- 建模：SQLModel，保持请求/响应与表结构一致的类型定义
- 迁移：Alembic，按模块拆分版本，CI 校验迁移可运行
- 缓存：Redis（验证码、配额/速率、队列计数、PendingScore 元数据、SRS 逾期游标），滑窗限流用于判分/上传接口
- 幂等/事务：判分与配额写入使用 opId 幂等键 + 唯一索引；关键表（quota_usage、review_event）加乐观锁或必要行锁，超时回滚额度；长事务避免阻塞
- 数据校验：Pydantic/SQLModel 层校验输入，数据库层使用约束（唯一/检查）避免重复与脏数据

### Authentication & Security
- 认证：OAuth2 + JWT（access 15-30m，refresh 7-30d），FastAPI 安全依赖；Redis 可维护黑名单/强制登出。
- 授权：角色 + 作用域（free/vip/admin），敏感路由声明依赖，判分/配额接口要求登录+额度校验。
- 密钥管理：.env 分环境，生产建议接入 Secret Manager。
- 验证码/密码：验证码 Redis 频控（如 60s/次、日限）；若有密码流使用 Argon2（或 bcrypt）加密。
- 传输与 CORS：生产全链路 TLS，CORS 白名单域名；安全头（CSP/HSTS/Frame-Options/NoSniff）。
- 速率与配额保护：Redis 滑窗限流；判分上传/调用多维限流（用户/IP/设备 + 突发）+ opId 幂等预扣/回滚。
- 数据保护：音频云端保留 7 天，客户端仅缓存最新一次并覆盖；日志避免敏感，隐私告知。

### API & Communication Patterns
- 风格：REST + OpenAPI（FastAPI 默认），资源化与幂等优先。
- 文档：Swagger/Redoc 开发启用，生产可鉴权或限制；统一错误体（code/message/requestId），区分可重试/不可重试错误。
- 版本：前缀 `/api/v1`，预留 `/v2`。
- 序列化：Pydantic/SQLModel，服务端 snake 命名，前端适配 camel。
- 限流与重试：全局滑窗 + 判分接口多维限流（用户/IP/设备+突发）；判分/上传超时不扣额度，重试退避；异步判分可支持回调或轮询，均需幂等。
- Webhook/回调（如启用）：签名校验 + 幂等键 + 限流。
- 音频上传：MVP 可后端中转，控制 180s 上限与静音/噪音检测；后续可扩展直传/分片。
- 上游调用（ASR/LLM）：HTTPS/专网，设置超时/重试/降级，记录 requestId 便于追踪。

### Frontend Architecture
- 技术栈：Vue 3 + Vite + TypeScript + Capacitor（Web/iOS/Android 同构）。
- 状态/路由：Pinia（模块化 store），Vue Router（分模块路由 + 守卫），支持登录守卫与配额用尽状态提示。
- 样式与组件：Tailwind 原子化；shadcn-vue 作为主要组件集，Naive UI 备选用于数据密集视图；主题支持浅/深。
- 结构：`src/features/*` 按业务域拆分；`src/components` 通用组件；`src/stores`、`src/router`、`src/services`（API 封装、鉴权拦截）。
- 跨端适配：媒体查询 + Capacitor 插件；PC 提供快捷键（Space 录音、Ctrl+Enter 提交），移动端使用 BottomSheet/Sheet；录音权限检测与降级。
- 性能优化：按路由/功能代码分割，懒加载；预取关键路由；Tailwind JIT；记录判分/上传的 loading/弱网提示。
- PWA/缓存：可选开启 PWA（若需），但音频上传场景不走离线提交；静态资源缓存由前端配置与 Nginx 协同。
- 可测试性：建议引入 Vitest + Vue Test Utils，E2E 可选 Playwright；UI 关键路径（录音开始/结束、判分返回提示）编写用例。

### Infrastructure & Deployment
- 容器化：Docker + Docker Compose（api/postgres/redis + 可选 nginx）；前端构建产物静态托管或由 Nginx/Capacitor 原生壳分发。
- 反向代理：Nginx（TLS、静态缓存、/api 转发、CORS/安全头），支持压缩与限流（basic）。
- CI/CD：GitHub Actions（构建/推镜像/部署脚本）；环境分层 dev/stage/prod，使用 secrets/vars。
- 配置/密钥：.env 分环境；生产推荐接入 Secret Manager；数据库/Redis/ASR/LLM 密钥不入仓库。
- 监控与日志：MVP 先结构化日志 + 基础指标（请求率/错误率/延迟）；预留 Prometheus/Grafana/Loki 作为增强位。
- 可用性与扩展：Compose 为主，后续可演进 K8s/Serverless；判分/ASR 需独立超时与重试策略。

### Decision Impact Analysis
- Implementation Sequence：优先落地数据层（SQLModel + Alembic + Redis 配额/限流）→ 幂等/事务规则 → 其余类别按后续决策推进。
- Cross-Component Dependencies：幂等/限流依赖 Redis 与数据库唯一键；PendingScore 队列依赖缓存策略；判分回滚流程依赖事务与锁策略。

## Implementation Patterns & Consistency Rules

### Pattern Categories Defined
**Critical Conflict Points Identified:** 命名、结构、格式、通信、流程 5 大类。

### Naming Patterns
- 数据库：表/索引/约束用 snake_case 小写复数（`users`, `review_events`）；列 snake_case（`user_id`）；FK/索引用 `fk_<table>_<col>`、`idx_<table>_<col>`。
- API：资源路径用复数 `/api/v1/users`；路径参数 `{id}`；查询参数 snake_case；Header 统一首字母大写 `X-Request-Id`。
- 代码：文件/目录 kebab-case；组件 PascalCase；变量/函数 camelCase（前端 TS），Python 侧 snake_case；常量 UPPER_SNAKE；Pinia store 用 featureNameStore。

### Structure Patterns
- 项目组织：前端按 feature 分层 `src/features/<domain>`；共享组件 `src/components`；`src/stores`、`src/router`、`src/services`。
- 测试：前端同目录 `*.test.ts`/`*.spec.ts`；后端 `tests/` 平铺，与模块同名。
- 配置：前端环境 `/.env.*` + `src/config`; 后端 `.env` + `app/core/settings.py`；静态资源 `public/`。
- 服务分层（后端）：`app/api`(路由) → `app/services`(业务) → `app/models`/`app/schemas` → `app/repositories`(可选)；避免在路由层直接写 SQL。

### Format Patterns
- API 成功响应：`{ "data": <payload>, "requestId": "<uuid>" }`
- 失败响应：`{ "error": { "code": "<string>", "message": "<string>", "details": <optional> }, "requestId": "<uuid>" }`，HTTP 状态与业务码分离。
- 日期/时间：统一 ISO8601 UTC（含时区偏移），客户端按时区渲染。
- JSON 字段：服务端 snake_case；前端适配 camelCase；布尔 true/false，不用 0/1。
- 音频/上传：最大 180s，Opus 16kHz；返回包含 `durationMs` 与 `sizeBytes`。

### Communication Patterns
- 事件命名：`domain.action` 小写点分（如 `review.pending_score.created`）；payload 必含 `id`, `occurredAt`, `requestId`。
- 状态更新：前端 Pinia 采用不可变拷贝或 `patch`；避免隐式全局单例。
- Logging：结构化 JSON，字段至少 `timestamp`, `level`, `requestId`, `userId?`, `path`, `durationMs`, `errorCode?`。

### Process Patterns
- Loading：局部 loading 用 `isLoadingX`；全局用 store 管理；长耗时显示进度或状态提示。
- 重试：幂等操作才重试；指数退避；判分/上传超时不扣额度。
- 错误：区分用户可见文案与日志详情；前端统一 toast/inline 错误组件。
- 鉴权流：未登录跳登录页；Token 失效自动刷新一次，失败则登出清理状态。

### Enforcement Guidelines
- 必须遵循：命名约定（表/字段/路由/文件）、统一响应格式、请求携带 `X-Request-Id`（若无则生成）、日志结构化、判分/配额接口使用幂等键。
- 验证：PR/CR 检查，前端/后端 lint+测试，API 契约对照 OpenAPI。
- 变更流程：需更新模式时先讨论记录至架构文档，再执行。

### Pattern Examples
- Good：`/api/v1/review-events/{id}`, 响应 `{"data": {"score": 82}, "requestId": "..."}`。
- Anti-pattern：`/api/reviewEvent?id=1`（命名不一致）、响应混用 camel/snake、无 requestId、判分接口缺幂等键。

## Project Structure & Boundaries

### Complete Project Directory Structure (monorepo: frontend/backend)
```
.
├── README.md
├── .gitignore
├── .env.example
├── docker-compose.yml
├── .github/
│   └── workflows/
│       └── ci.yml
├── docs/
│   ├── architecture.md
│   └── PRD.md
├── frontend/
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── tailwind.config.ts
│   ├── postcss.config.js
│   ├── index.html
│   ├── public/
│   ├── src/
│   │   ├── main.ts
│   │   ├── app.vue
│   │   ├── router/
│   │   │   └── index.ts
│   │   ├── stores/
│   │   │   └── index.ts
│   │   ├── services/        # API 封装、鉴权拦截、requestId
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   ├── cards/
│   │   │   ├── review/      # 录音/判分 UI 流程
│   │   │   ├── srs/
│   │   │   ├── quota/
│   │   │   ├── notifications/
│   │   │   └── dashboard/
│   │   ├── components/      # 通用组件
│   │   ├── styles/
│   │   ├── utils/
│   │   ├── config/
│   │   └── types/
│   ├── tests/
│   │   └── e2e/             # 可选 Playwright
│   ├── android/             # Capacitor 平台目录
│   └── ios/                 # Capacitor 平台目录
└── backend/
    ├── pyproject.toml / requirements.txt
    ├── alembic.ini
    ├── .env.example
    ├── app/
    │   ├── main.py
    │   ├── core/            # 配置、安全、依赖注入
    │   ├── api/             # 路由层（按模块分包）
    │   │   ├── deps.py
    │   │   ├── v1/
    │   │   │   ├── auth.py
    │   │   │   ├── users.py
    │   │   │   ├── cards.py
    │   │   │   ├── review.py       # 判分提交/回调/轮询
    │   │   │   ├── srs.py
    │   │   │   ├── quota.py
    │   │   │   └── notifications.py
    │   ├── services/        # 业务服务（ASR/LLM 调用、队列、配额）
    │   ├── repositories/    # DB 访问（可选）
    │   ├── models/          # SQLModel 表
    │   ├── schemas/         # Pydantic/SQLModel 模型
    │   ├── workers/         # Celery/BackgroundTasks
    │   ├── utils/
    │   └── logging.py
    ├── alembic/             # 迁移
    └── tests/
        ├── unit/
        ├── integration/
        └── e2e/
```

### Architectural Boundaries
- API 边界：`/api/v1/*` 按模块（auth/users/cards/review/srs/quota/notifications）；请求需 `X-Request-Id`；判分/配额接口强制登录+额度校验+幂等键。
- 数据边界：`models/` + `repositories/` 负责 DB；`services/` 负责业务与外部（ASR/LLM/ObjectStorage）；路由不直接写 SQL。
- 前端边界：`features/*` 通过 `services/` 访问 API；共享状态在 Pinia 分模块；避免跨 feature 直接耦合。
- 事件/日志：统一结构化 JSON，包含 `requestId/userId/route/durationMs/errorCode?`。

### Requirements to Structure Mapping
- 认证/配额：`frontend/features/auth`，`backend/api/v1/auth.py`，`backend/services/auth.py`
- 卡片/学习：`frontend/features/cards`，`backend/api/v1/cards.py`
- 复习判分（录音/异步判分/PendingScore）：`frontend/features/review`，`backend/api/v1/review.py`，`backend/services/review.py`
- SRS 调度：`frontend/features/srs`，`backend/api/v1/srs.py`，`backend/services/srs.py`
- 配额/商业化：`frontend/features/quota`，`backend/api/v1/quota.py`
- 通知/提醒：`frontend/features/notifications`，`backend/api/v1/notifications.py`
- 仪表盘/埋点：`frontend/features/dashboard`，后端聚合在 `services/`/`repositories/`

### Integration Points
- 内部通信：前端经 services→API；后端路由→services→repositories；ASR/LLM 调用在 services，带超时/重试/降级。
- 外部集成：阿里云 ASR/DashScope LLM/Object Storage；需签名/超时/重试/降级。
- 数据流：客户端带 requestId → API → services（幂等/配额校验）→ DB/Redis → 回传统一响应格式。

### File Organization Patterns
- 配置：前端 `/.env.*` + `src/config`；后端 `.env` + `app/core/settings.py`；secrets 不入仓。
- 源码：前端 feature-first；后端分层（api/services/models/schemas/repositories/workers）。
- 测试：前端同目录单测 + `frontend/tests/e2e`；后端 `tests/unit|integration|e2e`。
- 资产：前端 `public/`；后端静态极少，主要通过对象存储。

### Development Workflow Integration
- 开发：`docker-compose up` 启动 db/redis/api，前端 `npm run dev`；Capacitor 同步 `npx cap sync`。
- 构建：前端 `npm run build` 输出 `frontend/dist/`；后端镜像由 Dockerfile/Uvicorn；Compose 聚合。
- 部署：CI 构建镜像 → 推送 → 服务器 `docker-compose pull && up -d`；Nginx 终结 TLS，转发 /api 与静态。

## Architecture Validation Results

### Coherence Validation ✅
- 决策兼容：Vue/Vite/TS/Capacitor 与 FastAPI/SQLModel/Postgres/Redis 协同；幂等/限流策略匹配异步判分流程。
- 模式一致：命名/结构/响应格式/日志/幂等规则覆盖前后端；事件/加载/错误处理统一。
- 结构对齐：monorepo frontend/backend 目录支撑 features 与后端分层，API 与服务/存储边界清晰。

### Requirements Coverage Validation ✅
- 功能：账号/配额、卡片/学习、复习判分(异步/PendingScore)、SRS、通知、仪表盘映射到对应 features/API/services。
- 非功能：性能（判分时延、首屏/交互）、可靠性（99.5% 崩溃/同步）、安全（TLS、幂等预扣、隐私 7 天留存、频控）、可扩展（Compose→K8s/Serverless 预留）均有架构支持。

### Implementation Readiness Validation ✅
- 决策完备：栈、缓存/幂等/限流、认证授权、API 版控/错误体、前端结构与测试策略已定。
- 结构完备：目录树明确，组件/服务/数据边界清晰，需求到目录映射已给。
- 模式完备：命名/结构/格式/通信/流程规则齐全，示例与反例已列。

### Gap Analysis
- Critical：无阻断项。
- Important：观测性落地需选具体方案与采样策略；Celery 引入时机与部署需在并发提升时落实。
- Nice-to-Have：前端 Storybook/Chromatic 可选；后端 OTel/Tracing 可后置；判分上传直传/分片优化可迭代。

### Validation Issues Addressed
- 暂无阻断缺口；上述 Important/Nice-to-Have 在实现阶段规划。

### Architecture Completeness Checklist
- Requirements Analysis：已完成
- Architectural Decisions：已记录并版本化
- Implementation Patterns：已定义并示例
- Project Structure：已定义并映射需求

### Architecture Readiness Assessment
- Overall Status: READY FOR IMPLEMENTATION
- Confidence Level: high
- Key Strengths: 多端同构 + 明确幂等/限流/异步判分链路；目录与命名规范全面；需求映射清晰。
- Areas for Future Enhancement: 观测性落地、队列扩容、直传/分片优化、Storybook/Tracing。

### Implementation Handoff
- AI Agent Guidelines：严格遵守决策/模式/结构，API 请求携带 requestId，判分/配额接口必须幂等键 + 限流，日志用结构化 JSON。
- First Implementation Priority：初始化 starter（前端 `npm create vite@latest ...` + 后端 Compose）并落地认证/配额/基础路由。

## Architecture Completion Summary

### Workflow Completion
- Architecture Decision Workflow: COMPLETED ✅
- Total Steps Completed: 8
- Date Completed: 2025-12-10
- Document Location: docs/architecture.md

### Final Architecture Deliverables
- 📋 完整架构文档：技术栈与决策、实现模式、项目结构、需求映射、验证结果
- 🏗️ 实施就绪：幂等/限流/异步判分链路明确，前后端结构与规范齐全
- 📚 AI Agent 指南：版本化技术栈、命名与格式规则、边界/目录、通信与错误约定

### Implementation Handoff
- For AI Agents：严格遵守文档决策/模式/结构，所有判分/配额接口使用幂等键 + 限流，日志结构化并带 requestId
- First Implementation Priority：初始化 starter（前端 Vite Vue TS + Capacitor；后端 Compose 启动 FastAPI/Postgres/Redis），落地认证/配额/基础路由
- Development Sequence：初始化 → 环境配置 → 落地核心路由与鉴权 → 判分/配额链路 → 其余 feature 按模式交付

### Quality Assurance Checklist
- Architecture Coherence：✅ 决策兼容，模式支撑，结构对齐
- Requirements Coverage：✅ 功能/NFR/跨切面均覆盖，集成点已定义
- Implementation Readiness：✅ 决策可执行，模式防冲突，结构完整且有示例

### Project Success Factors
- 🎯 清晰决策框架：所有技术选择有理据且版本化
- 🔧 一致性保障：命名/格式/流程模式统一，避免多代理冲突
- 📋 全面覆盖：需求到目录/组件映射，异步判分与配额链路清晰
- 🏗️ 稳固基础：Starter 与分层结构对齐，可演进扩展（Celery、K8s、Tracing/Observability）
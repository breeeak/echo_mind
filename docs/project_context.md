---
project_name: 'EchoMind'
user_name: 'Marshall'
date: '{{date}}'
sections_completed:
  - technology_stack
---

# Project Context for AI Agents

_This file contains critical rules and patterns that AI agents must follow when implementing code in this project. Focus on unobvious details that agents might otherwise miss._

---

## Technology Stack & Versions

- Frontend: Vue 3 + Vite + TypeScript + Tailwind + shadcn-vue + Capacitor（Web/iOS/Android 同库）；Router + Pinia；亮/暗双主题；PC 快捷键（Space 录音、Ctrl+Enter 提交）。版本：TBD（初始化后以 package.json 为准）。
- Backend: FastAPI + SQLModel + Uvicorn + PostgreSQL + Redis；Docker Compose（api/postgres/redis）；预留 Celery/任务队列。版本：TBD（以 requirements/pyproject 为准）。
- 包管理：前端默认使用 pnpm（锁文件以 pnpm-lock 为准）。
- Python 环境：统一使用 conda 虚拟环境 `echomindv3`（开发/运行均在该 env）。
- Security & Idempotency: 全链路 TLS；CORS 白名单；requestId 贯穿；判分/配额 opId 预扣/提交/回滚幂等；结构化日志字段固定（timestamp/level/requestId/path/durationMs/errorCode?）；音频保留 7 天、客户端仅存最近一次并覆盖。
- Performance / NFR: 短语音判分 P90 ≤6s；长语音 30-180s P90 ≤20s；首屏 ≤1.5s(P50)/2.5s(P90)；交互 <100ms；复习切卡 60fps；崩溃率/多端同步成功率 ≥99.5%。

## Critical Implementation Rules

### Language-Specific Rules (TS/Python)

- TypeScript：默认严格模式（后续 tsconfig 请开启 strict）；模块用 ES imports；前端 API 响应统一 camelCase 适配（服务端 snake_case）；避免 any，优先类型别名/接口；异步优先 async/await，错误显式捕获并返回统一错误体。
- Python（FastAPI）：使用 Pydantic/SQLModel 定义 schema/model；路由返回统一响应格式，包含 requestId；异常处理器统一错误体；类型注解必填；异步优先 async def，I/O 需 await。

### Framework-Specific Rules

- Vue 3 + Router + Pinia：采用 `<script setup>` + TypeScript；状态模块化（按 feature）；路由守卫预留登录/额度拦截；组件命名 PascalCase，文件 kebab-case；Composable 放入 `src/composables`（若创建）；避免在组件内直接调用低层 API，统一经 services。
- Capacitor：录音/权限统一封装适配；PC 快捷键（Space 录音、Ctrl+Enter 提交）需在桌面端保留；移动优先布局，亮/暗双主题。
- FastAPI：路由前缀 `/api/v1`；分层 api → services → models/schemas → workers；依赖注入集中于 `app/core`；中间件包含 requestId、CORS、安全头；判分/配额接口需 opId 幂等钩子。

### Testing Rules

- 最小要求：前端启动自检（pnpm run dev 可起）；后端 `docker-compose up` + `uvicorn app.main:app --reload` 可起，健康检查 200。
- 单测/E2E：前端推荐 Vitest/Playwright，后端 Pytest/httpx；异步判分/配额路径需添加集成/契约测试（后续补齐）。

### Code Quality & Style Rules

- 日志：结构化 JSON，字段至少 `timestamp, level, requestId, path, durationMs, errorCode?`；前端请求必须带 requestId。
- 命名/结构：前端 feature-first；后端 api/services/models/schemas/workers；API 统一错误体，服务端 snake_case，前端 camelCase 适配。
- 配置占位：前端 `.env.example`（API_BASE_URL 等），后端 `.env.example`（DB/Redis/Secrets）；`.gitignore` 覆盖 node_modules/dist/.venv/__pycache__/env。

### Development Workflow Rules

- 幂等/额度：判分/配额接口必须使用 opId 预扣/提交/回滚，不得重复扣减；超时/失败不扣额度，需可重试/回插。
- 安全：全链路 TLS；CORS 白名单；音频云端保留 7 天，客户端仅存最近一次并覆盖；敏感日志不含音频/明文。
- 观测：请求携带 requestId，日志/埋点覆盖判分、额度、手动通过/放弃、PendingScore、同步。

### Critical Don’t-Miss Rules

- 录音约束：最长 180s，静音/噪音检测；低置信度/失败回插队尾且不扣额度；弱网/超时兜底重试或“我不会/已学会”。
- 多端一致性：队列/SRS/额度/PendingScore 幂等同步；日切按用户时区；状态恢复不可重复扣额度/重复判分。
- 性能目标：短语音 P90 ≤6s，长语音 30-180s P90 ≤20s；首屏 ≤1.5s(P50)/2.5s(P90)；交互 <100ms；复习切卡 60fps；崩溃率/同步成功率 ≥99.5%。
---
project_name: 'EchoMind'
user_name: 'Marshall'
date: '2025-12-11'
sections_completed: []
---

# Project Context for AI Agents

_This file contains critical rules and patterns that AI agents must follow when implementing code in this project. Focus on unobvious details that agents might otherwise miss._

---

## Technology Stack & Versions

_Documented after discovery phase_

## Critical Implementation Rules

_Documented after discovery phase_


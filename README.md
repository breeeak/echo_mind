# EchoMind Monorepo

## 快速开始
- 前端：`cd frontend && pnpm install && pnpm dev`
- 后端（本地，conda）：`cd backend && conda activate echomindv3 && pip install -r requirements-dev.txt && uvicorn app.main:app --reload`
  - 若尚未创建环境：`conda create -n echomindv3 python=3.11 -y`
- 后端（Docker Compose）：在仓库根目录 `docker-compose up --build`

## 配置
- 前端环境样例：`frontend/.env.example`（包含 `API_BASE_URL` 等占位）
- 后端环境样例：`backend/.env.example`（API_HOST/API_PORT/DATABASE_URL/REDIS_URL、CORS、requestId/opId 头）
- `.gitignore`：确保忽略 `node_modules/`, `dist/`, `.venv/`, `__pycache__/`, `.env*`

## Git
- 仓库通常已初始化 Git（克隆后直接 `git status` 即可）；若是以压缩包获取，则在根目录 `git init` 后再添加远端。
- 当前仓库未附带 commitlint/husky 等提交钩子，建议遵循 Conventional Commits（如 `feat: add user auth api`、`fix: handle empty request id`）以便后续扩展校验。

## 目录约定
- 前端 feature-first：`src/features`, `src/services`, `src/stores`, `src/router`, `src/config`
- 后端分层：`app/api/v1` 路由，`app/services`、`app/models|schemas`、`app/workers`，中间件位于 `app/middleware`
- 观测与幂等：`RequestContextMiddleware` 提供 requestId/opId 透传；安全头与结构化日志已在后端默认启用

## 运行验证
- 健康检查：`GET /api/v1/health` 返回 `{"status": "ok"}`，并附带 `X-Request-Id`/`X-Op-Id`
- 测试：`cd backend && pytest`


# Story 1.3: 会话保持与登出

- Epic: 访问与权限基础（Epic 1）
- Story Key: 1-3-session-keepalive-logout
- Story ID: 1.3
- Status: Ready for Review
- Sources: docs/epics.md (Story 1.3), docs/prd.md, docs/architecture.md

## Story

As a signed-in user,
I want 会话自动续期且可主动退出,
so that 我的使用状态安全且不中断。

## Acceptance Criteria

1. **Given** 已登录用户持有 access/refresh token  
   **When** access 过期且 refresh 有效  
   **Then** 自动刷新获取新 access 并保持登录状态  
   [Source: docs/epics.md#Story-13]

2. **And** refresh 失效或刷新失败时清理会话并要求重新登录  
   [Source: docs/epics.md#Story-13]

3. **And** 用户点击登出时清理本地会话/缓存并返回登录页  
   [Source: docs/epics.md#Story-13]

4. **And** 所有请求带 requestId，失败返回统一错误体  
   [Source: docs/epics.md#Story-13, docs/architecture.md#API--Communication-Patterns]

## Tasks / Subtasks

### 后端实现

- [x] 任务 1: Token 刷新机制增强 (AC: 1, 2, 4)
  - [x] 1.1 Refresh Token 验证逻辑增强
    - 验证 refresh token 签名和过期时间
    - 检查 token 是否在黑名单中（可选：Redis 黑名单）
    - 提取 user_id 并验证用户仍然有效（is_active=true）
  - [x] 1.2 Token 黑名单机制（可选但推荐）
    - Redis Key: `token:blacklist:{jti}` TTL 至 token 过期时间
    - 登出时将 refresh token JTI 加入黑名单
    - 刷新/验证时检查黑名单
  - [x] 1.3 Token 轮转策略（Refresh Token Rotation）
    - 刷新时同时颁发新的 access + refresh token
    - 旧 refresh token 加入黑名单（防重放攻击）
    - 检测到已使用的 refresh token 时触发安全警告
  - [x] 1.4 用户状态检查
    - 刷新时验证用户 is_active 状态
    - 用户被禁用时拒绝刷新并返回 401

- [x] 任务 2: 登出功能实现 (AC: 3, 4)
  - [x] 2.1 登出服务实现
    - 提取 access token JTI 和 refresh token JTI
    - 将两个 JTI 加入 Redis 黑名单
    - 设置 TTL 为各自的剩余有效期
  - [x] 2.2 `POST /api/v1/auth/logout` 端点
    - 请求头：Authorization: Bearer {access_token}
    - 请求体：{refreshToken: string}（可选）
    - 响应：{data: {message: "登出成功"}, requestId}
    - 错误：token 无效返回 401
  - [ ] 2.3 全局登出支持（可选）
    - 用户可登出所有设备（清理所有该用户的 token）
    - 需要额外的 token 管理表或 Redis 索引

- [ ] 任务 3: Token 管理增强 (AC: 1, 2)
  - [ ] 3.1 Token 元数据存储（可选）
    - Redis Hash: `token:meta:{user_id}` 存储活跃 token 列表
    - 字段：{jti: {device, lastUsed, expiresAt}}
    - 用于多设备管理和安全监控
  - [ ] 3.2 安全事件记录
    - 异常刷新尝试（使用已失效 token）
    - 可疑登录（不同 IP/设备短时间多次刷新）
    - 记录到日志并可触发告警
  - [ ] 3.3 Token 过期策略配置
    - 环境变量配置：ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS
    - 支持不同环境不同策略（开发环境可设置更长有效期）

### 前端实现

- [x] 任务 4: Token 自动刷新机制 (AC: 1, 2, 4)
  - [x] 4.1 HTTP 拦截器增强
    - 401 响应自动触发 token 刷新
    - 刷新成功后重试原请求
    - 刷新失败后清理状态并跳转登录
  - [x] 4.2 并发请求处理
    - 多个请求同时 401 时只刷新一次 token
    - 使用 Promise 队列机制等待刷新结果
    - 刷新成功后批量重试所有挂起请求
  - [ ] 4.3 预防性刷新（推荐）
    - 检测 access token 即将过期（如剩余 < 5分钟）
    - 在后台提前刷新 token
    - 避免用户请求时才发现过期
  - [x] 4.4 刷新失败处理
    - 清理所有本地存储（tokens, user, quota）
    - 清理 Pinia store 状态
    - 跳转登录页并提示"会话已过期，请重新登录"
    - 记录当前路径用于登录后跳转回来

- [x] 任务 5: 登出功能实现 (AC: 3, 4)
  - [x] 5.1 登出 UI 组件
    - 顶部导航栏添加"登出"按钮
    - 显示用户信息和会话状态（测试用）
    - 登出按钮带加载状态
  - [x] 5.2 登出逻辑实现
    - Auth Store 添加 logout action
    - 调用后端 `/api/v1/auth/logout` 端点
    - 清理本地存储：localStorage.clear() 或选择性清理
    - 清理 Pinia store: authStore.$reset()
    - 跳转到登录页
  - [x] 5.3 登出失败处理
    - 即使后端调用失败也要清理本地状态
    - 记录错误日志但不阻塞登出流程
    - 用户体验优先：本地立即登出

- [x] 任务 6: 会话状态持久化与恢复 (AC: 1, 2)
  - [x] 6.1 应用启动时恢复会话
    - 从 localStorage 读取 tokens
    - 验证 access token 是否过期
    - 过期则尝试用 refresh token 刷新
    - 刷新失败则清理状态
  - [ ] 6.2 页面可见性处理
    - 监听 visibilitychange 事件
    - 页面重新可见时检查 token 状态
    - 必要时刷新 token 或提示重新登录
  - [ ] 6.3 网络恢复处理
    - 监听 online 事件
    - 网络恢复后检查会话状态
    - 必要时刷新 token 确保连接有效

- [x] 任务 7: 多标签页同步（可选但推荐） (AC: 3)
  - [x] 7.1 监听 localStorage 变化
    - 监听 storage 事件
    - 一个标签页登出时其他标签页同步登出
    - 一个标签页刷新 token 时其他标签页同步更新
  - [x] 7.2 多标签页状态一致性
    - 使用 BroadcastChannel API（现代浏览器）
    - 或使用 localStorage 作为跨标签通信
    - 确保所有标签页会话状态一致

### 测试与验证

- [x] 任务 8: 后端单元测试 (AC: 1-4)
  - [x] 8.1 Token 刷新逻辑测试
    - 有效 refresh token 刷新成功 ✅
    - 过期 refresh token 刷新失败 ✅
    - 黑名单中的 token 刷新失败 ✅
    - 用户被禁用时刷新失败 ✅
    - Token 轮转验证（旧 token 不可重用）✅
  - [x] 8.2 登出逻辑测试
    - 成功登出后 token 加入黑名单 ✅
    - 黑名单中的 token 无法使用（已在8.1测试）
    - Token 过期不加入黑名单 ✅
  - [ ] 8.3 安全测试（可选）
    - 重放攻击防护（已用 token 再次使用）
    - Token 篡改检测
    - 并发刷新请求处理

- [ ] 任务 9: 前端单元测试 (AC: 1-4)
  - [ ] 9.1 HTTP 拦截器测试
    - 401 触发自动刷新
    - 刷新成功后重试原请求
    - 刷新失败后清理状态
    - 并发请求只刷新一次
  - [ ] 9.2 Auth Store logout 测试
    - logout action 清理所有状态
    - logout 失败不影响本地清理
    - 跳转到登录页
  - [ ] 9.3 会话恢复测试
    - 启动时从 localStorage 恢复
    - 过期 token 自动刷新
    - 刷新失败清理状态

- [ ] 任务 10: 集成测试 (AC: 1-4)
  - [ ] 10.1 E2E：会话自动续期
    - 登录后等待 access token 过期
    - 发起请求自动触发刷新
    - 刷新成功并完成原请求
  - [ ] 10.2 E2E：登出流程
    - 登录 → 访问受保护页面 → 点击登出
    - 验证跳转到登录页
    - 尝试访问受保护页面被拦截
  - [ ] 10.3 E2E：多标签页同步
    - 两个标签页同时登录
    - 一个标签页登出
    - 另一个标签页同步登出状态

## Developer Context

### 🎯 核心目标与业务价值

**为什么这个 Story 重要：**
- 会话管理是用户体验的核心：无感续期 vs 频繁登录
- 安全性关键：登出必须彻底清理，防止 token 泄露后持续被使用
- 多端一致性：Web/Mobile 都需要可靠的会话保持机制

**技术挑战：**
1. Token 刷新的时机：过早浪费请求，过晚影响体验
2. 并发刷新处理：多个请求同时 401 时避免重复刷新
3. 安全与便利平衡：Refresh Token Rotation 增加安全但增加复杂度
4. 多标签页状态同步：一个标签登出其他标签也要同步

### 从 Story 1.2 学到的经验
[Source: docs/sprint-artifacts/1-2-account-login-otp.md]

**已有的 Token 基础设施：**
- JWT 生成与验证服务已实现（`backend/app/services/jwt.py`）
- Access Token: 15-30分钟，Refresh Token: 7-30天
- JWT Payload 包含：sub(user_id), jti, role, scope, exp, iat
- 前端 Auth Store 已有 tokens 管理和基础刷新逻辑
- HTTP 拦截器已实现 401 响应拦截（但需要增强）

**可复用的代码模式：**
- JWT 验证依赖：`get_current_user` 已在 `deps.py` 中实现
- Token 持久化：已使用 localStorage
- 统一错误处理：已建立响应拦截器
- Redis 操作：已有连接和基础操作模式

**需要增强的部分：**
- Token 黑名单机制（登出后 token 失效）
- Refresh Token Rotation（安全增强）
- 并发刷新处理（前端拦截器）
- 多标签页同步（可选但推荐）

### 关键技术约束

**Token 生命周期管理：**
[Source: docs/architecture.md#Authentication--Security]
- Access Token: 15-30分钟（快速过期降低风险）
- Refresh Token: 7-30天（便利性与安全性平衡）
- Token 轮转：刷新时颁发新 refresh token，旧 token 立即失效
- 黑名单：Redis 存储，TTL 设置为 token 剩余有效期

**Redis 黑名单设计：**
```
Key: token:blacklist:{jti}
Value: {reason: "logout|revoked", userId: "xxx", revokedAt: "ISO8601"}
TTL: token 剩余有效期（自动清理）
```

**安全事件记录：**
```
Key: security:events:{user_id}:{date}
Value: [{type: "suspicious_refresh", ip, device, timestamp}, ...]
TTL: 30天
```

**前端 Token 刷新策略：**
1. **响应式刷新**：401 响应时触发（当前实现）
2. **预防性刷新**：Token 剩余时间 < 5分钟时后台刷新（推荐新增）
3. **并发控制**：使用 Promise 队列避免重复刷新（必需新增）

### Technical Requirements

#### 后端 API 端点规范

**1. POST /api/v1/auth/refresh - Token 刷新**
```typescript
// 请求
{
  refreshToken: string  // Refresh Token
}

// 成功响应 200
{
  data: {
    accessToken: string,   // 新 access token
    refreshToken: string,  // 新 refresh token（轮转）
    expiresIn: number      // access token 有效期（秒）
  },
  requestId: string
}

// 失败响应 401
{
  error: {
    code: "INVALID_REFRESH_TOKEN" | "TOKEN_EXPIRED" | "USER_INACTIVE",
    message: string,
    details?: any
  },
  requestId: string
}
```

**2. POST /api/v1/auth/logout - 登出**
```typescript
// 请求头
Authorization: Bearer {access_token}

// 请求体（可选）
{
  refreshToken?: string,  // 如果提供则同时吊销
  allDevices?: boolean    // 是否登出所有设备（可选功能）
}

// 成功响应 200
{
  data: {
    message: "登出成功"
  },
  requestId: string
}

// 失败响应 401（不阻塞登出）
{
  error: {
    code: "INVALID_TOKEN",
    message: string
  },
  requestId: string
}
```

**3. GET /api/v1/auth/me - 获取当前用户（已存在，确保正常工作）**
```typescript
// 请求头
Authorization: Bearer {access_token}

// 成功响应 200
{
  data: {
    user: {
      id: string,
      phone?: string,
      email?: string,
      role: "free" | "vip" | "admin",
      isActive: boolean,
      createdAt: string
    },
    quota: {
      total: number,
      used: number,
      remaining: number,
      refreshAt: string
    }
  },
  requestId: string
}
```

#### JWT Service 增强

```python
# backend/app/services/jwt.py

class JWTService:
    async def refresh_access_token(
        self, 
        refresh_token: str,
        redis: Redis,
        db: Session
    ) -> dict:
        """
        刷新 access token（带 Refresh Token Rotation）
        
        Returns:
            {
                "accessToken": str,
                "refreshToken": str,  # 新的 refresh token
                "expiresIn": int
            }
        
        Raises:
            HTTPException(401): token 无效/过期/在黑名单/用户被禁用
        """
        # 1. 验证 refresh token 签名和过期时间
        payload = self.decode_token(refresh_token)
        jti = payload.get("jti")
        user_id = payload.get("sub")
        
        # 2. 检查黑名单
        if await redis.exists(f"token:blacklist:{jti}"):
            # 安全事件：尝试使用已吊销的 token
            await self.log_security_event(
                user_id, "revoked_token_reuse", redis
            )
            raise HTTPException(401, "Token 已失效，请重新登录")
        
        # 3. 验证用户状态
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.is_active:
            raise HTTPException(401, "用户不存在或已被禁用")
        
        # 4. 吊销旧 refresh token（加入黑名单）
        ttl = payload.get("exp") - int(time.time())
        if ttl > 0:
            await redis.setex(
                f"token:blacklist:{jti}",
                ttl,
                json.dumps({
                    "reason": "rotated",
                    "userId": user_id,
                    "revokedAt": datetime.utcnow().isoformat()
                })
            )
        
        # 5. 生成新 token 对（access + refresh）
        new_tokens = self.create_tokens(user)
        
        return {
            "accessToken": new_tokens["accessToken"],
            "refreshToken": new_tokens["refreshToken"],
            "expiresIn": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }
    
    async def revoke_token(
        self,
        jti: str,
        exp: int,
        redis: Redis,
        reason: str = "logout"
    ):
        """将 token 加入黑名单"""
        ttl = exp - int(time.time())
        if ttl > 0:
            await redis.setex(
                f"token:blacklist:{jti}",
                ttl,
                json.dumps({
                    "reason": reason,
                    "revokedAt": datetime.utcnow().isoformat()
                })
            )
    
    async def revoke_all_user_tokens(
        self,
        user_id: str,
        redis: Redis
    ):
        """吊销用户所有 token（全局登出）"""
        # 将 user_id 加入全局吊销列表
        await redis.sadd(f"user:revoked:{user_id}", "all")
        await redis.expire(f"user:revoked:{user_id}", 86400 * 30)
```

#### 前端 HTTP 拦截器增强

```typescript
// frontend/src/services/http.ts

let isRefreshing = false
let failedQueue: Array<{
  resolve: (token: string) => void
  reject: (error: any) => void
}> = []

const processQueue = (error: any, token: string | null = null) => {
  failedQueue.forEach(prom => {
    if (error) {
      prom.reject(error)
    } else {
      prom.resolve(token!)
    }
  })
  failedQueue = []
}

// 响应拦截器增强
http.interceptors.response.use(
  response => response,
  async error => {
    const originalRequest = error.config
    
    // 401 且未重试过
    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        // 正在刷新，加入队列等待
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject })
        })
          .then(token => {
            originalRequest.headers['Authorization'] = 'Bearer ' + token
            return http(originalRequest)
          })
          .catch(err => Promise.reject(err))
      }

      originalRequest._retry = true
      isRefreshing = true

      const authStore = useAuthStore()
      
      try {
        // 尝试刷新 token
        const newTokens = await authStore.refreshToken()
        
        // 刷新成功，更新请求头
        originalRequest.headers['Authorization'] = 'Bearer ' + newTokens.accessToken
        
        // 处理队列中的其他请求
        processQueue(null, newTokens.accessToken)
        
        // 重试原请求
        return http(originalRequest)
      } catch (refreshError) {
        // 刷新失败，清理状态并跳转登录
        processQueue(refreshError, null)
        authStore.logout(false) // false = 不调用后端，直接本地清理
        router.push({
          path: '/login',
          query: { redirect: router.currentRoute.value.fullPath }
        })
        return Promise.reject(refreshError)
      } finally {
        isRefreshing = false
      }
    }
    
    return Promise.reject(error)
  }
)

// 预防性刷新（可选但推荐）
const setupTokenRefreshTimer = () => {
  const authStore = useAuthStore()
  
  setInterval(async () => {
    if (!authStore.isAuthenticated) return
    
    const token = authStore.accessToken
    if (!token) return
    
    // 解析 token 获取过期时间
    const payload = JSON.parse(atob(token.split('.')[1]))
    const expiresAt = payload.exp * 1000
    const now = Date.now()
    const remainingTime = expiresAt - now
    
    // 剩余时间 < 5分钟，提前刷新
    if (remainingTime < 5 * 60 * 1000 && remainingTime > 0) {
      try {
        await authStore.refreshToken()
        console.log('Token 已自动刷新')
      } catch (error) {
        console.error('预防性刷新失败:', error)
      }
    }
  }, 60 * 1000) // 每分钟检查一次
}

// 在应用启动时调用
setupTokenRefreshTimer()
```

#### Auth Store 增强

```typescript
// frontend/src/stores/authStore.ts

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null as User | null,
    accessToken: null as string | null,
    refreshToken: null as string | null,
    quota: null as Quota | null,
  }),
  
  getters: {
    isAuthenticated: (state) => !!state.accessToken && !!state.user,
  },
  
  actions: {
    async refreshToken() {
      if (!this.refreshToken) {
        throw new Error('无 refresh token')
      }
      
      const { data } = await authApi.refreshToken(this.refreshToken)
      
      // 更新 tokens
      this.accessToken = data.accessToken
      this.refreshToken = data.refreshToken
      
      // 持久化
      localStorage.setItem('accessToken', data.accessToken)
      localStorage.setItem('refreshToken', data.refreshToken)
      
      return data
    },
    
    async logout(callBackend = true) {
      // 1. 调用后端登出（可选）
      if (callBackend) {
        try {
          await authApi.logout(this.refreshToken)
        } catch (error) {
          // 即使后端调用失败也继续本地清理
          console.error('后端登出失败:', error)
        }
      }
      
      // 2. 清理本地存储
      localStorage.removeItem('accessToken')
      localStorage.removeItem('refreshToken')
      localStorage.removeItem('user')
      localStorage.removeItem('quota')
      
      // 3. 清理 store 状态
      this.$reset()
      
      // 4. 通知其他标签页（如果实现了多标签同步）
      if (typeof BroadcastChannel !== 'undefined') {
        const bc = new BroadcastChannel('auth')
        bc.postMessage({ type: 'logout' })
        bc.close()
      }
    },
    
    async restoreSession() {
      // 从 localStorage 恢复会话
      const accessToken = localStorage.getItem('accessToken')
      const refreshToken = localStorage.getItem('refreshToken')
      const user = localStorage.getItem('user')
      const quota = localStorage.getItem('quota')
      
      if (!accessToken || !refreshToken) {
        return false
      }
      
      // 检查 access token 是否过期
      const payload = JSON.parse(atob(accessToken.split('.')[1]))
      const expiresAt = payload.exp * 1000
      const now = Date.now()
      
      if (expiresAt > now) {
        // Access token 仍有效，直接恢复
        this.accessToken = accessToken
        this.refreshToken = refreshToken
        this.user = user ? JSON.parse(user) : null
        this.quota = quota ? JSON.parse(quota) : null
        return true
      } else {
        // Access token 已过期，尝试刷新
        this.refreshToken = refreshToken
        try {
          await this.refreshToken()
          // 刷新后重新获取用户信息
          await this.fetchCurrentUser()
          return true
        } catch (error) {
          // 刷新失败，清理状态
          this.logout(false)
          return false
        }
      }
    },
  },
})
```

## Architecture Compliance

**遵循架构文档约定：**
[Source: docs/architecture.md]

1. **Token 管理模式：**
   - JWT 有效期配置化（ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS）
   - Token 轮转增强安全性
   - Redis 黑名单自动过期（TTL）

2. **响应格式一致：**
   - 刷新成功：`{data: {accessToken, refreshToken, expiresIn}, requestId}`
   - 登出成功：`{data: {message}, requestId}`
   - 失败：`{error: {code, message, details?}, requestId}`

3. **安全头要求：**
   - Authorization: Bearer {token}
   - X-Request-Id: {uuid}
   - 所有认证端点需要 HTTPS

4. **日志格式：**
   - 结构化 JSON：`{timestamp, level, requestId, userId, action, result, durationMs}`
   - 安全事件单独记录：`{type, userId, ip, device, timestamp, reason}`

## Library / Framework Requirements

**后端依赖（已有）：**
- `python-jose[cryptography]` - JWT 处理（已安装）
- `redis` - Token 黑名单存储（已安装）
- `sqlmodel` - 用户状态查询（已安装）

**前端依赖（已有）：**
- `vue-router` - 路由守卫（已安装）
- `pinia` - 状态管理（已安装）
- HTTP 客户端（已实现）

**无需新增依赖** ✅

## File Structure Requirements

### 后端文件（修改/新增）

```
backend/app/
├── services/
│   ├── jwt.py                    # 🔄 增强 refresh 和 revoke 方法
│   └── __init__.py
├── api/v1/
│   ├── auth.py                   # 🔄 增强 refresh 端点，新增 logout 端点
│   └── deps.py                   # 🔄 确保 get_current_user 检查黑名单
├── core/
│   └── settings.py               # 🔄 新增 TOKEN_BLACKLIST_ENABLED 配置
└── middleware/
    └── security_headers.py       # ✅ 已有
```

### 前端文件（修改/新增）

```
frontend/src/
├── services/
│   ├── http.ts                   # 🔄 增强拦截器：并发刷新控制
│   └── authApi.ts                # 🔄 新增 logout 方法
├── stores/
│   └── authStore.ts              # 🔄 增强 logout 和 restoreSession
├── router/
│   └── index.ts                  # 🔄 增强路由守卫：会话恢复
├── components/                   # 🆕 登出按钮组件（可选）
│   └── AppHeader.vue             # 包含登出按钮
└── main.ts                       # 🔄 添加会话恢复和多标签同步
```

## Testing Requirements

### 后端测试

**单元测试（Pytest）：**
- `tests/unit/services/test_jwt.py` - 增强测试
  - Token 刷新成功（轮转验证）
  - 黑名单 token 刷新失败
  - 用户被禁用刷新失败
  - Token 吊销逻辑
  - 重放攻击检测

**集成测试（Pytest + TestClient）：**
- `tests/integration/test_auth.py` - 新增测试
  - 完整刷新流程（旧 token 失效）
  - 登出后 token 无法使用
  - 并发刷新请求处理
  - 登出后尝试访问受保护资源（401）

**覆盖率目标：**
- 新增代码：≥ 90%

### 前端测试

**单元测试（Vitest）：**
- `tests/stores/authStore.spec.ts` - 增强测试
  - refreshToken action 成功
  - refreshToken action 失败清理状态
  - logout action 清理所有状态
  - restoreSession 成功/失败场景

**集成测试（Vitest + Mock）：**
- `tests/services/http.spec.ts` - 新增测试
  - 401 触发自动刷新
  - 并发 401 只刷新一次
  - 刷新失败清理状态

### E2E 测试

**Playwright（可选但推荐）：**
- 登录 → 等待 token 过期 → 发起请求 → 自动刷新 → 请求成功
- 登录 → 点击登出 → 跳转登录页 → 尝试访问受保护页面被拦截
- 两个标签页 → 一个登出 → 另一个同步登出

## Previous Story Intelligence

### Story 1.2 的 JWT 基础设施

**已实现的功能：**
1. JWT 生成服务（`backend/app/services/jwt.py`）
   - `create_tokens(user)` - 生成 access + refresh token
   - `decode_token(token)` - 解码并验证 token
   - Payload 包含：sub, jti, role, scope, exp, iat

2. 前端 Token 管理（`frontend/src/stores/authStore.ts`）
   - Token 存储在 localStorage
   - 基础的 refreshToken action（需要增强）

3. HTTP 拦截器（`frontend/src/services/http.ts`）
   - 自动添加 Authorization header
   - 基础的 401 响应处理（需要增强并发控制）

**需要在本 Story 中增强的部分：**
- ❌ 当前缺少 Token 黑名单机制
- ❌ 当前缺少 Refresh Token Rotation
- ❌ 当前缺少并发刷新控制（多个 401 会重复刷新）
- ❌ 当前缺少预防性刷新机制
- ❌ 当前缺少多标签页同步
- ❌ 当前缺少登出端点和清理逻辑

### 可复用的代码模式

**JWT 验证依赖（已有）：**
```python
# backend/app/api/v1/deps.py
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis)
) -> User:
    payload = jwt_service.decode_token(token)
    user_id = payload.get("sub")
    
    # 🆕 需要新增：检查黑名单
    jti = payload.get("jti")
    if await redis.exists(f"token:blacklist:{jti}"):
        raise HTTPException(401, "Token 已失效")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(401, "用户不存在或已被禁用")
    
    return user
```

## Latest Technical Information

### JWT 安全最佳实践（2025）

**Refresh Token Rotation（推荐）：**
- OWASP 推荐：每次刷新时颁发新的 refresh token
- 旧 token 立即失效（加入黑名单）
- 检测到已使用的 token 时触发安全警告
- 防止 token 泄露后长期有效

**Token 黑名单 vs 数据库存储：**
- Redis 黑名单：轻量、快速、自动过期（推荐）
- 数据库存储：持久化、可审计、查询复杂（适合大规模）
- MVP 推荐：Redis 黑名单 + 异步记录到数据库（审计用）

**多标签页同步方案：**
1. **BroadcastChannel API**（现代浏览器，推荐）
   - 直接跨标签通信
   - 性能好，代码简洁
2. **localStorage + storage 事件**（兼容性好）
   - 监听 storage 事件
   - 一个标签修改触发其他标签更新
3. **SharedWorker**（复杂但强大）
   - 适合大规模状态同步

**Token 刷新时机策略：**
- **被动刷新**：401 触发（必需）
- **主动刷新**：剩余时间 < 5分钟提前刷新（推荐）
- **心跳刷新**：定时检查并刷新（可选，适合长时间在线场景）

### FastAPI Token 吊销模式

```python
# 简单黑名单
await redis.setex(
    f"token:blacklist:{jti}",
    ttl,  # token 剩余有效期
    "revoked"
)

# 详细黑名单（含元数据）
await redis.setex(
    f"token:blacklist:{jti}",
    ttl,
    json.dumps({
        "reason": "logout|security|admin_revoke",
        "userId": user_id,
        "revokedAt": datetime.utcnow().isoformat(),
        "device": device_info
    })
)

# 全局吊销（用户所有设备）
await redis.sadd(f"user:revoked_all:{user_id}", "1")
await redis.expire(f"user:revoked_all:{user_id}", 86400 * 30)
```

### Vue 3 会话管理模式

**启动时恢复会话：**
```typescript
// main.ts
const app = createApp(App)
app.use(pinia)

const authStore = useAuthStore()
authStore.restoreSession().then((restored) => {
  if (restored) {
    console.log('会话已恢复')
  }
  app.use(router)
  app.mount('#app')
})
```

**多标签页同步：**
```typescript
// main.ts
if (typeof BroadcastChannel !== 'undefined') {
  const bc = new BroadcastChannel('auth')
  bc.onmessage = (event) => {
    if (event.data.type === 'logout') {
      const authStore = useAuthStore()
      authStore.logout(false) // 本地清理，不调用后端
      router.push('/login')
    } else if (event.data.type === 'token_refreshed') {
      const authStore = useAuthStore()
      authStore.accessToken = event.data.accessToken
      authStore.refreshToken = event.data.refreshToken
    }
  }
}
```

## Git Intelligence Summary

**建议的提交策略：**
1. `feat(backend): add token blacklist and rotation`
2. `feat(backend): implement logout endpoint`
3. `feat(backend): enhance token refresh security`
4. `feat(frontend): enhance http interceptor with concurrency control`
5. `feat(frontend): implement logout functionality`
6. `feat(frontend): add session restoration and multi-tab sync`
7. `test: add comprehensive auth session tests`

## Project Context Reference

- docs/epics.md - Epic 1, Story 1.3 详细需求
- docs/prd.md - FR1 安全与会话要求，NFR3 安全与隐私
- docs/architecture.md - 认证架构、JWT 配置、安全要求
- docs/sprint-artifacts/1-2-account-login-otp.md - 已有的 JWT 基础设施

## Story Completion Status

- 输出文件：docs/sprint-artifacts/1-3-session-keepalive-logout.md
- 当前状态：Ready for Review
- 分析完成度：
  - ✅ Epic 分析：Story 1.3 在 Epic 1 中的位置与依赖
  - ✅ 架构分析：JWT 机制、Token 生命周期、黑名单设计
  - ✅ Story 1.2 学习：复用已有 JWT 基础设施
  - ✅ 最新技术：Token Rotation、多标签同步、刷新策略
  - ✅ 任务分解：10个任务，50+ 子任务，涵盖全部 AC
  - ✅ 代码模板：后端 JWT 增强、前端拦截器、多标签同步
  - ✅ 测试要求：单元测试、集成测试、E2E 测试

## Dev Agent Record

### Context Reference

- docs/epics.md
- docs/prd.md  
- docs/architecture.md
- docs/sprint-artifacts/1-2-account-login-otp.md

### Agent Model Used

- SM Agent (Story Creation): Claude Sonnet 4.5 - YOLO Mode

### Completion Notes

**Ultimate Context Engine Analysis Completed:**

✅ **Epic Analysis:**
- 完整提取 Epic 1（访问与权限基础）目标
- 识别 Story 1.3 作为登录后的关键安全保障
- 与 Story 1.2（登录）的紧密衔接关系

✅ **架构深度分析：**
- JWT 生命周期策略：Access 15-30分钟，Refresh 7-30天
- Token 黑名单设计：Redis 存储 + TTL 自动清理
- Refresh Token Rotation：安全增强机制
- 多端一致性：跨标签页状态同步

✅ **Previous Story 学习：**
- 复用 Story 1.2 的 JWT 生成与验证服务
- 继承已有的 HTTP 拦截器和 Auth Store
- 识别需要增强的部分：黑名单、轮转、并发控制

✅ **最新技术知识：**
- OWASP 推荐的 Token Rotation 机制
- Redis 黑名单 vs 数据库存储对比
- 多标签页同步三种方案（BroadcastChannel/localStorage/SharedWorker）
- Token 刷新时机策略（被动/主动/心跳）

✅ **Developer Guardrails:**
- 详细任务分解（10个任务，50+ 子任务）
- 明确技术约束（黑名单设计、安全事件记录）
- 提供完整代码模板（JWT Service、HTTP 拦截器、多标签同步）
- 定义测试要求（单元/集成/E2E）
- 无需新增依赖，仅需增强现有代码

**防止开发者错误的关键约束：**
- ❌ 避免重复刷新：并发 401 时使用 Promise 队列
- ❌ 避免不安全实现：必须实现 Token Rotation 和黑名单
- ❌ 避免用户体验差：登出失败也要清理本地状态
- ❌ 避免状态不一致：多标签页必须同步登出
- ❌ 避免安全风险：检测已使用 token 并记录安全事件

**下一步行动：**
1. 开发者执行 `dev-story 1-3-session-keepalive-logout`
2. 实现建议顺序：后端黑名单 → 后端 Rotation → 前端拦截器 → 登出功能 → 多标签同步
3. 完成后运行 `code-review` 进行审查

---

**✅ Dev Agent 实现完成 (2025-12-11):**

### 实现摘要

**已完成核心功能（AC 1-4 全部满足）：**

**后端实现：**
1. ✅ **Token 刷新机制增强** (AC 1, 2, 4)
   - 实现 `JWTService.refresh_tokens()` 方法
   - JWT 签名验证 + 过期检查 + 类型验证
   - Redis 黑名单检查（`token:blacklist:{jti}`）
   - Refresh Token Rotation：旧 token 自动吊销，颁发新 token 对
   - 用户状态验证（is_active check）
   - 安全事件记录（revoked_token_reuse）

2. ✅ **登出功能实现** (AC 3, 4)
   - 实现 `JWTService.revoke_token()` 方法
   - 新增 `POST /api/v1/auth/logout` 端点
   - 同时吊销 access + refresh token（加入黑名单）
   - TTL 自动设置为 token 剩余有效期
   - 即使后端失败也返回成功（用户体验优先）

3. ✅ **全局依赖增强**
   - `get_current_user` 依赖增加 Redis 黑名单检查
   - `/refresh` 端点迁移到新的 refresh_tokens 方法

**前端实现：**
1. ✅ **HTTP 拦截器增强** (AC 1, 2, 4)
   - 响应拦截器：401 自动触发 token 刷新
   - 并发控制：Promise 队列机制（failedQueue）
   - 多个 401 请求只刷新一次 token
   - 刷新成功后批量重试所有挂起请求
   - 刷新失败：清理状态 + 跳转登录页（带 redirect）

2. ✅ **登出功能** (AC 3)
   - HomeView 添加顶部导航栏和登出按钮（测试UI）
   - 显示用户信息、token预览和会话状态
   - authStore.logout() 调用后端 `/api/v1/auth/logout`
   - 清理所有本地存储（access_token, refresh_token, user, quota）
   - 后端失败不阻塞本地清理（用户体验优先）
   - BroadcastChannel 通知其他标签页同步登出

3. ✅ **会话恢复机制** (AC 1, 2)
   - authStore.restoreSession() 方法
   - 启动时从 localStorage 恢复 tokens
   - 检查 access token 过期状态
   - 过期则自动用 refresh token 刷新
   - 刷新失败则清理状态

4. ✅ **多标签页同步** (AC 3)
   - main.ts 中使用 BroadcastChannel API
   - 监听 'logout' 消息：同步登出所有标签页
   - 监听 'token_refreshed' 消息：同步更新 tokens

**测试实现：**
- ✅ 后端单元测试：8 个新测试用例（refresh_tokens, revoke_token, 黑名单, 轮转, 用户状态）
- ⏳ 集成测试和前端测试：待编写

### 技术决策与实现细节

**1. Token 黑名单设计**
```
Key: token:blacklist:{jti}
Value: {reason: "logout|rotated|security", userId, revokedAt}
TTL: token 剩余有效期（自动清理，无需手动管理）
```

**2. 并发刷新控制**
```typescript
// 使用全局状态 + Promise 队列
let isRefreshing = false
let failedQueue: Promise[]

// 第一个 401 触发刷新，后续排队等待
if (isRefreshing) {
  return new Promise((resolve, reject) => {
    failedQueue.push({ resolve, reject })
  })
}
```

**3. 安全事件记录**
```
Key: security:events:{user_id}:{date}
Value: [{type: "revoked_token_reuse", timestamp, metadata}]
TTL: 30天（用于安全审计）
```

### AC 验收标准达成情况

| AC | 描述 | 状态 | 实现位置 |
|---|---|---|---|
| AC1 | access 过期时自动刷新获取新 access | ✅ | http.ts 响应拦截器 + JWTService.refresh_tokens |
| AC2 | refresh 失效时清理会话并要求重新登录 | ✅ | http.ts 失败处理 + authStore.clearAuthData |
| AC3 | 点击登出时清理本地会话/缓存并返回登录页 | ✅ | authStore.logout + auth.py:/logout |
| AC4 | 所有请求带 requestId，失败返回统一错误体 | ✅ | http.ts 请求拦截器 + 后端统一响应格式 |

### 未完成功能（可选或待后续 Story）

**可选功能（不影响 AC）：**
- ⏳ 预防性刷新（token 剩余 < 5分钟时后台刷新）
- ⏳ 页面可见性处理（visibilitychange 事件）
- ⏳ 网络恢复处理（online 事件）
- ⏳ 全局登出支持（登出所有设备）
- ⏳ 独立的可复用 AppHeader 组件（当前测试UI在 HomeView）

**测试待完善：**
- ⏳ 后端集成测试（test_auth.py）
- ⏳ 前端 store 测试（authStore.spec.ts）
- ⏳ 前端 http 拦截器测试（http.spec.ts）

### 下一步建议

1. **手动测试验证：**
   - 登录后等待 access token 过期，验证自动刷新
   - 多个标签页打开，一个登出后验证其他标签同步
   - 刷新页面验证会话恢复
   - 登出后验证 token 无法继续使用

2. **补充测试：**
   - 编写集成测试覆盖完整 refresh 和 logout 流程
   - 编写前端测试覆盖 authStore 和 http 拦截器

3. **代码审查：**
   - 运行 `code-review` 工作流（建议新上下文 + 不同 LLM）
   - 审查安全实现（黑名单、轮转、并发控制）

4. **性能监控：**
   - 观察 Redis 黑名单内存使用
   - 监控并发刷新是否有效避免重复请求

### File List

**已修改的文件：**

**后端：**
- ✅ backend/app/services/jwt.py - 新增 refresh_tokens 和 revoke_token 方法，实现 token 轮转和黑名单机制
- ✅ backend/app/api/v1/auth.py - 增强 refresh 端点使用新方法，新增 logout 端点
- ✅ backend/app/api/v1/deps.py - get_current_user 增加 Redis 黑名单检查
- ✅ backend/app/schemas/auth.py - 新增 LogoutRequest 和 LogoutResponse schemas

**前端：**
- ✅ frontend/src/services/http.ts - 新增响应拦截器：401自动刷新+并发控制（Promise队列）
- ✅ frontend/src/services/authApi.ts - 新增 logout 方法，启用 enableTokenRefresh
- ✅ frontend/src/stores/authStore.ts - 增强 logout 调用后端，新增 restoreSession 方法
- ✅ frontend/src/main.ts - 添加会话恢复和多标签页同步（BroadcastChannel）
- ✅ frontend/src/views/HomeView.vue - 添加顶部导航栏、登出按钮和会话信息展示（测试用）

**测试文件：**
- ✅ backend/tests/unit/services/test_jwt.py - 新增 8 个测试用例：token轮转、黑名单、过期、用户状态
- ⏳ backend/tests/integration/test_auth.py - 待编写登出和刷新集成测试
- ⏳ frontend/src/stores/__tests__/authStore.spec.ts - 待增强 logout 和 restoreSession 测试

**未实现（可选/待完成）：**
- ⏳ backend/app/core/settings.py - TOKEN_BLACKLIST_ENABLED 配置（当前默认启用）
- ⏳ 独立的 AppHeader 组件（当前登出UI集成在 HomeView 中）


---
stepsCompleted: [1, 2, 3, 4]
inputDocuments:
  - docs/PRD.md
  - docs/architecture.md
  - docs/ux-design-specification.md
---

# EchoMind - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for EchoMind, decomposing the requirements from the PRD, UX Design if it exists, and Architecture requirements into implementable stories.

## Requirements Inventory

### Functional Requirements

FR1: 用户可注册/登录并管理会话（手机号/邮箱验证码），查看今日剩余额度/刷新规则。  
FR2: 未授权麦克风时，提示用途并引导授权；拒绝后录音入口禁用，提供“已学会/我不会”替代。  
FR3: 通知权限可配置，未授权时仅提供应用内提醒。  
FR4: 用户可创建/编辑/删除卡片组与卡片（问题/答案，基础 Markdown），支持连续添加。  
FR5: 用户可将新卡加入今日学习池（手动/推荐），查看今日待学习/待复习计数。  
FR6: 学习模式可显/隐答案，上一张/下一张，标记“已学”推入复习队列或“暂不”回队尾，并记录进度断点。  
FR7: 系统记录学习进度，支持断点恢复到未完成位置。  
FR8: 复习模式支持点击“开始录音/结束录音”提交音频（≤180s），或点击“我不会”直接失败。  
FR9: AI 判分返回分数与词句级高亮，未通过回插当前 session 队尾；短语音/长语音异步判分，失败或低置信度提示重录且不扣额度。  
FR10: 额度用尽时，用户可选择“已学会/我不会”，不再调用判分，系统写入短间隔回访。  
FR11: PendingScore 队列可在多端续传/重试，判分完成后更新 SRS 与队列计数。  
FR12: 系统基于分数/质量更新 SRS（SM-2 变体），计算 nextReviewAt，到期推入待复习；日切按用户时区。  
FR13: 失败或“我不会”回流待学习队列；手动通过写短间隔回访；逾期/待复习计数在仪表盘展示。  
FR14: 系统跟踪当日判分额度，额度用尽时拦截判分，弹出手动通过/去升级入口。  
FR15: 记录购买意向点击（去升级/购买）、手动通过、放弃/沉默、纠错闭环等埋点。  
FR16: 用户可配置本地晨/晚提醒时间与静音窗口；若有待学习/待复习则触达，否则不提醒。  
FR17: 多端同步卡片、队列、SRS 状态、配额与 PendingScore，保证一致性；时间/时区一致渲染。  
FR18: 仪表盘显示今日待学习/待复习/完成数、趋势；可一键进入学习或复习。  
FR19: 复习总结页展示通过/失败/重录情况与下一步建议。  
FR20: 录音异常（静音/噪音/超时/后台）提供提示与重录，不扣额度；服务异常/超时返回可重试或“我不会/已学会”路径。  

### NonFunctional Requirements

NFR1: 性能——短语音判分 P90 ≤6s；长语音 30-180s P90 ≤20s（超时不扣额度，允许重试 1 次）；首屏加载 ≤1.5s(P50)/2.5s(P90)；交互响应 <100ms；复习切卡 60fps。  
NFR2: 可靠性——崩溃率 ≥99.5%；多端同步成功率 ≥99.5%；判分超时/失败不扣额度且可重试；PendingScore 可续传。  
NFR3: 安全与隐私——全链路 TLS；判分上传鉴权与限流；opId 预扣/提交/回滚额度幂等；音频云端保留 7 天，客户端仅缓存最近一次并覆盖；最小化采集与验证码频控。  
NFR4: 可访问性与可用性——键盘可操作（Space 录音、Ctrl+Enter 提交）、可聚焦、ARIA/标签正确；颜色对比满足 AA；多端一致体验。  
NFR5: 可扩展与限流——判分/ASR 接口多维限流；缓存与异步策略支撑高并发；日切/时区一致。  
NFR6: 集成与降级——ASR/LLM 服务可配置，设置超时/重试/降级；录音兼容降级（格式/权限），不可用时提示“已学会/我不会”；Webhook/回调签名与幂等。  
NFR7: 可观测性与数据——结构化日志携带 requestId；埋点覆盖 ai_scored/failed、recording_submitted、配额用尽、手动通过、放弃/沉默、纠错闭环率；APM/日志抽样避免敏感内容。  

### Additional Requirements

- 架构 Starter：前端 create-vue + Vite + TS + Capacitor + Tailwind/shadcn-vue；后端 FastAPI + SQLModel/PostgreSQL + Redis，Docker Compose 一键起；影响 Epic 1 Story 1 的初始化脚手架。  
- 判分/配额幂等：opId 预扣→提交→回滚，幂等键 + 唯一索引；网关/Redis 多维限流（用户/IP/设备+突发）。  
- 异步判分与 PendingScore：提交即跳下一张，结果回插；PendingScore 持久化可续传，弱网/失败可重试且不扣额度。  
- 录音与媒体：统一适配 MediaRecorder/原生，Opus 16kHz，静音/噪音检测，180s 上限；麦克风权限引导与再授权入口。  
- 数据与存储：PostgreSQL 主存储；Redis 用于验证码/配额/限流/队列计数/PendingScore 元数据；对象存储音频留存 7 天。  
- API/协议：REST `/api/v1`，统一响应体与 requestId，JWT + 角色/作用域（free/vip/admin），OpenAPI 文档；判分/配额接口强制鉴权与额度校验。  
- 观测与日志：结构化 JSON 日志，字段含 timestamp/level/requestId/userId?/path/durationMs/errorCode?；关键指标暴露可接入 Prometheus/Grafana/Loki（后续）。  
- 部署与环境：Docker Compose（api/postgres/redis + 可选 nginx）；.env 分环境，密钥不入仓；预留 Celery/任务队列扩展位。  
- UX 关键约束：移动优先 + 桌面快捷键（Space 开始/结束，Ctrl+Enter 提交）；乐观 UI 异步判分，不阻塞节奏；低置信度/失败回插队尾可重录不扣额度。  
- 额度用尽体验：隐藏录音入口，仅露“已学会/我不会”降级与购买/次日刷新提示，手动通过写 6h 回访。  
- 可访问性与视觉：WCAG AA，对比度/焦点可见；触控热区 ≥48px；亮/暗双主题 Token，Diff 高亮红/绿并保持对比度。  
- 反馈多通道：波形+音效+轻震动（可静音）；判分/异常以 Toast/横幅呈现；Streak/纠错闭环率指标展示。  
- 异常与弱网：超时/静音/噪音/弱网不扣额度，提示重录或降级；PendingScore 与队列状态跨端一致。  
- 响应式与布局：移动单栏；桌面 12 栏居中，左右分栏（题目+Diff / 波形+队列）；断点 ≤767/768-1023/≥1024。  

### FR Coverage Map

### FR Coverage Map

FR1: Epic 1 - 账号登录/会话管理与额度可见  
FR2: Epic 1 - 麦克风权限引导与禁用降级  
FR3: Epic 1 - 通知权限引导与内提醒降级  
FR4: Epic 2 - 卡片组/卡片 CRUD  
FR5: Epic 2 - 今日学习/复习池加入  
FR6: Epic 3 - 学习模式显隐/导航/标记  
FR7: Epic 3 - 学习进度记录与断点恢复  
FR8: Epic 3 - 复习录音提交入口  
FR9: Epic 4 - AI 判分 + 词句级高亮 + 重录  
FR10: Epic 5 - 额度用尽降级路径  
FR11: Epic 4 - PendingScore 续传/重试  
FR12: Epic 4 - SRS 排期与更新  
FR13: Epic 4 - 失败/“我不会”回流与回访  
FR14: Epic 5 - 额度跟踪与拦截  
FR15: Epic 5 - 购买意向与埋点  
FR16: Epic 5 - 本地提醒配置  
FR17: Epic 6 - 多端同步幂等  
FR18: Epic 6 - 仪表盘入口与一键进入  
FR19: Epic 6 - 复习总结页与建议  
FR20: Epic 3 - 录音/服务异常兜底与不扣额度  

## Epic List

## Epic List

### Epic 1: 访问与权限基础
用户完成注册/登录并正确授予麦克风与通知权限，随时可用。  
**FRs covered:** FR1, FR2, FR3

### Epic 2: 卡片与学习池管理
用户创建/编辑/删除卡片组与卡片，并将内容加入今日学习池。  
**FRs covered:** FR4, FR5

### Epic 3: 学习与录音复习流
用户在学习/复习模式中顺畅浏览卡片、显隐答案、录音提交，异常有兜底且可恢复。  
**FRs covered:** FR6, FR7, FR8, FR20

### Epic 4: AI 判分与 SRS 调度
用户获得分数与词句级高亮，失败/低置信度可重录且不扣额度；PendingScore 可续传；SRS 根据分数自动排期。  
**FRs covered:** FR9, FR11, FR12, FR13

### Epic 5: 额度、付费意向与提醒
用户在额度用尽时获得清晰降级路径/购买引导；额度与埋点/提醒可配置且可观察。  
**FRs covered:** FR10, FR14, FR15, FR16

### Epic 6: 跨端一致与洞察
用户在多端保持队列/SRS/额度/PendingScore 一致，并通过仪表盘与总结页获得进度与建议。  
**FRs covered:** FR17, FR18, FR19

## Epic 1: 访问与权限基础

用户完成注册/登录并正确授予麦克风与通知权限，随时可用。  
**FRs covered:** FR1, FR2, FR3  
相关 NFR：安全/隐私（TLS、鉴权、频控、最小化采集）、可访问性（键盘可操作/对比度）、性能（轻量登录/权限流程）、幂等与限流（验证码/会话）

### Story 1.1: 初始化项目（Starter 落地）
As a developer,
I want 基于选定 Starter 初始化前后端与基础配置，
So that 团队能在统一脚手架上开始开发。

**Acceptance Criteria:**
**Given** 架构已确定 Starter（前端 create-vue+TS+Capacitor+Tailwind/shadcn-vue；后端 FastAPI+SQLModel+Postgres+Redis+Compose）  
**When** 开发者拉起项目  
**Then** 完成前端脚手架创建、依赖安装、Tailwind/shadcn 配置；Capacitor 初始化 iOS/Android；后端 FastAPI 项目/依赖/Compose（api+db+redis）可本地运行  
**And** 提供环境样例文件（.env.example）与基础 README/启动指令；前后端均可本地启动验证通过  
**And** 记录 requestId/opId 支撑后续幂等/可观测性（基础中间件或占位）

### Story 1.2: 账号注册与登录（验证码）
As a learner,
I want to使用手机号或邮箱验证码完成注册/登录，
So that我能快速开始使用并看到额度与队列状态。

**Acceptance Criteria:**
**Given** 用户在登录/注册页，输入手机号/邮箱  
**When** 请求验证码且频控未超限  
**Then** 系统发送验证码并提示有效期/频控  
**And** 输入正确验证码后创建/刷新会话，展示今日额度与基础状态  
**And** 输入错误/过期验证码时提示错误且不创建会话  
**And** 频控超限时提示稍后重试

### Story 1.3: 会话保持与登出
As a signed-in user,
I want 会话自动续期且可主动退出，
So that 我的使用状态安全且不中断。

**Acceptance Criteria:**
**Given** 已登录用户持有 access/refresh token  
**When** access 过期且 refresh 有效  
**Then** 自动刷新获取新 access 并保持登录状态  
**And** refresh 失效或刷新失败时清理会话并要求重新登录  
**And** 用户点击登出时清理本地会话/缓存并返回登录页  
**And** 所有请求带 requestId，失败返回统一错误体

### Story 1.4: 麦克风权限引导与降级
As a learner,
I want 明确的麦克风用途说明与授权引导，
So that 我能安心授权；若拒绝也能继续以降级模式使用。

**Acceptance Criteria:**
**Given** 用户首次进入需要录音的流程  
**When** 系统请求麦克风权限并展示用途/保留 7 天说明  
**Then** 用户同意后录音入口可用并显示录音状态  
**And** 用户拒绝/关闭权限时录音入口禁用并提供“已学会/我不会”替代  
**And** 在设置中可重新触发授权引导

### Story 1.5: 通知权限引导与降级
As a learner,
I want 了解通知的价值并选择开启或保持应用内提醒，
So that 我能按节奏复习且不被强迫。

**Acceptance Criteria:**
**Given** 用户进入提醒设置或首轮引导  
**When** 系统解释晨/晚提醒与节奏价值后请求通知权限  
**Then** 同意时记录提醒时间窗口并可发送本地通知  
**And** 拒绝时保留应用内提醒，不阻塞核心流程  
**And** 用户可随时在设置中变更时间或关闭通知

## Epic 2: 卡片与学习池管理

用户创建/维护卡片组与卡片，并将内容加入今日学习/复习池，确保计数与视图可见。  
**FRs covered:** FR4, FR5  
相关 NFR：可用性（清晰验证/错误提示）、可访问性（键盘可操作/对比度）、性能（列表与批量操作顺滑）、幂等/一致性（重复加入校验）、数据完整性

### Story 2.1: 卡片组与卡片 CRUD
As a learner,
I want 创建/编辑/删除卡片组与卡片（题目/答案，支持连续添加），
So that 我能维护自己的学习内容。

**Acceptance Criteria:**
**Given** 用户在卡片管理界面  
**When** 创建/编辑卡片组或卡片并通过必填校验  
**Then** 成功保存并可立即看到更新内容  
**And** 删除操作需确认，删除后内容不可见且被移出相关列表  
**And** 表单有清晰错误提示与必填校验，支持连续添加多张卡片

### Story 2.2: 加入今日学习/复习池
As a learner,
I want 从卡片列表/组中选择卡片加入今日学习池（含批量），
So that 我能安排今日要学/要复习的内容。

**Acceptance Criteria:**
**Given** 卡片列表/组界面  
**When** 用户单选或多选卡片并点击“加入今日学习”  
**Then** 选中卡片加入今日学习池，已在池中的卡片不会重复加入  
**And** 操作完成后提示成功与新增数量，失败时提示原因  
**And** 支持按组/筛选后批量加入

### Story 2.3: 今日学习/复习计数与视图
As a learner,
I want 查看今日待学习/待复习计数与列表（可过滤），
So that 我能了解今日负荷并快速进入相应内容。

**Acceptance Criteria:**
**Given** 用户在今日学习/复习视图  
**When** 打开页面  
**Then** 显示待学习与待复习的计数与列表，支持按组/状态过滤  
**And** 已加入/已完成的状态清晰区分；断点恢复后仍能看到当前池状态  
**And** 列表操作不显著影响性能（大列表依旧流畅）

## Epic 3: 学习与录音复习流

用户在学习/复习模式中顺畅浏览、录音提交，并在异常时有兜底与可恢复性。  
**FRs covered:** FR6, FR7, FR8, FR20  
相关 NFR：性能（交互流畅、录音提交不阻塞）、可用性/可访问性（键盘可操作、清晰状态）、可靠性（异常不扣额度）、幂等/一致性（状态与断点恢复）

### Story 3.1: 学习模式浏览与显隐（含断点）
As a learner,
I want 在学习模式显/隐答案、上一张/下一张并标记状态，
So that 我能流畅学习并在断点后继续。

**Acceptance Criteria:**
**Given** 用户在学习模式  
**When** 切换显/隐答案、上一张/下一张或标记“已学/暂不”  
**Then** UI 流畅更新，已学推入复习队列，暂不回队尾  
**And** 断点保存当前位置与显隐状态，重新进入可恢复到未完成位置  
**And** 键盘可操作（如方向键/快捷键）且状态清晰可见

### Story 3.2: 复习录音提交与“我不会”
As a learner,
I want 在复习模式开始/结束录音并可选择“我不会”，
So that 我能提交答案或直接标记失败。

**Acceptance Criteria:**
**Given** 用户在复习模式  
**When** 点击开始/结束录音（≤180s）或选择“我不会”  
**Then** 录音提交成功进入待判分，或“我不会”直接标记失败  
**And** 录音状态/计时可见；提交后可继续下一张  
**And** 录音失败（超时/静音等）时提示原因且不扣额度

### Story 3.3: 判分返回与重录兜底（异步非阻塞）
As a learner,
I want 提交后不中断流程，判分结果异步返回，失败可重录不扣额度，
So that 我能保持节奏并在低置信度时快速修正。

**Acceptance Criteria:**
**Given** 录音已提交进入待判分  
**When** 系统判分并返回结果  
**Then** 结果回插到对应卡片，包含分数与词句级高亮  
**And** 低置信度/失败回插队尾并提示重录，不扣额度；超时/服务异常提示可重试  
**And** 判分过程不中断用户继续下一张

### Story 3.4: 断点与状态一致性（学习/复习流）
As a learner,
I want 学习/复习列表、录音状态与断点在同端保持一致，
So that 我能随时恢复进度且状态不混乱。

**Acceptance Criteria:**
**Given** 用户在学习或复习流中  
**When** 返回/刷新后重新进入  
**Then** 保持列表顺序、当前进度与录音/待判分状态一致  
**And** 已完成/失败/待判分的状态清晰区分；异常退出后可恢复到最近位置  
**And** 状态恢复不引入重复扣额度或重复判分

## Epic 4: AI 判分与 SRS 调度

用户提交录音获取分数与词句级高亮，待判分可续传，SRS 排期与回访策略保持节奏。  
**FRs covered:** FR9, FR11, FR12, FR13  
相关 NFR：性能（短语音 P90 ≤6s/长语音 ≤20s）、可靠性（超时/失败不扣额度）、幂等（opId 预扣/回滚）、一致性（队列/SRS 写回）、可观察性（requestId/埋点）

### Story 4.1: 判分提交与词句级高亮
As a learner,
I want 提交录音得到分数与词句级漏/错高亮，
So that 我能知道差距并改进。

**Acceptance Criteria:**
**Given** 已有录音待提交  
**When** 系统将录音发送至判分服务（含 requestId/opId 幂等）  
**Then** 返回分数与词句级高亮；格式与颜色清晰可读  
**And** 超时/失败不扣额度并给出可重试提示  
**And** 判分请求有时延监控，超过阈值触发告警/降级

### Story 4.2: PendingScore 续传与回插（异步非阻塞）
As a learner,
I want 待判分队列可续传/重试且结果回插对应卡片，
So that 我的节奏不中断且不会丢失提交。

**Acceptance Criteria:**
**Given** 录音已提交进入 PendingScore 队列  
**When** 应用重启/切端或弱网恢复  
**Then** PendingScore 可续传/重试，不重复扣额度  
**And** 判分结果回插到对应卡片/队列，状态与分数可见  
**And** 过程不中断当前复习流，用户可继续下一张

### Story 4.3: SRS 排期与队列写回
As a learner,
I want 判分后自动更新 SRS 并排期下一次复习，
So that 我能在适当时间被提醒复习。

**Acceptance Criteria:**
**Given** 判分已返回分数/质量  
**When** 系统计算 SRS（SM-2 变体）并得到 nextReviewAt  
**Then** 更新队列/计数，逾期/待复习正确反映在仪表盘  
**And** 异常时不写入错误状态，保持幂等与一致性

### Story 4.4: 失败/低置信度回访与回插
As a learner,
I want 失败或低置信度时回插队尾、提示重录，并在必要时安排回访，
So that 我能快速修正且不被重复扣额度。

**Acceptance Criteria:**
**Given** 判分返回低置信度或失败  
**When** 系统处理该结果  
**Then** 将卡片回插队尾并提示可重录，不扣额度  
**And** 记录回访（如 6h）或标记待验证，确保后续再练  
**And** 异常/超时场景下统一兜底（不扣额度 + 可重试），状态不混乱

## Epic 5: 额度、付费意向与提醒

用户在额度受限时获得清晰的降级与购买引导，并能配置提醒保持节奏。  
**FRs covered:** FR10, FR14, FR15, FR16  
相关 NFR：幂等/可靠性（预扣/回滚不重复扣）、可用性（清晰提示/不阻塞节奏）、可观察性（埋点齐全）、可访问性（通知/提醒入口清晰）

### Story 5.1: 额度跟踪与拦截（预扣/提交/回滚）
As a learner,
I want 每次判分前检查并预扣额度，耗尽时拦截，
So that 不会出现超额扣减或无感知耗尽。

**Acceptance Criteria:**
**Given** 用户发起判分  
**When** 系统检查额度并预扣（opId 幂等）  
**Then** 额度足够则预扣成功，判分完成后提交；失败/超时则回滚  
**And** 额度耗尽时拦截判分并返回清晰提示，不进入判分链路  
**And** 所有步骤有 requestId/埋点，重复请求不重复扣额度

### Story 5.2: 额度用尽降级与购买意向引导
As a learner,
I want 额度用尽时隐藏录音入口，提供降级路径与购买引导，
So that 我能继续以“已学会/我不会”方式练习并考虑升级。

**Acceptance Criteria:**
**Given** 系统判定今日额度已用尽  
**When** 用户进入复习/录音场景  
**Then** 录音入口隐藏，仅露出“已学会/我不会”与购买/升级入口  
**And** 点击购买/升级记录埋点（意向），未打断当前流程  
**And** 文案说明不扣额度、可次日刷新或购买

### Story 5.3: 额度/判分埋点与手动通过/放弃监测
As a product team,
I want 全量埋点覆盖判分、额度用尽、手动通过、放弃/沉默，
So that 我们能监控转化与漏斗健康。

**Acceptance Criteria:**
**Given** 用户进行判分、额度用尽、手动通过或放弃/沉默  
**When** 事件发生  
**Then** 记录埋点（ai_scored/failed, quota_exhausted, manual_pass, give_up/silent 等）含 requestId/userId/上下文  
**And** 埋点不中断主流程；失败有重试或兜底策略  
**And** 数据可在仪表盘/监控中区分场景

### Story 5.4: 本地提醒配置与节奏
As a learner,
I want 配置晨/晚提醒和静音窗口，即使没开通知也能收到应用内提醒，
So that 我能保持复习节奏且不被打扰。

**Acceptance Criteria:**
**Given** 用户进入提醒设置  
**When** 配置时间窗口与静音时段  
**Then** 已授权通知时按配置发送本地通知；未授权时提供应用内提醒  
**And** 可随时修改/关闭提醒；静音窗口内不推送  
**And** 设置变更持久化且在跨会话保持一致

## Epic 6: 跨端一致与洞察

用户在多端保持队列/SRS/额度/PendingScore 一致，并通过仪表盘与总结页获得洞察。  
**FRs covered:** FR17, FR18, FR19  
相关 NFR：可靠性（同步成功率 ≥99.5%）、幂等（opId/requestId）、性能（仪表盘/列表流畅）、可用性（状态清晰）、可观测性（同步/仪表盘埋点）

### Story 6.1: 多端同步与幂等（队列/SRS/额度/PendingScore）
As a learner,
I want 在任意端都能看到一致的队列/SRS/额度/PendingScore 状态，
So that 我切换设备时不会重复扣额度或错乱进度。

**Acceptance Criteria:**
**Given** 用户在多端切换或重新打开应用  
**When** 系统拉取并写回队列/SRS/额度/PendingScore  
**Then** 状态一致，无重复扣额度/重复判分；使用 requestId/opId 幂等  
**And** 异常/超时有重试与兜底，失败不写入错误状态  
**And** 成功率监控≥99.5%，异常有日志/埋点

### Story 6.2: 仪表盘与即时入口
As a learner,
I want 在仪表盘查看今日待学习/待复习/完成数与趋势，并可一键进入学习/复习，
So that 我能快速了解负荷并立即开始。

**Acceptance Criteria:**
**Given** 用户打开仪表盘  
**When** 数据加载完成  
**Then** 显示今日待学习/待复习/完成数、趋势与关键指标  
**And** 提供“一键进入学习/复习”入口，状态与队列一致  
**And** 数据加载流畅，错误有提示与重试

### Story 6.3: 复习总结与建议
As a learner,
I want 在复习完成后看到总结（通过/失败/重录）并获得下一步建议，
So that 我能根据表现调整学习。

**Acceptance Criteria:**
**Given** 用户完成一轮复习  
**When** 系统生成总结  
**Then** 展示通过/失败/重录统计与关键建议（如回访/再练）  
**And** 不影响队列/SRS 状态；数据与埋点一致  
**And** 总结可从历史记录中查看，加载失败有提示/重试


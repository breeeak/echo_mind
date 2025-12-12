---
stepsCompleted: [1, 2, 3, 4, 7, 8, 9, 10, 11]
inputDocuments:
  - docs/analysis/product-brief-EchoMind-2025-12-10.md
documentCounts:
  briefs: 1
  research: 0
  brainstorming: 0
  projectDocs: 0
workflowType: 'prd'
lastStep: 11
project_name: 'EchoMind'
user_name: 'Marshall'
date: '2025-12-10'
---

# Product Requirements Document - EchoMind

**Author:** Marshall
**Date:** 2025-12-10

## Executive Summary

EchoMind 提供多端（iOS/Android/H5/PC Web）“强制语音输出”的闭环背诵与记忆训练，结合 AI 语义评分与 SRS 调度，解决学习者“虚假掌握”与临场卡壳问题。

### What Makes This Special
- 强制语音输出 + 语义比对：拒绝默念式作弊，必须开口背诵。
- 词句级高亮漏/错，给出 0-100 分，提供可操作的纠错路径。
- 分数驱动的 SRS 调度，自动安排下一次复习，避免凭感觉。
- 多端统一：移动端与 Web 统一体验与计数口径。

## Project Classification
**Technical Type:** web_app + mobile_app  
**Domain:** edtech  
**Complexity:** medium  
**Project Context:** Greenfield - new project

该项目聚焦学习场景，需兼顾隐私与可访问性，重视多端一致性与性能。

## Success Criteria

### User Success
- 纠错闭环率 ≥ 40%：同一 Session 内未过→10 分钟内重录并通过。
- 首测“惨案”率 20%-40%：保持挑战感但不致流失。
- SRS 准时履约率 ≥ 80%：完成 / 今日应复习。
- 放弃/沉默比率 < 10%：点击“我不会”或录音超时未提交占比。
- 手动通过占比 < 10%：大量手动通过意味着判分体验或额度有问题。

### Business Success
- Day-1 激活闭环 ≥ 30%：注册→建卡→录音→评分。
- 配额触顶率 ≥ 15%：验证稀缺性/付费潜力。
- 购买意向点击率 ≥ 5%：额度用尽弹窗中“去升级/购买”点击。
- D30 留存 ≥ 15%。

### Technical Success
- 判分时延（E2E）：短语音 <30s P90 ≤ 6s；长语音 30-180s P90 ≤ 20s（异步交互）。
- ASR 成功率 ≥ 85%（剔除静音/噪音）。
- 麦克风授权率 ≥ 70%（漏斗关键）。
- 多端同步成功率 ≥ 99.5%（SRS 状态不丢）。
- 崩溃率（Crash-free Sessions）≥ 99.5%。

### Measurable Outcomes
- 周/月监控上述指标；当 SRS 准时履约 <80% 或手动通过/放弃 >10% 时，调整配额/判分体验/交互节奏。

## Product Scope

### MVP - Minimum Viable Product
- 多端（iOS/Android/H5/PC Web）“点击开始→点击结束”录音，AI 语义评分+词句级高亮，SRS 调度，双队列仪表盘，基础配额与额度用尽拦截，必需权限引导与同步。

### Growth Features (Post-MVP)
- 流式实时反馈；多模态生卡（拍照生成 QA）；垂直教练（雅思/规培/法考等）；P2P 对战/督学。

### Vision (Future)
- 完整“AI 教练”平台：丰富题库、智能推荐、跨端无缝体验与更强个性化模型。

## User Journeys

### Journey 1: 晨间复习闭环（核心用户·成功路径）
- 开场：通勤前收到晨间提醒，看到今日待复习 15 张。
- 行动：点击“开始复习”，首卡录音（<30s），AI 3-6s 返回分数 75，并高亮漏读，自动排期下一次。
- 成果：当日完成队列，仪表盘清零，收到“今日已完成”反馈，建立正向循环。
- 需求要点：录音授权引导、短语音低时延判分、词句级高亮、SRS 写回与计数同步、完成反馈。

### Journey 2: 噪音/失败与恢复（核心用户·错误路径）
- 开场：地铁噪音导致 STT 低置信度，提示重录且不扣额度。
- 行动：重录后得分 55，卡片回插队尾；再次出现时用户在安静环境录音，得分 82 通过。
- 成果：纠错闭环完成，用户理解产品“真在听”，放弃/沉默保持 <10%。
- 需求要点：静音/低置信度检测与重录、不通过回插队尾且不打断当前卡、异步长语音判分提醒、放弃/沉默指标监控。

### Journey 3: 多端切换与同步（跨设备一致性）
- 开场：上午手机学习新卡（入队列 B），下午 PC Web 继续复习。
- 行动：PC Web 拉取最新队列与 PendingScore，判分通过后更新 SRS，手机端刷新后保持一致。
- 成果：多端数据同步成功率 ≥99.5%，无重复背诵或计数错乱。
- 需求要点：跨端队列/配额/SRS 幂等同步，PendingScore 续传与回调，崩溃率 ≥99.5%，时间区/时区一致性。

### Journey 4: 额度用尽与付费意向（稀缺性验证）
- 开场：高频练习用户当日触发额度用尽弹窗。
- 行动：可选“已学会/我不会”继续流程，或点击“去升级/购买”查看权益。
- 成果：配额触顶率 ≥15%，购买意向点击率 ≥5%；手动通过占比 <10%。
- 需求要点：额度检测与友好拦截，手动通过写入短间隔回访，付费入口曝光与埋点。

### Journey Requirements Summary
- 录音/判分：授权引导；短/长语音分级时延目标；低置信度/噪音重录；异步判分不打断当前卡。
- 队列/SRS/计数：回插失败卡；手动通过短间隔回访；跨端幂等同步；PendingScore 续传；日切/时区一致。
- 配额/商业化：额度用尽拦截与手动通道路由；购买意向点击埋点；配额/手动通过/放弃监控。
- 体验安全性：崩溃率与同步成功率 ≥99.5%；放弃/沉默 <10%；手动通过 <10%。

## Mobile App Specific Requirements

### Project-Type Overview
- 多端统一：iOS / Android / H5 / PC Web 单代码库，移动优先，响应式布局，PC 端需键盘快捷键（如 Space 录音、Ctrl+Enter 提交）。
- 关键能力：麦克风录音、异步判分、额度与队列同步；无离线判分。

### Technical Architecture Considerations
- 录音与权限：统一适配器，优先系统/浏览器能力；麦克风授权必需，授权率目标 ≥70%；静音/噪音检测，失败不扣额度。
- 数据与同步：SRS 状态、额度、PendingScore 幂等同步，多端一致性 ≥99.5%；崩溃率 ≥99.5%。
- 安全与隐私：音频上传需鉴权；音频云端保留 7 天、客户端仅缓存最近一次并覆盖；HTTPS/TLS 全链路。
- 性能：短语音判分 P90 ≤6s，长语音 P90 ≤20s（异步交互）；复习卡切换 60fps。

### platform_reqs
- 移动端：主流 iOS/Android；Web：Chrome/Edge/Safari 近两版，PWA 次之。
- 单代码库 + 媒体查询适配；PC 内容居中避免拉伸。

### device_permissions
- 必需：麦克风（录音/判分）；通知（本地提醒，可选）。
- 提示：用途说明 + 再授权入口；未授权时降级“已学会/我不会”。

### offline_mode
- 不支持离线判分；需联网录音与评分。

### push_strategy
- MVP 本地通知为主；额度/队列完成/晨晚提醒。无 APNs/FCM 后台推送。

### store_compliance
- 权限文案包含录音用途；隐私条款告知音频保留 7 天用于争议；崩溃/日志不含敏感内容。

## Web App Specific Requirements

### Project-Type Overview
- SPA/PWA 风格，App-like 使用；SEO 低优先，重视性能与可访问性、键盘操作。

### browser_matrix
- Chrome/Edge/Safari 近两版；不支持特性需降级提示（录音格式/权限）。

### responsive_design
- 移动优先，PC 居中；统一组件在移动用 Sheet/BottomSheet，Web 用 Drawer/Modal；键盘快捷键支持。

### performance_targets
- 首屏加载：≤1.5s P50 / ≤2.5s P90；交互 <100ms；判分时延同上。

### accessibility_level
- 遵循基础可访问性：可聚焦、键盘可用、ARIA/标签正确；语音录制入口可键盘触发。

### Implementation Considerations
- 录音适配：MediaRecorder 与原生封装统一转码（Opus 16kHz），静音检测与超时（180s）保护。
- 异步判分：提交即跳下一卡，结果回插/提示；低置信度允许重录且不扣额度。
- 幂等与限流：判分调用需 opId 预扣/提交/回滚额度；网关多维限流。

## Project Scoping & Phased Development

### MVP Strategy & Philosophy
**MVP Approach:** Problem-Solving + Experience（核心闭环 + 流畅判分体验）  
**Resource Requirements:** 小中型团队（前端/移动 1-2，后端 1-2，QA 1，PM/设计各 0.5-1），单代码库多端交付。

### MVP Feature Set (Phase 1)
**Core User Journeys Supported:** 核心复习闭环、失败/重录、跨端同步、额度用尽场景。  
**Must-Have Capabilities:**
- 录音/判分闭环：点击录音→异步判分→词句高亮→SRS 写回；短/长语音时延目标；低置信度重录；失败回插队尾；额度/手动通过逻辑。
- 队列与 SRS：双队列计数、日切/时区、PendingScore 续传、手动通过短间隔回访；同步幂等。
- 配额与埋点：额度用尽拦截；购买意向点击埋点；手动通过/放弃/沉默/纠错闭环等指标。
- 多端一致性：iOS/Android/H5/PC Web 一致体验；键盘快捷键；崩溃率/同步成功率 ≥99.5%。
- 基础通知：本地晨/晚提醒，权限引导。

### Post-MVP Features
**Phase 2 (Growth):** 流式实时反馈；多模态生卡（拍照生成 QA）；垂直教练（雅思/规培/法考）；更丰富埋点/看板；PWA 强化。  
**Phase 3 (Expansion):** P2P 对战/督学；平台化题库/社区；智能推荐；更强个性化模型。

### Risk Mitigation Strategy
- 技术：判分时延/异步稳定性 → 超时不扣额度、重试 1 次、回插队尾；录音兼容与权限引导。  
- 市场：需求刚性/稀缺性 → 监控配额触顶/购买意向；若低于阈值，调整配额、文案、曝光。  
- 资源：若人力不足 → 优先 MVP 闭环（录音判分 + SRS + 额度 + 同步），流式与多模态可延期。

## Functional Requirements

### Account & Access
- FR1: 用户可注册/登录并管理会话（手机号/邮箱验证码），查看今日剩余额度/刷新规则。
- FR2: 未授权麦克风时，系统提示用途并引导授权；拒绝后仍可浏览但录音入口禁用，提供“已学会/我不会”替代。
- FR3: 通知权限可配置，未授权时仅提供应用内提醒。

### Cards & Decks
- FR4: 用户可创建/编辑/删除卡片组与卡片（问题/答案，基础 Markdown），支持连续添加。
- FR5: 用户可将新卡加入今日学习池（手动/推荐），查看今日待学习/待复习计数。

### Learning (Input)
- FR6: 用户在学习模式查看问答，显/隐答案，上一张/下一张，标记“已学”推入复习队列或“暂不”回队尾。
- FR7: 系统记录学习进度，支持断点恢复到未完成位置。

### Review & Scoring (Output)
- FR8: 用户在复习模式仅看问题，点击“开始录音/结束录音”提交音频（≤180s），或点击“我不会”直接失败。
- FR9: AI 判分返回分数与词句级高亮，未通过回插当前 session 队尾；短语音/长语音异步判分，失败或低置信度提示重录且不扣额度。
- FR10: 额度用尽时，用户可选择“已学会/我不会”，不再调用判分，系统写入短间隔回访。
- FR11: PendingScore 队列可在多端续传/重试，判分完成后更新 SRS 与队列计数。

### SRS & Scheduling
- FR12: 系统基于分数/质量更新 SRS（SM-2 变体），计算 nextReviewAt，并在到期时推入待复习；日切按用户时区。
- FR13: 失败或“我不会”回流待学习队列；手动通过写短间隔回访；逾期/待复习计数在仪表盘展示。

### Quota & Billing Intent
- FR14: 系统跟踪当日判分额度，额度用尽时拦截判分，弹出手动通过/去升级入口。
- FR15: 记录购买意向点击（去升级/购买）、手动通过、放弃/沉默、纠错闭环等埋点。

### Notifications
- FR16: 用户可配置本地晨/晚提醒时间与静音窗口；若有待学习/待复习则触达，否则不提醒。

### Cross-Device & Sync
- FR17: 多端同步卡片、队列、SRS 状态、配额与 PendingScore，保证一致性；时间/时区一致渲染。

### Dashboard & Reporting
- FR18: 仪表盘显示今日待学习/待复习/完成数、趋势；可一键进入学习或复习。
- FR19: 复习总结页展示通过/失败/重录情况与下一步建议。

### Safety & Fallback
- FR20: 录音异常（静音/噪音/超时/后台）提供提示与重录，不扣额度；服务异常/超时返回可重试或“我不会/已学会”路径。

## Non-Functional Requirements

### Performance
- 录音提交→判分：短语音 <30s P90 ≤ 6s；长语音 30-180s P90 ≤ 20s（超时不扣额度，允许重试 1 次）。
- 首屏加载：≤1.5s P50 / ≤2.5s P90；交互响应 <100ms；复习卡切换保持 60fps。

### Reliability & Availability
- 崩溃率（Crash-free Sessions）≥ 99.5%。
- 多端同步成功率 ≥ 99.5%（SRS、队列、配额、PendingScore 幂等）。
- 判分超时/服务异常：不扣额度，回插队尾，可重试或走“我不会/已学会”。

### Security & Privacy
- 全链路 HTTPS/TLS；判分上传鉴权与限流，opId 预扣/提交/回滚额度幂等。
- 音频：客户端仅缓存最近一次录音并覆盖；云端保留 7 天用于争议；敏感日志不含音频/个人明文。
- 数据最小化：仅收集判分必需元数据；隐私条款告知用途/保留策略；验证码登录频控。

### Accessibility
- 键盘可操作（录音入口/快捷键），可聚焦、ARIA/标签正确；颜色对比满足阅读。
- 多端一致：PC 提供快捷键（如 Space 录音、Ctrl+Enter 提交）。

### Scalability
- 判分/ASR 接口网关多维限流与预扣额度；超出配额时降级为手动通过/排队。
- 队列/计数缓存 + 异步刷新；日切/时区一致。

### Integration
- 判分/ASR 第三方服务可配置与降级；失败/超时回退统一（不扣额度 + 重试一次）。
- 浏览器录音兼容降级（格式/权限），不可用时提示可用“已学会/我不会”。

### Observability & Data
- 埋点：ai_scored/failed，recording_submitted（时延/静音），配额用尽，手动通过，放弃/沉默，纠错闭环率。
- 日志/APM 抽样，避免敏感内容；异常与超时可观测。

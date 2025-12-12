---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
inputDocuments:
  - docs/prd.md
  - docs/archive/myPRD.md
  - docs/analysis/product-brief-EchoMind-2025-12-10.md
workflowType: 'ux-design'
lastStep: 14
project_name: 'EchoMind'
user_name: 'Marshall'
date: '2025-12-10'
---

# UX Design Specification EchoMind

**Author:** Marshall
**Date:** 2025-12-10

---

<!-- UX design content will be appended sequentially through collaborative workflow steps -->
### 资产与链接
- 线框（中保真，移动优先，多端组合）：`docs/diagrams/wireframe-2025-12-10T00-00-00.excalidraw`
- 主题（Classic Wireframe）：`docs/diagrams/theme.json`
- 评审图：`docs/diagrams/wireframe-2025-12-10T00-00-00.png`


## Executive Summary

### Project Vision
EchoMind 通过“强制语音输出 + AI 语义评分 + SRS 调度”打破学习者“虚假掌握”，在多端（iOS/Android/H5/PC Web）提供统一的背诵与记忆闭环，强调客观评分、词句级漏/错高亮、分数驱动的自动复习调度，确保在遗忘临界点被唤醒。

### Target Users
- 备考冲刺者（医考/法考/考公）：需要高精度复述，避免考场卡壳。
- 面试/话术准备者（程序员/销售/演讲者）：需要被指出漏点，提升口语复述流畅度。
- 高频自律学习者：希望用分数和节奏提醒保持复习韵律，接受严格客观判定。

### Key Design Challenges
- 录音与判分体验：权限获取、静音/噪音检测、180s 上限、异步判分时的“不中断”体验，低时延（短语音 P90 ≤6s，长语音 P90 ≤20s）。
- 多端一致性与幂等：队列/SRS/额度/PendingScore 在 iOS/Android/H5/PC Web 的幂等同步，键盘快捷键（PC）。
- 额度与降级路径：当日 AI 额度用尽的清晰引导（“已学会/我不会”）、配额提示与购买意向引导。
- 可访问性与容错：键盘可用、ARIA/对比度，弱网/超时/低置信度的容错与回插队尾逻辑。

### Design Opportunities
- “被抓包”式反馈：词句级高亮 + 分数曲线，让用户感知真实进步，提升复背意愿。
- 节奏与动机：仪表盘 + 晨/晚提醒 + “纠错闭环率”反馈，强化正循环。
- 安全感与透明度：明确额度/判分耗时/隐私与音频保留 7 天说明，减少焦虑与流失。
- 流畅的跨端衔接：无缝继续 PendingScore、键盘快捷键、深色模式一致体验，降低环境切换成本。

## Core User Experience

### Defining Experience
- 核心动作：一键录音 → 提交 → 异步判分返回分数与词句高亮 → 队列/调度自动更新，用户不中断继续下一张。
- 关键价值：强制语音输出 + 客观分数 + 立即可见的漏/错反馈，驱动“再练一次”与 SRS 调度。
- 场景节奏：碎片时间复习，短录音低时延；长录音异步不中断。

### Platform Strategy
- 多端一致：iOS / Android / H5 / PC Web，同一代码库，移动优先，PC 有键盘快捷键（Space 录音、Ctrl+Enter 提交）。
- 交互形态：主要触控 + PC 键鼠，录音入口显著；深色模式必备。
- 权限与设备：麦克风权限引导、静音/噪音检测；无离线判分，弱网需兜底。
- 同步：队列/SRS/额度/PendingScore 幂等同步；跨端继续未完成的 PendingScore。
- 额度：当日 AI 额度用尽时只露出“已学会/我不会”降级路径，并提示 6h 回访。

### Effortless Interactions
- 录音起止：开始/结束一键，录音中有计时与音量条，静音/超时自动提示，不扣额度。
- 判分等待：提交后立即进入下一张，后台判分，结果回插或静默通过。
- 回插与重录：低置信度/失败自动回插队尾并提示，重录不扣额度。
- 权限/额度提示：首次麦克风请求与额度不足提示简短、可重试，不打断主流程。
- 快速继续：跨端或重开时可从 PendingScore/队列当前位置继续。

### Critical Success Moments
- 首次判分体验：首测 6s 内返回并高亮差异，建立“被抓包”的真实感而不挫败。
- 异常兜底：弱网/超时/静音的反馈清晰且可重试，不丢额度，不丢队列进度。
- 额度用尽转折：明确手动通过与再次回访时间，避免用户以为“无法继续”。
- 跨端一致：在另一端继续复习时，看到同样的队列/待判分状态，信任不被破坏。
- 复习总结：显示通过率/重录次数/下一步建议，驱动下一次打开。

### Experience Principles
- 说完即走：录音与提交必须零阻力，任何卡顿都会伤害核心价值。
- 判分不中断：异步判分不打断节奏，结果以非阻塞方式回插/提示。
- 透明且可恢复：权限、额度、弱网、低置信度都需清晰可恢复，不扣额度不丢进度。
- 多端一致与可访问：统一交互模式，键盘可用，ARIA/对比度合规，深色模式等价体验。
- 数据幂等先行：队列/SRS/额度/判分调用全链路幂等，防重复扣减与状态错乱。

## Desired Emotional Response

### Primary Emotional Goals
- 自信且被支持：用户相信系统“真在听”，并能帮他们抓出漏点、提升复述。
- 轻盈而专注：复习节奏顺畅、不被打断，注意力集中在表达本身。
- 安全感与掌控感：额度、判分、隐私/音频处理透明，弱网/异常有清晰兜底。

### Emotional Journey Mapping
- 初次接触：好奇且安心——简单上手、权限说明清楚。
- 核心使用（录音+判分）：被“抓包”但不挫败——6s 内得到分数与高亮，知道下一步该怎么改。
- 任务完成：成就与轻松——看到通过率/重录次数/下一步建议，感觉可持续进步。
- 异常场景：冷静可恢复——弱网/超时/静音有明确提示、不扣额度、可重试或降级“我不会/已学会”。
- 再次回访：信任与期待——跨端继续 PendingScore/队列原位，数据一致，节奏连贯。

### Micro-Emotions
- 信任 vs 怀疑：通过明确权限/隐私说明、分数由来、音频保留 7 天的透明度建立信任。
- 被抓包的“真实感” vs 挫败：词句级高亮 + 具体改进引导，避免空泛批评。
- 掌控 vs 焦虑：额度/队列/判分状态随时可见，弱网/超时不扣额度，提示可重试。
- 兴奋/成就 vs 困顿：重录后提分的即时反馈，避免长时间等待或卡死。

### Design Implications
- 反馈节奏：提交即跳下一张，判分结果异步非阻塞，Toast/横幅补充差异，保持流畅。
- 透明性：权限/额度/判分耗时/隐私说明前置且简短；结果来源（分数/高亮）可解释。
- 容错：静音/噪音/超时/低置信度 → 不扣额度 + 回插队尾 + 重录入口。
- 成就提示：总结页显示通过率、纠错闭环、下一步建议，强化正向循环。
- 跨端连续性：PendingScore 和队列位置在任意端可继续；PC 键盘快捷键保持节奏感。

### Emotional Design Principles
- “真在听，也帮你过”：反馈具体、可操作，避免空泛。
- “不中断的流”：任何等待都应异步、非阻塞，结果回插即可。
- “先安再快”：权限/隐私/额度与异常兜底先建立安全感，再追求时效。
- “掌控在手”：状态透明、可重试、可降级，用户始终知道下一步。

## UX Pattern Analysis & Inspiration

### Inspiring Products Analysis
- Duolingo（语言学习）
  - 即时反馈音效（正/负提示音，降低挫败感，强化正向条件反射）
  - 错误差异高亮（Diff View，直接标出漏/错段落）
  - 连胜火焰（Streak，利用损失厌恶维持留存）
- ChatGPT 移动端（语音交互）
  - “有生命力”的动态波形，传递“我在听”安全感
  - 录音开始/结束轻微震动，盲操作友好
  - 流式打断，操作区域大且响应灵敏
- Linear / Notion（效率与键盘）
  - 键盘优先，主要操作全键盘完成
  - 乐观 UI，操作即时生效，后台同步
  - 精致深色模式，高对比不刺眼，长时间使用舒适

### Transferable UX Patterns
- 导航/节奏：乐观 UI + 队列即时流转（提交即跳下一张，后台判分/同步）；Streak 入口明确可视。
- 交互：动态波形 + 触感反馈 + 大型 Toggle 区域（开始/结束录音）；可随时打断；键盘快捷键（Space 开始/结束，Ctrl+Enter 提交）。
- 视觉/反馈：正/负音效；词句级差异高亮（绿色正确/红色漏错）；深色模式参考 Linear 的高对比深灰。
- 复习动机：连胜火焰/连续天数展示；纠错闭环率/重录提分反馈。

### Anti-Patterns to Avoid
- 判分阻塞：提交后等待转圈，打断节奏。
- 生硬提示：只说“错了”不标差异，或音效刺耳/过长。
- 微交互缺失：无触感/波形，用户不确定是否在录。
- 深色模式糊成一片：对比度不足、Tag/高亮失真。
- 键盘/触控小目标：快捷键不一致，按钮热区过小导致误触/漏触。

### Design Inspiration Strategy
- 采纳：
  - 动态波形 + 开始/结束轻震动 + 正/负音效 → 增强“我在听”与条件反射式反馈。
  - 词句级 Diff 高亮（红/绿）+ 乐观 UI 队列流转 → 维持节奏并降低挫败。
  - 连胜/Streak + 纠错闭环率指标 → 驱动留存与再练。
- 调整：
  - 录音 Toggle 大热区 + 键盘快捷键并行，兼顾触控/键鼠；弱网时仍可“我不会/已学会”降级。
  - 深色模式用高对比深灰方案，确保 Tag/高亮在暗色下可读且不过饱和。
- 避免：
  - 阻塞式判分等待；刺耳或过长的错误提示音；仅文本报错无差异视图；暗色对比度不足。

## Design System Foundation

### 1.1 Design System Choice
- 主题化体系（Token-first）：采用可定制的主题化方案，Web 以 Tailwind（或等价 Utility + Design Tokens）搭配无样式可访问组件库（如 Radix/Headless UI）；移动端遵循同一设计 Token（色板/间距/字号/阴影/圆角），以轻量组件库封装（React Native 等同类）实现多端一致。

### Rationale for Selection
- 速度与一致性：现成可访问组件 + Utility 原子类，加速交付，同时保持跨端一致的设计 Token。
- 品牌与差异化：可用 Token 自定义深色模式与高对比度方案，满足夜间复习与视觉差异化需求。
- 多端适配：单代码库多端（iOS/Android/H5/PC Web）共享 Token；PC 端需键盘友好，可选 Radix/Headless 提供的可访问焦点与快捷键支持。
- 可维护性：Token-first 便于后续品牌迭代与暗色/亮色切换，减少全局改色成本。

### Implementation Approach
- Token 体系：定义颜色（亮/暗双主题）、字体/字号、行高、间距、圆角、阴影、动画/动效时长、音效与触感反馈的触发规则。
- Web：Tailwind + Radix/Headless UI（或等价的无样式组件）封装成设计体系；保留键盘可访问（Focus ring、ARIA）与快捷键（Space、Ctrl+Enter）。
- 移动端：复用 Token（JSON/YAML），在 React Native/Flutter 等层实现对应组件（Button/Modal/Sheet/BottomSheet/Toast/Drawer），保持波形/音效/震动接口一致。
- 状态与反馈：为录音中/判分中/低置信度/额度不足等状态定义语义色与交互反馈（音效/震动/Toast/横幅）。

### Customization Strategy
- 主题：亮/暗双主题 + 高对比度兜底；色板围绕品牌主色 + 中性色阶，确保暗色模式下 Tag/高亮可读。
- 组件层：优先用 Radix/Headless 基座，按 EchoMind 需求封装“录音按钮/波形区域/判分反馈条/队列卡片/Streak 展示”等复合组件。
- 无障碍：统一 Focus 样式、键盘可用、ARIA/语义标签；音效/震动作为可配置的辅助反馈，默认开启可静音。
- 规范落地：出一份 Token 表与组件用法示例（示意图/截图占位），确保前后端/多端一致实现。

## 2. Core User Experience

### 2.1 Defining Experience
- “说完就走”的复习闭环：点击开始录音 → 说完点击结束 → 立即跳到下一张；后台异步判分返回分数与词句级高亮；队列/SRS/额度自动更新，不打断节奏。
- 核心记忆点：被“抓包”式高亮 + 低挫败的重录机会；跨端可续播 PendingScore。

### 2.2 User Mental Model
- 期望“像口语陪练/考试官”：说完后迅速给分和漏点，越快越可信。
- 现有痛点：背诵类 App 往往要等待或只给通过/不通过；不标差异、判分延迟、弱网时丢进度。
- 迁移心智：语音助手的“我在听”波形 + 录音机的开始/结束按钮 + 卡片队列（待学习/待复习）。

### 2.3 Success Criteria
- 时效：短语音判分 P90 ≤6s；提交即跳下一张无阻塞；弱网/超时不扣额度且可重试。
- 反馈：分数 + 词句级差异高亮；正/负音效 + 触感；低置信度明确提示。
- 流畅度：键盘/触控皆可盲操作（Space/大按钮）；波形实时呼吸，状态清晰。
- 可靠性：PendingScore 可跨端续传；队列/SRS/额度幂等，不出现重复扣减或错乱。

### 2.4 Novel UX Patterns
- 结合熟悉模式的创新：录音机式 Toggle + 聊天波形的“我在听” + 乐观 UI 队列流转 + 词句级 Diff。
- 教育方式：首轮新手引导演示一次“开始/结束/回插重录/结果高亮”，提供可跳过的 10 秒动效演示。

### 2.5 Experience Mechanics
- Initiation：卡片问题展示；显著的“开始录音”按钮（或 Space）；波形即刻出现，轻震动确认开始。
- Interaction：录音中显示计时/波形；可再次点击结束或按快捷键；可随时打断。
- Feedback：提交瞬间卡片飞走进入下一张；后台判分完成后，如失败/低置信度则 Toast + 回插队尾；成功则静默通过。音效/震动区分正负；Diff 高亮展示（红漏/错，绿正确）。
- Completion：本次卡片判分写入 SRS/队列/额度；会话内剩余数更新；全部完成后进入总结页（通过率、重录次数、下一步建议）。

## Visual Design Foundation

### Color System
- 基调与目标：自信（清晰对比）、轻盈专注（克制饱和度）、安全感（稳定的中性色阶、明确状态色）。
- 亮/暗双主题建议：
  - Primary：明快但不过饱和的蓝绿系（如 #2F80ED / 暗主题下略降亮度至 #2B6CCB），用于主 CTA/选中。
  - Success：#12B76A / 暗：#27C080。
  - Warning：#F79009 / 暗：#FFB547。
  - Error：#F04438 / 暗：#FF6B6B。
  - Neutral：灰阶 10-100，保证暗色背景下文字对比 WCAG AA（正文对比度≥4.5）。
  - 语义高亮：Diff 视图用红/绿文字与淡色背景块（浅红/浅绿）并保持对比度；暗色下降低背景饱和度避免眩光。
- 音效/触感状态色映射：正反馈沿用 Success，负反馈沿用 Error，与音效/震动一致。

### Typography System
- 语气：现代、克制、可信；阅读量以短句/要点为主，偶有中等段落说明。
- 字体建议：San-serif 可读型（如 Inter / SF Pro / Roboto）；中文可用思源黑体/苹方等等宽度稳定的无衬线。
- 层级（可用 1.25 倍或 1.2 倍比例）：H1/H2/H3/Body/Caption，行高 1.4-1.6 以提升可读性。
- 可访问性：正文最低 14px（移动端 15-16px 更佳）；标题与正文对比度遵循 WCAG AA。

### Spacing & Layout Foundation
- 间距：8px 基线，必要时 4px 微调；组件内外保持倍数节奏（8/12/16/20/24）。
- 密度：练习/复习主流程保持中等密度，重点露出录音按钮/波形与卡片内容；设置/摘要页可更紧凑。
- 栅格：移动单栏；平板/小型桌面 8/12 列；桌面 12 列，内容居中，最大宽度 1200px 左右，卡片/队列区域居中且留白。
- 交互热区：移动端按钮/录音区域 ≥48x48px，PC 保证大键可点击并配合快捷键。

### Accessibility Considerations
- 对比度：正文/主要文本满足 AA（≥4.5），主按钮文字与背景对比同级；暗色模式注意 Tag/高亮对比。
- 状态反馈多通道：颜色 + 图标/文案 + 音效/震动；弱网/低置信度明确提示且不扣额度。
- 键盘可用性：Focus 样式统一且可见；Space/Enter/快捷键可操作录音与提交；ARIA/语义标签完整。
- 动效与波形：节奏克制，避免大幅闪烁；提供动效/音效可静音开关；录音/判分中的动效不遮挡主要信息。

## Design Direction Decision

### Design Directions Explored
- 已生成 6 个方向 (A-F) 的 HTML 展示，路径：`docs/ux-design-directions.html`
  - A Calm Clarity：轻量留白 + 柔和主色，突出录音 CTA。
  - B Bold Contrast：高对比深色基调，夜间友好，Diff 高亮清晰。
  - C Card & Metric：指标驱动，突出 Streak 与纠错闭环率。
  - D Split Focus：左右分栏（题目+Diff / 波形+控制），适合桌面/平板。
  - E Minimal Flow：极简线框，降低干扰，突出 CTA 与状态。
  - F Action Dense：高密度操作台，快捷键提示与批量入口。

### Chosen Direction
- 推荐组合：A（轻量留白的基调） + B（暗色高对比夜间版）作为双主题，并吸收 C 的 Streak/闭环率呈现；桌面端可在 D 的左右分栏上实现。

### Design Rationale
- 贴合核心体验“说完就走”：A/E 的简洁与 CTA 聚焦保证节奏；B 提供夜间对比度；C 提供动机强化；D 支持桌面分栏效率。
- 情感目标：自信、安全、轻盈——通过高对比/清晰层级与不过饱和的主色实现；夜间模式保证舒适。
- 可实施性：基于已定 Token（亮/暗双主题），与 Tailwind + Radix/Headless 方案契合，可快速落地并保持无障碍。

### Implementation Approach
- 在 `docs/ux-design-directions.html` 中保留 6 个方向供比对；选用 A/B 作为主/暗主题参考，C 的指标组件与 Streak，D 的桌面分栏布局。
- 将选定元素拆为组件规格：录音区（波形+CTA）、Diff 高亮区、队列卡片、Streak/指标模块、快捷键提示条。
- 保持 Token 一致：颜色/间距/圆角/阴影/动效时长；亮暗双主题共用同一组件结构。

## User Journey Flows

### 晨间复习闭环（核心成功路径）
- 流程：进入待复习 → 开始录音 → 提交即跳下一张（乐观 UI）→ 异步判分 → 通过静默更新；失败/低置信度回插队尾并提示。
- 异常兜底：弱网/超时/静音不扣额度，可重录或“我不会/已学会”降级；PendingScore 可续传。
- 反馈：波形/音效/震动；Diff 高亮漏/错；进度与剩余可见。

### 噪音/失败与恢复（错误路径）
- 流程：录音检测静音/噪音 → 提示重录；判分低置信度 → 回插队尾重现；失败回流到今日待学习并保留重录机会。
- 异常兜底：超时/服务失败不扣额度，提示“稍后重试”并保留 PendingScore。

### 多端切换与同步（跨设备）
- 流程：设备 A 提交录音→PendingScore；设备 B 打开时拉取队列/PendingScore → 可继续重录或等待结果 → 结果回写后队列一致。
- 幂等：SRS/额度/队列/PendingScore 幂等；快捷键（PC）与触控（移动）一致操作模型。

### 额度用尽与付费意向（稀缺场景）
- 流程：检测额度耗尽 → 隐藏录音入口，露出“已学会/我不会”与付费/次日刷新提示 → 手动通过写 6h 回访（未验证） → Streak 不中断但标记待验证。
- 反馈：明确提示不扣额度；引导购买/升级但不阻塞复习。

### Journey Patterns
- 导航/节奏：提交即跳下一张（乐观 UI），结果异步回插队尾或静默通过。
- 决策：单步不超过 2-3 个选择（录音/结束，重录/我不会/已学会）。
- 反馈：颜色+文案+音效/震动三通道；Diff 高亮；进度/剩余可见。
- 设备一致：Space 开始/结束，Ctrl+Enter 提交；按钮热区≥48px，移动/桌面操作一致。

### Flow Optimization Principles
- 最少等待：判分异步，超时不扣额度；弱网可重录/降级。
- 可恢复：PendingScore 可续传；失败回插队尾且保留重录入口。
- 情绪管理：正/负音效与温和提示；Diff 给具体漏/错位置，降低挫败。
- 动机强化：Streak/纠错闭环率在总结/队列中可见，促成再练一次。

## Component Strategy

### Design System Components
- 基座：Tailwind Utility + Radix/Headless（可访问、无样式）+ 既有基础组件（Button/Input/Form/Select/Modal/Drawer/Toast/Tooltip/Progress/Badge/Accordion/Tabs）。
- 可直接复用：表单与权限提示（Modal/Drawer/Toast）、队列列表（List/Accordion）、进度（Progress/Badge）、快捷键提示（Tooltip/Popover）。
- Token 约束：颜色（亮/暗）、间距 8px 基线、圆角（按钮/卡片）、阴影、动效时长、音效/震动触发条件。

### Custom Components
- 录音主按钮 + 波形区（Recording CTA + Live Waveform）
  - Purpose：核心交互入口，盲操作友好。
  - States：idle/recording/disabled/low-confidence/error; hover/active/focus；显示时长/音量动态。
  - Accessibility：Space/Enter 触发；ARIA live “listening/recording”；可静音波形动效与音效。
- Diff 高亮视图（Semantic Diff Viewer）
  - Purpose：展示漏/错内容，降低挫败。
  - States：loading/partial/complete；颜色通道红/绿 + 文案提示；支持长文本滚动。
  - Accessibility：颜色+标记符号；屏幕阅读器朗读差异摘要。
- PendingScore 队列卡片
  - Purpose：展示待判分与重试入口。
  - States：pending/retryable/failed/processing；含“重录/重试”按钮。
  - Accessibility：键盘可聚焦操作；状态文案清晰。
- Streak & Metrics 模块
  - Purpose：显示连胜、纠错闭环率、待复习数。
  - States：正常/即将中断/已中断（提示补救）。
  - Accessibility：文案+图标，颜色不过饱和，兼顾暗色。
- 额度用尽/降级提示（Quota Exhausted Prompt）
  - Purpose：引导“已学会/我不会”与购买/次日刷新。
  - States：可用/耗尽/网络异常；按钮禁用态。
  - Accessibility：高对比，明确不扣额度说明。
- 快捷键提示条（Keyboard Helper）
  - Purpose：PC 端显示 Space/结束、Ctrl+Enter 提交。
  - States：默认/录音中/不可用；与焦点同步。

### Component Implementation Strategy
- 用 Radix/Headless 作为可访问交互基底，样式由 Tailwind + Token 驱动；移动端复用同一 Token，在 RN/Flutter 实现等价交互。
- 统一状态机：录音/判分/额度/网络/低置信度在组件层暴露一致的 state props，便于前后端协议对齐。
- 反馈多通道：颜色 + 文案 + 图标 + 音效/震动；提供关闭音效/动效的用户设置。
- 亮/暗双主题同构：组件不变结构，仅切换 Token。

### Implementation Roadmap
- Phase 1（核心闭环）：录音主按钮+波形、Diff 视图、PendingScore 卡片、Toast/Modal 反馈、快捷键提示条。
- Phase 2（动机与稀缺）：Streak & Metrics 模块、额度用尽/降级提示、总结页指标组件。
- Phase 3（增强与治理）：批量操作入口（Action Dense 版）、可视化设置（音效/动效开关）、高对比度无障碍主题。

## UX Consistency Patterns

### Button Hierarchy
- Primary：单一主 CTA（录音开始/结束/提交），使用主色；一屏仅一个主按钮。
- Secondary：次要动作（我不会/已学会/重录），浅色或描边；并列不超过 2 个。
- Tertiary/Ghost：设置、帮助、查看详情；保持可点击热区≥48px。
- States：default/hover/active/disabled/loading；Focus 可见；按下反馈轻微缩放/阴影。

### Feedback Patterns
- 成功：绿色+正向音效/轻震动；可选淡绿背景提示条。
- 错误/低置信度：红色或琥珀色 + 清晰文案“不扣额度/可重录”；支持回插队尾。
- 警告/耗尽：琥珀色提示额度/弱网；提供降级路径按钮。
- 信息：蓝色提示（PendingScore、后台判分中）；Toast 3-4s，重要异常用 Modal。
- 多通道：颜色+图标+文案+可选音效/震动，均可静音；暗色对比保持 AA。

### Form Patterns
- 布局：单列优先，分组清晰；标签上方；必填星号；错误内联提示。
- 校验：实时校验 + 提交时汇总；语音/权限类表单给出用途说明。
- 控件：选择/时间/时区等用原生友好控件或无障碍组件；键盘可操作。
- 提交：主要按钮在底部固定或首屏可见；禁用/Loading 状态清晰。

### Navigation Patterns
- 移动：底部主导航（练习/记忆库/我的）；关键录音入口在练习页首屏。
- 桌面/平板：顶部或左侧导航 + 右侧内容；可用左右分栏（题目/波形）。
- 快捷键：Space 开始/结束，Ctrl+Enter 提交；提示条在桌面可见。
- 路由：返回路径明确；PendingScore 状态在多端保持一致。

### Additional Patterns
- Modal/Overlay：用于权限、额度耗尽、确认类；支持键盘 Esc/Tab 循环；移动端用 BottomSheet 优先。
- Empty/Loading：空状态给行动按钮（去学习/去复习）；Loading 用骨架或 shimmer，不阻塞主要 CTA。
- 搜索/筛选：记忆库/卡片列表提供搜索与筛选；结果为空时提供重置入口。
- 状态标签：统一颜色语义（主/成功/警告/错误/信息）；Tag 在暗色下仍可读。

## Responsive Design & Accessibility

### Responsive Strategy
- 移动：底部导航（练习/记忆库/我的）；录音 CTA 置于首屏，单列布局，波形与题目垂直堆叠，按钮热区≥48px。
- 平板：双列可选（题目/Diff 与波形/控制分栏），触控优先，大号间距；可切换单列模式。
- 桌面：12 栏居中，左右分栏（题目+Diff / 波形+队列+PendingScore）；键盘快捷键提示可见；信息密度可略高。

### Breakpoint Strategy
- 建议移动优先，断点：≤767（移动）、768-1023（平板）、≥1024（桌面）；1200px 上限居中容器。
- 关键组件自适配：录音 CTA 与波形在窄屏垂直，宽屏并排；导航在移动用底部栏，桌面用侧/顶。

### Accessibility Strategy
- 目标：WCAG 2.1 AA。
- 对比度：正文与关键文案≥4.5:1，按钮文字与背景同级；暗色模式保留 Tag/高亮可读性。
- 键盘与屏阅：Space/Enter 操作录音；Ctrl+Enter 提交；Tab/Shift+Tab 循环，Focus 清晰；ARIA labels/roles 完整；波形状态用 ARIA live 简述“录音中/待判分/成功/失败”。
- 触控：触达≥44px（移动）；允许动效/音效静音；提供跳过链接/返回顶部。

### Testing Strategy
- 响应式：真机（iOS/Android 多型号）、浏览器（Chrome/Edge/Safari），弱网/慢 3G 体验；桌面多分辨率。
- 无障碍：自动化 (axe/Lighthouse)、屏阅（VoiceOver/NVDA/JAWS）、键盘-only 路径、色盲模拟、对比度检查。
- 用户测试：包含低带宽/夜间环境；邀请有无障碍需求用户体验录音/判分/队列流转。

### Implementation Guidelines
- 响应式：mobile-first 媒体查询；rem/%/vw 优先，避免固定 px；图片与波形 canvas 自适应；触控热区遵循 44/48px。
- 无障碍：语义 HTML；ARIA/labels/roles；Focus 管理与 Skip Link；高对比模式支持；表单实时校验 + 提交校验并文案明确“不扣额度/可重录”。


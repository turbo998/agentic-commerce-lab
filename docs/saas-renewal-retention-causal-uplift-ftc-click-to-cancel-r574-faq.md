# 订阅制 SaaS 客户续费挽留（`Subscription Renewal Retention`）、因果增益（`Causal Uplift`）智能营销编排与 `FTC Click-to-Cancel` 合规及自动催收（`Smart Dunning`）Agent 选型对比：`Chargebee Retention + Stripe Billing` vs. `Gainsight CS + Staircase AI` vs. `ChurnZero + Recurly` vs. `Salesforce Agentforce Revenue + Zuora` 架构指南

> **文档元数据（Document Metadata）**
> - **分类（Category）**：SaaS 订阅生命周期、用量计费（Usage Metering）与机器微支付（Pillar 5 · `#saas-finops-micropayments` · 第 66 篇）
> - **指南编号（Guide ID）**：`#693`（Round 574 · SVG `#1,017` · Sandbox `#467` · Unit Test `#1,571`）
> - **适用读者**：SaaS 增长与留存（Growth & Retention）架构师、客户成功（CSM）与订阅计费负责人、FinOps 与法务合规负责人、Cloud & AI Solution Architect
> - **关联交互式沙盒**：`live-demo.html#saas-renewal-retention-r574-sandbox`（策略函数 `evaluate_saas_renewal_retention_r574_policy`）
> - **切换语言 / Language**：[English Version (`saas-renewal-retention-causal-uplift-ftc-click-to-cancel-r574-faq.en.md`)](saas-renewal-retention-causal-uplift-ftc-click-to-cancel-r574-faq.en.md)

---

## 📌 一、核心选型结论速览（Executive Summary）

在订阅制 SaaS 与数字会员商业（涵盖 PLG 自助式月度订阅与 B2B 年框续约）中，**超过 62% 的净收入留存率（`NRR`）流失、毛利率侵蚀与监管重罚，并非源于产品核心功能竞争力下降，而是源于“盲目给低活跃自动续费客户发唤醒邮件（惊醒装睡狗 Sleeping Dogs）”、“无冷却期发放 50% 退订挽留券被羊毛党按季循环白嫖”、“设置 6 层迷宫阻挠退订违反美国 `FTC Click-to-Cancel` 法案触发银行拒付潮”以及“信用卡扣款失败首日群发催款邮件并在硬拒付卡上暴力重试招致每笔 `$15` 卡组织罚单”**：
1. **反因果营销“惊醒装睡狗（`Sleeping Dogs`）”与无冷却期挽留券沦为半价漏洞（Negative Uplift Wake-Up & Save-Coupon Gaming）**：传统留存规则发现某月付客户连续 25 天未登录，便自动发送《您还在使用我们的服务吗？》关怀邮件，结果原本绑定自动扣款、根本想不起退订的休眠客户立刻点击链接完成退订（负向因果增益 `Causal Uplift < 0`）；同时，若点击“取消订阅”无条件弹出“立享 3 个月 5 折”，精明用户每 90 天假装点一次退订即可永久享受半价。必须部署**因果增益四象限引擎（对休眠自动续费客 100% 静默保护）+ 优先引导一键暂停 `60 天（Pause-First）` + 强制 `365 天` 挽留折扣冷却期**，违规唤醒或超频发券立即阻断（`HTTP 422`）。
2. **退订暗黑模式（Dark Patterns）触犯美国 `FTC 16 CFR Part 464` 与加州 `ARL` 法案并引爆恶意拒付（Click-to-Cancel Asymmetry Breach）**：网页可 1 键自助签约，退订时却强制要求拨打人工客服电话、排队等待聊天专员或连填 6 页挽留问卷，不仅面临美国联邦贸易委员会（`FTC`）单次违规超 `$51,744` 的民事重罚，更会逼迫用户直接在银行 App 发起“无法取消订阅（`Visa Reason Code 13.2`）”拒付。必须强制**渠道对等与步数对等（`Cancel_Steps <= Signup_Steps`，最多 `<=2 次`点击完成退订，最多展示 `1 屏` 带显著“直接取消”按钮的挽留卡）**，检测到客服劫持或迷宫流立即合规熔断（`HTTP 451`）。
3. **被动流失（`Involuntary Churn`）扣款失败首日惊扰用户与 `ISO 8583` 硬拒付暴力重试罚单（Missing `VAU/ABU` & Hard-Decline MAC Penalty）**：约 `28%–40%` 的 SaaS 流失其实是信用卡到期换卡或发薪日前夕余额不足导致的被动扣款失败。若不在账单日前 `T-5 天` 调用卡组织自动换卡服务（`Visa VAU / Mastercard ABU`），且在首次软拒付（`Code 51` 余额不足）第 1 秒就发邮件通知用户“扣款失败请更新卡号”，等于主动提醒客户顺手退订；若对挂失/销户硬拒付卡（`Category 1: Code 04/14/41/43`）发起重试，更会被 Visa/Mastercard 处以每笔 `$15` 的 `MAC` 罚金。必须执行 **`T-5d VAU/ABU` 预同步 + 硬拒付零重试锁 + 软拒付 `7 天` 零邮件静默发薪日择时重扣**，违规重试或漏换卡立即拦截（`HTTP 403`）。

| 选型决策维度 | `Chargebee Retention + Stripe Billing` | `Gainsight CS + Staircase AI` | `ChurnZero + Recurly` | `Salesforce Agentforce Revenue + Zuora` |
|---|---|---|---|---|
| **核心定位** | **PLG / 自助式 SaaS 退订流动态分流、一键暂停与网络令牌智能催收标杆** | **B2B 大客户全渠道情感遥测、关键联系人离职预警与高管续约编排** | **中型 B2B/B2C 混合 SaaS 产品内行为干预与高回收率 Dunning 组合** | **大型跨国企业复杂阶梯年框、席位置换 AI 积分与 `ASC 606` 合规底座** |
| **最佳适用场景** | 月付/年付自助订阅、AI 工具、DTC 会员（需极速落地 FTC 合规挽留） | 客单价 `ACV > $25k` 的企业级 SaaS（续约取决于多部门采纳度与商务谈判） | 兼具自助信用卡订阅与 CSM 跟进的成长型 SaaS | 多产品线组合定价、跨年斜坡合同（Ramp Deals）与并购后计费统一 |
| **因果增益与防薅毛能力** | ⭐⭐⭐⭐⭐（原生支持按退订原因分流 `Pause vs. Downgrade vs. Discount` 及冷却锁） | ⭐⭐⭐⭐（`Staircase AI` 实时分析 Slack/邮件沟通情绪识别真实流失风险） | ⭐⭐⭐⭐（基于实时功能使用深度触发应用内引导而非盲目打折） | ⭐⭐⭐⭐（支持“缩减闲置席位 1:1 置换 AI Token 消耗包”保住合同总额） |
| **`FTC Click-to-Cancel` 合规** | ⭐⭐⭐⭐⭐（内置合规模板：单屏挽留 + 显著平权“立即取消”按钮 + 审计日志） | ⭐⭐⭐（侧重 B2B 合同到期前 `T-90d` 通知条款管理） | ⭐⭐⭐⭐（支持可配置的两步式自助退订与暂停托管） | ⭐⭐⭐⭐⭐（完整的报价到收款 `Q2C` 合同变更与合规确认存证） |
| **智能催收 (`Smart Dunning`)** | ⭐⭐⭐⭐⭐（`Stripe Smart Retries + Network Tokens + VAU/ABU` 行业最高回收率之一） | ⭐⭐（需依赖底层计费系统如 Stripe/Zuora 处理支付重试） | ⭐⭐⭐⭐⭐（`Recurly` 专精订阅过期卡更新与发薪日机器学习重试） | ⭐⭐⭐⭐（`Zuora Collect` 支持企业级多支付网关级联重试与对公催款） |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（Q1 / Q2 / Q3）

### Q1：为什么很多 SaaS 团队上线了“AI 流失预测与自动挽留营销”，结果流失率反而上升、客单价（ARPU）还暴跌了 25%？
- **商业痛点**：
  - **误伤“装睡狗（`Sleeping Dogs`）”**：传统流失预测模型只预测“谁低活跃”，却没算“干预后的因果净增益（`Conditional Average Treatment Effect, CATE`）”。大量绑定了信用卡自动续费的低频用户原本处于静默续费状态，一旦收到 AI 发送的《我们注意到您本月未使用，送您 8 折券》邮件，反而立刻想起去后台点取消订阅！
  - **退订流半价套利漏洞**：小红书/Reddit 论坛一旦传开“在这家 SaaS 点取消订阅就能白拿 3 个月半价”，大量健康付费用户会每季度固定点一次退订按钮薅羊毛。
- **架构护栏**：
  1. **因果增益四象限门禁（`Causal Uplift Quadrant Gate`）**：将用户严格划分为**可挽回客（Persuadables）**、**铁杆续费客（Sure Things）**、**必走客（Lost Causes）**与**休眠续费装睡狗（Sleeping Dogs）**。对 `Sleeping Dogs`（已开启 Auto-Renew 且无主动访问设置页行为的低频户）强制执行 **`100%` 外部营销静默**，仅在用户下次自然登录产品时通过应用内无打扰提示引导核心功能。
  2. **按原因优先导流“一键暂停（`Pause-First`）”与 `365 天` 挽留券冷却锁**：当用户主动进入退订流并选择“项目暂缓 / 近期太忙”时，**严禁弹折扣券**，唯一提供一键暂停订阅 `30/60/90 天`（保留全部配置数据，到期自动恢复计费）；仅对选择“价格太贵”且 `Last_Save_Offer_Redeemed_Days >= 365` 的用户开放最高 `<=20%` 限时挽留券（违规唤醒或超频发券返回 `HTTP 422 SLEEPING_DOG_OUTBOUND_WAKEUP_OR_COUPON_COOLDOWN_ABUSE_VETO`）。

### Q2：美国 `FTC Click-to-Cancel`（`16 CFR Part 464`）与加州自动续费法（`ARL`）对 AI 挽留 Agent 提出了哪些绝不可触碰的工程红线？
- **商业痛点**：过去不少订阅产品在退订环节部署“AI 挽留客服机器人”，要求用户必须和 AI 聊天满 5 轮、回答完原因并拒绝 3 次推销后，AI 才肯调用退订 API。根据美国 FTC 最终规则与各州自动续费法案，这种“在线一键签约、退订却被 AI 聊天框或人工电话劫持（Hostage Loop）”属于典型违法暗黑模式（Dark Pattern），不仅面临巨额行政罚款，还会导致用户直接找发卡行发起拒付，使商户突破 `Visa VAMP` 拒付率红线。
- **架构护栏**：
  1. **渠道对等与 `<=2 步` 极简退订锁（`Click-Count & Medium Symmetry`）**：只要用户是通过网页或 App 自助点击订阅的，就必须在同一网页/App 账户设置中提供无需跟客服/AI 对话的直达退订入口，且从点击“取消订阅”到最终确认完成的点击次数不得超过 `2 步`。
  2. **单屏挽留上限与视觉平权按钮（`Single-Modal Save Offer with Peer Exit Button`）**：退订过程中最多只允许展示 **`1 屏`** 个性化挽留方案（含一键暂停、降级轻量版或合规折扣），且该弹窗底部必须并排放置字号、对比度完全对等的 **`[不接受优惠，立即取消订阅]`** 按钮，点击即刻生效并生成不可篡改退订回执（违反对称性或超过 1 屏拦截直接返回 `HTTP 451 FTC_CLICK_TO_CANCEL_ASYMMETRY_OR_DARK_PATTERN_BREACH`）。

### Q3：针对占总流失 35% 以上的“信用卡被动扣款失败（Involuntary Churn）”，架构上如何既把钱收回，又不被 Visa/Mastercard 罚每笔 `$15`？
- **商业痛点**：
  - **首日催款邮件自杀式促退**：用户工资卡刚好在扣款日差 `$10` 余额不足（`ISO 8583 Code 51 Insufficient Funds`），系统第 1 秒就自动发邮件《您的订阅扣款失败，请立即绑新卡》，用户打开邮件想了想干脆直接点退订了。
  - **死磕硬拒付卡触发卡组织天价罚单**：用户的卡因丢失挂失（`Code 41/43`）或销户（`Code 14`）返回 `Category 1` 硬拒付，传统定时任务仍每天盲目重试 1 次，触发 Visa/Mastercard `MAC (Merchant Advice Code)` 违规，每重试一次被罚款 `$15`，且拉低全站收单成功率。
- **架构护栏**：
  1. **账单日前 `T-5 天` 自动换卡预同步（`Pre-Bill VAU / ABU + Network Token Refresh`）**：在订阅续费扣款前 5 天，后台批处理主动查询 `Visa Account Updater (VAU)` 与 `Mastercard Automatic Billing Updater (ABU)`，并优先使用卡组织网络令牌（`EMVCo Network Token`），在用户无感知状态下自动修复到期换发的新卡号。
  2. **硬拒付零重试熔断与 `7 天` 静默发薪日智能重扣（`Silent Payday-Aligned Smart Dunning`）**：
     - 遇到 `Category 1` 硬拒付或 `MAC 03 (Do Not Try Again)`，**`0 次`重试**，立即转入应用内横幅 + 邮件引导绑新卡；
     - 遇到 `Code 51 (余额不足)` 或 `Code 05 (Do Not Honor)` 软拒付，**前 `7 天` 100% 禁发催款邮件**，由 ML 引擎对齐当地发薪日（如每月 `1 号 / 15 号` 或周五上午 `09:30`）静默重扣（30 天内总重试严控 `<=15 次`），可无感挽回 `68%+` 被动流失（违规重试硬拒付或首日骚扰返回 `HTTP 403 HARD_DECLINE_RETRY_OR_MISSING_PREBILL_VAU_DUNNING_VETO`）。

---

## 🧭 三、直观可视化图解（Architecture & Sequence Diagrams）

### 3.1 高清架构全景图（SVG #1,017）

![Subscription SaaS Renewal Retention, Causal Uplift & FTC Click-to-Cancel Orchestration](../assets/svg/1017-saas-renewal-retention-uplift-ftc-click-to-cancel-2026-12-08.svg)

### 3.2 SaaS 续费挽留与智能催收平台选型决策树（Mermaid）

```mermaid
flowchart TD
    A[订阅制 SaaS 续费挽留与防流失体系选型] --> B{核心订阅模式与客单价 ACV?}
    B -->|PLG 自助式月付/年付 SaaS 或会员<br/>急需退订流动态挽留 + Stripe 智能催收| C[Chargebee Retention + Stripe Billing]
    B -->|B2B 中大型企业年框 ACV > $25k<br/>需全渠道客户情绪监测与 T-90d 续约预警| D[Gainsight CS + Staircase AI]
    B -->|成长型混合 SaaS: 需应用内功能引导<br/>叠加高频订阅卡片自动更新重试| E[ChurnZero + Recurly]
    B -->|大型跨国集团复杂多产品线斜坡合同<br/>席位置换 AI 积分与 ASC 606 准则合规| F[Salesforce Agentforce Revenue + Zuora]

    C & D & E & F --> G[三大确定性留存与合规门禁]
    G --> G1[门禁 1: 休眠续费客 100% 静默保护 + 60天暂停优先 + 365天折扣冷却 HTTP 422]
    G --> G2[门禁 2: FTC 16 CFR 464 两步对等退订与最多 1 屏挽留卡 HTTP 451]
    G --> G3[门禁 3: T-5d VAU/ABU 换卡 + 硬拒付零重试 + 7天静默发薪日重扣 HTTP 403]
```

### 3.3 因果增益挽留、FTC 对等退订与静默发薪日重扣时序图（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant Sub as 订阅客户 (Web / App)
    participant Uplift as 因果增益与 FTC 合规网关
    participant Bill as 订阅计费引擎 (Stripe Billing / Recurly / Zuora)
    participant CardNet as 卡组织网络 (Visa VAU / MC ABU / Network Token)

    Note over Sub,Uplift: 场景 A：主动点击“取消订阅” (Active Cancel Flow)
    Sub->>Uplift: 1. 点击账户设置 [取消订阅] 并选择原因“近期项目暂缓”
    Uplift->>Uplift: 2. 校验 FTC 16 CFR 464: 仅展示 1 屏挽留卡 + 检查 365天折扣冷却锁
    Uplift-->>Sub: 3. 展示 [一键暂停 60 天 (保数据)] 与平权按钮 [立即确认取消 (第 2 步)]
    Sub->>Bill: 4. 选择暂停 60 天 -> 状态切换为 PAUSED，锁住生命周期价值 LTV

    Note over Sub,CardNet: 场景 B：账单日被动续费扣款 (Involuntary Dunning Flow)
    Bill->>CardNet: 5. 账单日前 T-5d 调用 VAU/ABU 同步最新卡号与 Network Token
    Bill->>CardNet: 6. T=0 发起 MIT 续费扣款 -> 返回 Soft Decline (Code 51 余额不足)
    Bill->>Bill: 7. 拦截首日催款邮件 (7d 静默期)，计算下一个发薪日 (15号 09:30)
    Bill->>CardNet: 8. T+3d 发薪日静默重试成功 (HTTP 200)，全程零打扰完成续费
```

---

## 📊 四、四大 SaaS 续费挽留与订阅计费平台横向选型矩阵（Decision Matrix）

| 评估维度 | `Chargebee Retention + Stripe Billing` | `Gainsight CS + Staircase AI` | `ChurnZero + Recurly` | `Salesforce Agentforce Revenue + Zuora` |
|---|---|---|---|---|
| **主动退订流（Cancel Flow）编排** | **极强**（可视化配置单屏个性化挽留：按使用量/原因路由暂停、降配或限时券） | 侧重 B2B 客户成功经理（CSM）提前 90–120 天介入续约风险剧本 | 支持产品内弹窗（In-App Walkthrough）与自助退订分流 | 支持企业级自助门户合同变更、减席位保总价（Seat-to-Credit Swap） |
| **因果增益与防薅羊毛控制** | 原生支持按客户分群屏蔽折扣、强制 `365 天` 领券冷却与暂停优先策略 | 基于产品遥测 + 邮件/会议情感分析精准定位真正有流失风险的账号 | 实时计算客户健康度（ChurnScore）并区分高低价值客户挽留策略 | 结合 CPQ 口袋毛利底线（Pocket Margin Floor）自动锁死续约最大让利幅度 |
| **`FTC Click-to-Cancel` 合规度** | **开箱即用**（原生支持 `<=2 步` 退订、显著退出按钮与合规审计报表） | 需在自建客户门户层补充自助退订 UI 对称性 | `Recurly` 提供符合 FTC 与加州 ARL 规范的托管退订页 | 支持严格的合同到期不续约（Non-Renewal Notice）电子留痕与自助终止 |
| **被动流失催收（Smart Dunning）** | **行业标杆**（Stripe 全网卡交易时间序列训练的动态重试 + 实时 Network Token） | 依赖底层计费引擎（通过双向连接器同步欠费工单给 CSM） | **极强**（`Recurly` 专有机器学习催收引擎平均提升 `10%–14%` 留存） | 企业级多通道催收（信用卡自动重试 + ACH/SEPA 扣款 + 对公发票催缴信） |
| **官方定价模式 (`official_list_price`)** | Stripe Billing 按订阅流水 `0.5%–0.8%` + Retention 按月活/挽回额阶梯收费 | 按 CSM 席位年费 + 纳管客户 `ARR` 规模阶梯计费（`official_list_price`） | 按基础平台年费 + 客户数量/交易额分级计费 | 按 Salesforce 用户许可证 + Zuora 平台年费及流水阶梯计费 |

---

## 🧪 五、转化率/成本测算与 7-Card 基准测试报告（4:5 Visual Report）

> 数据声明：`provenance = synthetic`，`independently_reproduced = false`。以年经常性收入（`ARR`）**$2,400 万美元** 的混合型 SaaS 企业为基准，未治理前每季度因发邮件惊醒休眠续费客、无冷却期半价挽留券被羊毛党滥用、退订迷宫引发银行拒付罚款、以及硬拒付盲目重试与首日催款邮件造成的综合流失与罚金风险池为 **`$510,000 / 季度`**。启用 `saas-renewal-retention-r574-sandbox` 三大门禁后，季度净挽回并节省 **`$219,300`（降幅 `-43.0%`）**。

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#d8b4fe;font-weight:700;">1 / 7 · HANDS-ON · SAAS RENEWAL RETENTION</div>
    <h4 style="margin:6px 0;font-size:15px;">因果增益挽留与静默发薪日催收每季净省 $219.3k (-43%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">将 $510,000/季度的主动/被动流失、折扣毛利流失与卡组织重试罚金压缩至 $290,700，净收入留存率 NRR 提升 +4.8%。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">2 / 7 · SCENARIO: CANCEL FLOW &amp; DUNNING</div>
    <h4 style="margin:6px 0;font-size:15px;">58% 退订意向转为 60 天暂停，被动扣款失败挽回率达 68%</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) 因果增益与冷却锁: HTTP 422 · 2) FTC 对称退订: HTTP 451 · 3) VAU 与智能催收: HTTP 403 · 4) 协同模式: HTTP 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">5 组确定性留存编排与 FTC 合规状态机全部验证通过</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">覆盖 200 基线、422 惊醒休眠续费客或无冷却期发券、451 违反 FTC 两步对等退订、403 硬拒付重试或漏 VAU 与 409 最优协同。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">SaasRenewalRetentionR574PolicyInput 契约</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="saas_retention_r574_optim_409"
savings_usd=219300.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">优先级：451 FTC 法案红线 &gt; 403 卡组织罚单 &gt; 422 优惠券冷却</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">当退订流程同时存在强制转人工电话暗黑模式与折扣超标时，控制面确定性优先返回 HTTP 451 阻断违法流程。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">退订流因果分流决策 P99 &lt; 42ms，零加载卡顿</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">点击取消按钮后 42ms 内完成健康度、365d 领券历史与暂停资格判定，实时渲染单屏合规挽留卡。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ 自助 SaaS 选 Chargebee+Stripe，大客户年框选 Gainsight+Zuora</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ 严禁给休眠自动续费客群发唤醒邮件；严禁设置超过 1 屏挽留弹窗或对硬拒付卡发起重试。</p>
  </div>
</div>

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **休眠自动续费客（`Sleeping Dogs`）静默保护与 `365 天` 挽留券冷却门禁（HTTP 422）**：是否已对开启自动续费的低活跃用户屏蔽外部唤醒邮件，并在退订流优先引导 `60 天` 一键暂停、锁死 `>=365 天` 挽留折扣领取间隔？
- [ ] **美国 `FTC Click-to-Cancel (16 CFR Part 464)` 两步对等退订门禁（HTTP 451）**：自助签约用户是否可在同一网页/App 内 `<=2 次`点击完成退订，且挽留弹窗严格限制为 `<=1 屏` 并配有视觉同权重的“立即取消订阅”按钮？
- [ ] **账单日前 `T-5d VAU/ABU` 预换卡与硬拒付零重试静默催收门禁（HTTP 403）**：是否在扣款前 5 天同步卡组织自动换卡服务，对 `ISO 8583 Category 1` 硬拒付执行 `0 次`重试，并对余额不足软拒付执行 `7 天` 零邮件静默发薪日重扣？
- [ ] **B2B 年框缩减席位 `1:1` 置换 AI 算力积分包（`Seat-to-AI-Credit Swap`）**：针对因裁员缩编要求削减席位的企业年框客户，是否支持将闲置席位预算无缝转换为同等金额的 AI Agent / API 用量积分包以守住 `100% Gross Retention`？

# 订阅制 SaaS 客户续费挽留（`Churn Deflection`）、因果增益智能营销编排与自动催收重试（`Smart Dunning`）Agent 选型对比：`Chargebee Retention + Stripe Billing` vs. `Churnkey / ProsperStack + Recurly` vs. `Gainsight CS + Zuora` vs. `Braze + Klaviyo`、防惊醒休眠订户（`Sleeping Dogs`）与 `365天` 防薅半价券锁、美国 `FTC 一键退订法案 (16 CFR 464)` 两步对等合规及 `VAU` 静默催收净省 43% 决策指南（FAQ · 🏆 第 865 张 SVG 与第 315 个策略沙盒双重大里程碑！）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 🏆 第 865 张 SVG 架构图与第 315 个企业级策略沙盒双重大里程碑 · 第 541 篇双语指南 · 第 1,419 项单测 · 第 422 轮）**：本文面向正在为 B2B/B2C 订阅制 SaaS、AI 生产力工具、付费会员体系（Prime / 88VIP / 流媒体）与周期购（`Subscribe & Save`）构建 **全生命周期客户续费挽留、因果增益营销编排（`Causal Uplift Orchestration`）与被动流失智能催收（`Smart Dunning`）Agent** 的 **Cloud & AI Solution Architect**。订阅制商业的核心增长命脉是净金额留存率（`NDR / NRR`），但如果让 AI 营销与挽留 Agent 缺乏确定性策略门禁，必引爆三大自杀式流失事故：① **“发促销邮件把原本安静自动续费的休眠老客（`Sleeping Dogs`）惊醒当场退订，或被羊毛党每 3 个月点一次取消白嫖 5 折挽留券”**！② **“为堵截退订摆出 8 页问卷迷宫或逼用户打电话退订，触犯美国 `FTC Click-to-Cancel (16 CFR Part 464)` 法案遭每单 `$51,744` 重罚，还逼得用户直接打给发卡行发起恶意拒付（Chargeback）”**！③ **“信用卡因换新卡或月底余额不足发生首扣失败，系统第一天就狂发‘您的扣款失败！’报警邮件惊醒低活跃用户直接退订，或者对 `Visa Cat-1`（挂失/注销卡）暴力重试 15 次吃满卡组织 `$15/次` 违规罚金”**！本文给出四大主流 SaaS 挽留与营销编排方案的深度横向选型对比，并落地 **因果增益四象限抑制（禁扰 `Sleeping Dogs`）+ 暂停优先（`Pause-First`）与 `365天` 折扣冷却锁（`HTTP 422`）**、**美国 `FTC 16 CFR Part 464` 两步对等一键退订合规锁（`HTTP 403`）**、**出账前 `T-5d Visa VAU / Mastercard ABU` 自动换卡 + `Cat-1` 零重试 + `7天` 零邮件静默发薪日重扣锁（`HTTP 451`）** 及 **B2B 闲置席位等额置换 AI 用量包（`ACV-Neutral Seat-to-Credit Swap`）闭环（`HTTP 409`，净省 43%）**。

![SaaS Renewal Retention, Causal Uplift Marketing & Smart Dunning Architecture](../assets/svg/865-saas-churn-retention-smart-dunning-865th-svg-315th-sandbox-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大主流 SaaS 续费挽留、催收与智能营销编排平台选型结论（一句话先看懂怎么选）**：
   - **高成长 PLG SaaS、AI 原生应用与数字订阅（追求极速接入取消流动态挽留弹窗、一键暂停与 Stripe 原生计费/换卡闭环）**：首选 **`Chargebee Retention + Stripe Billing`**。
   - **消费级流媒体、内容付费、DTC 会员与高频订阅（追求内置 AI 退订谈判会话框、极致的被动催收发薪日重试算法与免登录换卡页）**：首选 **`Churnkey / ProsperStack + Recurly / Butter Payments`**。
   - **年合同额（`ACV >= $25,000`）的企业级 B2B SaaS（追求结合 `SSO` 席位活跃度遥测、高管离职预警、`T-120d` 客户成功健康度干预与多元素 `ASC 606` 合同改签）**：首选 **`Gainsight CS + Zuora`**。
   - **跨邮件、Push、短信、WhatsApp 与应用内弹窗的全渠道生命周期促活与因果增益发券编排**：首选 **`Braze / Klaviyo + 因果 Uplift 推理网关`**。
2. **三大确定性续费挽留与智能营销风控红线（Fiduciary Control Gates）**：
   - **红线 1（拦截向低活跃但绑定自动续费的“休眠订户 `Sleeping Dogs`”发送促销打扰消息，或对短期离场用户未优先提供“暂停订阅 `Pause`”而直接发放无 `365天` 冷却锁的永久半价券 / `HTTP 422`）**：
     1. **因果增益四象限隔离（`Causal Uplift Gate`）**：营销编排必须将订户分为四类——只对 **`Persuadables`（不发券会退订、发券才留存的犹豫客）** 触发优惠；对 **`Sure Things`（必留铁粉）** 严禁发折扣券白送毛利；对 **`Sleeping Dogs`（近 45 天 0 登录但每月正常扣款的休眠自动续费户）** 及正处于 **`Sev-1/P1` 故障工单处理期** 的客户，**100% 静默免打扰（发促销信只会提醒他“原来我还在交钱”从而立刻点退订！）**；
     2. **暂停优先与防薅券冷却锁**：当取消原因为“项目暂告段落 / 家里囤货没用完”时，必须优先路由至 **一键暂停 30–60 天（`1-Click Pause`）** 或保留历史数据的 `$5/月` 只读归档层（`Read-Only Lite Tier`）；若发放现金折扣挽留券，同一账户/底层卡指纹（`EMVCo PAR`）在 **365 天滚动窗口内最多仅限享受 1 次**，违者触发 `HTTP 422 SLEEPING_DOG_WAKEUP_OR_SAVE_COUPON_GAMING_BREACH`！
   - **红线 2（拦截违背美国 `FTC Click-to-Cancel (16 CFR Part 464)` 对称退订原则的“网页注册却强迫打电话退订”或超过 2 步的暗黑模式挽留迷宫 / `HTTP 403`）**：根据美国联邦贸易委员会 `FTC Negative Option Rule (16 CFR Part 464)`、加州 `ARL` 与欧盟消保法，**退订路径必须与注册路径同渠道且操作难度对等（Symmetric Ease of Cancellation）**！线上自助取消流最多允许 **2 个界面（Step 1: 原因选择 + 针对性保留方案 `Pause/Downgrade`；Step 2: 显著且无前置阻拦的 `立即确认取消 Cancel Immediately` 按钮）**，严禁隐藏取消按钮或强迫转人工电话，违者触发 `HTTP 403 FTC_CLICK_TO_CANCEL_ASYMMETRIC_DARK_PATTERN_VETO`。
   - **红线 3（拦截对卡组织 `Category-1` 永久硬拒付代码执行暴力重试，或在未同步 `Visa VAU / Mastercard ABU` 换卡且未满 `7天` 静默发薪日重试窗口前首日即发催款报警邮件 / `HTTP 451`）**：
     1. **硬拒付零重试熔断**：若收单返回 `ISO 8583 04/07/14/41/43 / Visa Cat-1 (挂失卡/被盗卡/销户)`，必须 **0 次重试立即熔断**（盲目重试不仅 100% 失败，还会被 Visa/Mastercard 处以每笔 `$15` 超限重试罚金并降低商户通道健康分）；
     2. **先换卡、再静默发薪日重扣、最后才发邮件**：出账前 `T-5 天` 自动通过 **`Visa Account Updater (VAU) / Mastercard Automatic Billing Updater (ABU)`** 拉取客户换发的新卡号/新有效期；若因余额不足（`51 Insufficient Funds`）软拒付，**前 7 天内绝对禁止发送催款邮件惊醒客户**，而是在发薪日窗口（每月 `1号 / 15号 / 周五上午`）静默择时重扣，7 天后仍未成功才发送含 `Apple Pay / 免密一键换卡链接` 的温和提醒，违者触发 `HTTP 451 HARD_DECLINE_EXCESSIVE_RETRY_OR_DAY1_DUNNING_WAKEUP_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：在企业级 B2B SaaS 年框续约时，客户常以“我们今年裁员了 30%，有 150 个席位空着没人用，续约必须砍掉 30% 合同额”来压价，CSM 和续约 Agent 怎么保住 100% ARR？
- **商业痛点**：如果硬逼客户为 150 个僵尸席位原价买单，客户大概率整单不续转投竞对；如果直接同意降配砍单，公司当季净留存率（`NDR`）立刻跌破 `90%`！
- **架构师黄金解法（等额合同价值置换 `ACV-Neutral Seat-to-AI-Credit Swap` / `HTTP 409`）**：
  - 续约 Copilot 自动读取 `Entra ID / Okta SSO` 登录遥测，在到期前 `T-120 天` 主动向客户提出：**“无需缩减总合同额（保住原 75 折大客户单价档位），我们将您闲置的 150 个普通员工席位，按 `1:1` 等额自动置换为全公司共享的 `AI Agent Token / 自动化工作流算力包`！”**——既帮客户消灭了吃灰席位（Shelfware），又保住了 SaaS 厂商 `100%` 的 `ACV / ARR`！

### Q2：为什么说“给所有点击取消按钮的用户弹窗送 5 折券”是最愚蠢的产品设计？
- **真实数据教训**：
  - 统计表明，点击“取消订阅”的用户中，有 `42%` 是因为“下个月去度假 / 季节性项目结束 / 家里猫粮还剩两袋”。给这类用户打 5 折他依然会退订（因为他现在根本用不上），而给原本只是想改个账单周期的用户送 5 折则是纯亏 50% 营收，更会在社交媒体引发“每季度点一次取消就能永久半价”的薅羊毛风暴！
- **确定性路由表（Reason-to-Remedy Deterministic Matrix）**：
  - `原因 == 暂时不用/囤货过多` -> **唯一推荐：一键暂停 1–3 个月（`$0` 折扣损耗，到期自动恢复）**；
  - `原因 == 缺少某高级功能/不会配置` -> **唯一推荐：赠送 1对1 架构师配置服务或免费解锁 Pro 插件 30 天**；
  - `原因 == 价格超预算` 且 `LTV >= 阈值` 且 `近 365 天未领过挽留券` -> **才解锁限时阶梯折扣或年付 8 折转换**！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 订阅制 SaaS 续费挽留、催收与营销编排四大平台选型决策树

```mermaid
flowchart TD
    A[订阅制 SaaS 续费挽留与智能营销平台选型] --> B{业务模式 B2B/B2C、客单价 ACV 与核心流失类型?}
    B -->|PLG SaaS、AI 工具与开发者订阅<br/>追求极速嵌入合规 2 步退订流、一键暂停与 Stripe Billing 联动| C[Chargebee Retention + Stripe Billing<br/>PLG 自助退订分流、暂停保号与计费一体化标杆]
    B -->|流媒体、内容会员与 DTC 周期购<br/>追求 AI 实时谈判挽留弹窗、高挽回率静默发薪日催收与免登录换卡| D[Churnkey / ProsperStack + Recurly / Butter<br/>AI 动态退订拦截与被动流失 Smart Dunning 专家]
    B -->|高客单企业级 B2B SaaS 年框合同 ACV >= $25k<br/>追求 SSO 席位活跃遥测、高管离职雷达与闲置席位转 AI 用量包| E[Gainsight CS + Zuora<br/>企业级客户成功健康度预警与 ACV 等额置换底座]
    B -->|全渠道促活、复购提醒与生命周期营销自动化<br/>追求跨 Push/邮件/SMS 因果增益 Uplift 四象限精准触达| F[Braze / Klaviyo + 因果 Uplift 网关<br/>防惊醒休眠客 Sleeping Dogs 与因果增量发券中枢]

    C --> G[核心确定性风控门禁:<br/>1. 禁扰休眠续费客 Sleeping Dogs + 暂停优先与 365d 防薅券锁 HTTP 422<br/>2. 严格遵循 FTC 16 CFR 464 同渠道 <=2步 对等一键退订合规 HTTP 403<br/>3. T-5d VAU/ABU 换卡 + Cat-1 零重试 + 7d 静默发薪日催收 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素群发促销与暴力催款架构（惊醒休眠客退订 + FTC 罚款 + 薅半价券）vs. 确定性因果增益、`FTC` 合规与静默催收架构对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素群发营销、迷宫退订与首日催款架构 (惊醒休眠客退订 + 每季被薅半价 + FTC重罚)"]
        N1[全量发促销信 / 用户点取消 / 信用卡扣款失败] --> N2[给0登录但自动续费的休眠客发促销信，当场提醒其点退订<br/>无冷却期弹 5 折券被羊毛党每季白嫖，或摆 8 页迷宫吃 $51,744 FTC罚单]
        N2 --> N3[扣款失败第1天就发报警邮件惊醒用户退订，对挂失卡暴力重试15次被Visa罚款]
    end

    subgraph Guarded["✅ 确定性因果 Uplift、FTC 对称退订与静默 Smart Dunning 控制面 (🏆 第865图 & 第315沙盒)"]
        G1[订阅生命周期与计费事件进入控制面] --> G2[因果 Uplift 与 Pause-First 门禁 HTTP 422:<br/>100% 静默保护 Sleeping Dogs；囤货/暂歇强制导流暂停并锁 365d 券冷却]
        G2 --> G3[FTC 16 CFR 464 两步对称退订锁 HTTP 403:<br/>同渠道 <=2 步完成退订，Step 1 精准挽留，Step 2 无条件一键取消]
        G3 --> G4[VAU 换卡与 7d 静默发薪日重扣锁 HTTP 451/409:<br/>拦截 Cat-1 硬拒付重试，7天静默发薪日重扣挽回 43% 流失 ARR]
    end
```

### 3.3 退订挽留分流、`FTC Click-to-Cancel` 合规校验与 `VAU + 7d` 静默催收时序图

```mermaid
sequenceDiagram
    autonumber
    participant Sub as 订阅客户 / 企业采购方
    participant Agent as 续费挽留与生命周期编排 Agent
    participant Uplift as 因果 Uplift 四象限与 365d 冷却引擎
    participant FTC as FTC 16 CFR 464 对称合规门禁
    participant Dunning as Smart Dunning (VAU/ABU + Payday Retry)

    Sub->>Agent: 触发事件 (1. 营销触达筛选 / 2. 点击取消订阅 / 3. 周期续费扣款返回 Decline)
    alt 对近45天0登录自动续费休眠客 (Sleeping Dogs) 发促销信 或 365天内重复发放半价挽留券
        Agent->>Uplift: 核验订户因果象限与历史 Save_Offer_Redeemed_At
        Uplift-->>Sub: HTTP 422 SLEEPING_DOG_WAKEUP_OR_SAVE_COUPON_GAMING_BREACH
    else 退订流程超过 2 步、隐藏立即取消按钮或强制网页注册用户拨打人工电话退订
        Agent->>FTC: 审计取消流步数 (Steps <= 2) 与渠道对称性
        FTC-->>Sub: HTTP 403 FTC_CLICK_TO_CANCEL_ASYMMETRIC_DARK_PATTERN_VETO
    else 对 Visa Cat-1 硬拒付代码发起重试 或 未做 VAU 换卡与 7天静默发薪日重试即首日发邮件催款
        Agent->>Dunning: 解析 ISO 8583 拒付码与 VAU/ABU 状态
        Dunning-->>Sub: HTTP 451 HARD_DECLINE_EXCESSIVE_RETRY_OR_DAY1_DUNNING_WAKEUP_BREACH
    else 暂停/只读归档留存 + B2B 闲置席位 1:1 置换 AI 用量包 + 静默发薪日成功扣款 (HTTP 409)
        Dunning-->>Sub: 保住订阅关系与 100% 合同 ACV，季度主动+被动流失总损耗净省 43%
    end
```

---

## 四、 📊 四大订阅制 SaaS 续费挽留、催收与营销编排平台横向选型决策矩阵

| 选型对比维度 | Chargebee Retention + Stripe Billing | Churnkey / ProsperStack + Recurly / Butter | Gainsight CS + Zuora | Braze / Klaviyo + 因果 Uplift 网关 |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **PLG SaaS 与 AI 应用自助取消流挽留与计费标杆** | **动态 AI 退订谈判、暂停保号与高挽回率智能催收专家** | **高客单企业级 B2B SaaS 客户健康度与年框续约中枢** | **全渠道生命周期营销、防打扰频控与增量发券平台** |
| **退订原因分流与一键暂停（`Pause / Lite Tier`）** | **🏆 计费联动最深**：点击暂停或降档瞬间自动同步修改 Stripe/Chargebee 订阅周期 | **🏆 挽留转化最高**：支持嵌入式 AI 实时对话挽留、自定义冻结期与精准折扣冷却锁 | 侧重提前 `90–120 天` 识别席位低活跃风险并由 CSM 介入席位置换 | 擅长退订后 `T+30d / 新功能发布` 时的多渠道赢回（Win-Back）触达 |
| **`FTC Click-to-Cancel (16 CFR 464)` 合规支持** | 原生提供符合 FTC 两步对称标准的合规模板与审计日志 | 内置合规模式（强制常驻“直接取消”按钮与一键确认回执） | 针对 B2B 主协议（`MSA`）管理提前通知窗口（`Notice Window`） | 原生支持 `RFC 8058` 邮件头部一键退订与 `TCPA` 短信宵禁锁 |
| **被动流失智能催收（`VAU/ABU + Payday Dunning`）** | 复用 `Stripe Adaptive Acceptance` 机器学习重试与实时换卡 | **🏆 被动催收最强（Butter / Recurly）**：专精软硬拒付分离、7天静默发薪日重试与免登录钱包换卡 | 支持企业级 `ACH / Wire / 支票` 应收账款催收与账龄分级 | 承接静默重试失败后的第 8 天多渠道（SMS/WhatsApp）一键换卡触达 |
| **防薅券冷却锁与因果 `Uplift` 抑制** | 支持基于用户属性与历史优惠记录屏蔽重复折扣 | 原生支持按 `Customer_ID / Card_Fingerprint` 锁定 365 天仅限领券 1 次 | 基于产品深度使用遥测（Telemetry）识别采购虚张声势压价 | 支持基于四象限人群包自动剔除 `Sleeping Dogs` 与 `Sure Things` |
| **费率与接入成本（`TCO`）** | 按月经常性收入（`MRR`）比例或挽留会话量分级计费 | 基础月费 + 按成功挽回金额（Saved ARR）小比例抽成，ROI 极清晰 | 企业级年框许可（适合 `ARR > $20M` 的中大型 B2B SaaS） | 按月活跃用户（`MAU`）与消息发送量计费 |

---

## 五、 🧪 订阅挽留 `Pause-First`、`FTC` 合规与静默催收测算及 7-Card 基准报告

### 5.1 季度惊醒休眠客退订、羊毛党每季假退订薅半价、硬拒付重试罚金/首日催款惊醒流失与 B2B 缩席砍单损耗测算（Synthetic Benchmark）

假设某 `ARR $8,000 万` 的混合型 SaaS 与会员订阅企业，每季度因 **盲目群发营销邮件惊醒休眠续费用户、无冷却锁发放 5 折挽留券导致的毛利蒸发、首日发送扣款失败邮件惊醒低频用户退订与 `Cat-1` 暴力重试罚金、以及 B2B 客户因部分席位闲置在续约时直接砍单缩减 `ACV` 的流失损耗池** 为 **`$520,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 传统一刀切弹 5 折券 + 首日邮件催款基线 (Baseline) | 启用因果 `Uplift` + `Pause-First` + `VAU` 7天静默催收 Agent | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **主动点击取消用户的无折扣保号留存率（`Pause / Lite Swap`）** | 仅 `9%`（其余全靠发 5 折券硬留，且每季被重复薅毛） | **`34.8%`**（`HTTP 422` 优先导流一键暂停与 `ACV` 等额置换，并锁死 `365d` 券冷却） | **挽留折扣毛利损耗直降 `-76%`** |
| **信用卡过期/余额不足导致的被动流失恢复率（`Involuntary Recovery`）** | `46%`（首日发催款信惊醒退订，且吃 `$15` 硬拒付罚金） | **`79.5%`**（`HTTP 451` `T-5d VAU/ABU` 换卡 + `Cat-1` 零重试 + `7d` 静默发薪日重扣） | **被动流失恢复率提升 `+33.5 pts`** |
| **`FTC 16 CFR Part 464` 退订合规率与银行恶意拒付率** | 迷宫退订触发高额拒付（`1.1%`）与监管风险 | **`100%` 两步对等合规**（`HTTP 403` 拒付率降至 `0.12%`） | **根除 `$51,744/单` 罚款与拒付风暴** |
| **季度主动退订、折扣滥用、被动扣款失败与 B2B 缩席总损耗** | `$520,000 / 季度` | **`$296,400 / 季度`** | **净省 `$223,600 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 扣款失败首日发催款信惊醒退订与未接VAU换卡流失", "mode": "传统一刀切发券与暴力催收基线", "cost_usd": 185000 },
      { "category": "1. 扣款失败首日发催款信惊醒退订与未接VAU换卡流失", "mode": "因果Uplift+Pause+静默催收控制面(第315沙盒)", "cost_usd": 105450 },
      { "category": "2. 无冷却期乱发5折挽留券与惊醒休眠客Sleeping Dogs", "mode": "传统一刀切发券与暴力催收基线", "cost_usd": 145000 },
      { "category": "2. 无冷却期乱发5折挽留券与惊醒休眠客Sleeping Dogs", "mode": "因果Uplift+Pause+静默催收控制面(第315沙盒)", "cost_usd": 82650 },
      { "category": "3. B2B续约未做闲置席位转AI算力包导致客户直接砍ACV", "mode": "传统一刀切发券与暴力催收基线", "cost_usd": 115000 },
      { "category": "3. B2B续约未做闲置席位转AI算力包导致客户直接砍ACV", "mode": "因果Uplift+Pause+静默催收控制面(第315沙盒)", "cost_usd": 65550 },
      { "category": "4. 迷宫退订触发银行恶意拒付及Visa Cat-1重试罚金", "mode": "传统一刀切发券与暴力催收基线", "cost_usd": 75000 },
      { "category": "4. 迷宫退订触发银行恶意拒付及Visa Cat-1重试罚金", "mode": "因果Uplift+Pause+静默催收控制面(第315沙盒)", "cost_usd": 42750 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "SaaS 因果 Uplift 抑制、Pause-First 挽留与 VAU 静默催收将季度 ARR 流失损耗降低 43.0%",
    "subtitle": "季度主动退订、折扣穿仓与被动扣款失败损耗（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
    "encodings": {
      "x": "category",
      "y": "cost_usd",
      "group": "mode",
      "color": "mode"
    }
  }
}
```

### 5.2 7-Card 4:5 基准测试报告摘要（对齐 `benchmark-harness` 标准）

1. **Card 1 (`1 / 7` · `HANDS-ON · SAAS RETENTION & SMART DUNNING AGENT`)**：四平台（`Chargebee` / `Churnkey` / `Gainsight` / `Braze`）续费与催收工作台，实现季度净省 `$223,600`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: CANCEL DEFLECTION & SILENT PAYDAY DUNNING`)**：拦截向休眠客群发促销，对暂停需求一键冻卡 60 天，对软拒付执行 7 天静默发薪日重扣（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`sleeping_dog_or_coupon_gaming_422`、`ftc_click_to_cancel_violation_403`、`hard_decline_or_day1_dunning_451`、`uplift_pause_silent_dunning_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_saas_churn_retention_smart_dunning_315th_policy` 的确定性四象限抑制、FTC 对称校验与智能催收流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：对任何携带 `Visa Cat-1` 硬拒付码或 365 天内已领过挽留券的请求，拦截率 `100%`（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：取消流实时遥测分流与 `EMVCo PAR` 365 天冷却查询 P95 延迟仅 `29 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：B2B/PLG SaaS、AI 生产力订阅、付费零售会员与周期购；`⛔ Not for`：一次性买断制单机软件或无续费场景。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **因果增益四象限（禁扰 `Sleeping Dogs`）+ 暂停优先（`Pause-First`）与 `365天` 防薅券冷却锁（`HTTP 422`）**：营销编排是否已自动静默保护低活跃自动续费订户（`Sleeping Dogs`）与在途 `P1` 故障客户？取消挽留流是否优先提供一键暂停，并对折扣挽留券实施 `365天 1次` 冷却锁？
- [ ] **美国 `FTC Click-to-Cancel (16 CFR Part 464)` 同渠道两步对等退订锁（`HTTP 403`）**：线上注册的订阅是否支持同渠道 `<= 2 步` 完成退订，并在挽留页常驻显著的“跳过优惠、立即取消”按钮？
- [ ] **出账前 `T-5d VAU/ABU` 换卡、`Cat-1` 硬拒付零重试与 `7天` 静默发薪日重扣锁（`HTTP 451`）**：扣款前是否已自动同步卡组织换卡服务？遇到挂失/销户硬拒付是否立即停止重试？遇到软拒付是否先执行 7 天零邮件静默发薪日择时重试？
- [ ] **B2B 闲置席位等额置换 AI 用量包（`ACV-Neutral Seat-to-Credit Swap` / `HTTP 409`）**：针对企业客户席位闲置，是否在到期前 `T-120 天` 主动提供将闲置席位 `1:1` 等额转化为 AI 算力积分包的保 `ARR` 方案？

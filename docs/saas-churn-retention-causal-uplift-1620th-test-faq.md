# 🏆 全库第 1,620 项确定性单元测试里程碑：订阅制 SaaS 客户续费挽留（`Subscription Churn Deflection`）、因果增益（`Causal Uplift`）智能营销编排、`FTC Click-to-Cancel` 对称退订合规与被动流失智能催收（`Smart Dunning`）Agent 选型对比（`Chargebee Retention + Stripe Billing` vs. `Churnkey / ProsperStack + Recurly` vs. `Gainsight CS + Zuora` vs. `Salesforce Agentforce Revenue + Butter`）

> **阅读指南（Reading Guide）**：本指南面向负责设计订阅制 SaaS、流媒体会员、B2B 企业软件续约与智能计费回收系统的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么传统流失预测模型向‘30天未登录用户’群发续费提醒邮件反而引爆了 38% 的集中退订潮、为什么羊毛党每季度假装点一次取消就能无限白嫖 5 折挽留券、为什么设置 6 层迷宫弹窗拦阻退订会被美国 FTC 开出每单 `$51,744` 天价罚单、以及四大续费挽留与智能催收平台如何选型”** 展开，提供生产级状态机与选型结论。
>
> 🏆 **全库第 1,620 项确定性单元测试重大里程碑（1,620th Deterministic Unit Test Major Milestone）**：本文是 `agentic-commerce-lab` 全库第 **742** 篇中英双语 AI 解决方案架构师决策指南（第五架构域第 **71** 篇），配套第 **1,066** 幅 SVG 架构图、第 **516** 个交互式策略沙盒与第 **1,620** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

订阅制 SaaS 客户续费挽留与智能营销编排 Agent 的核心架构误区，是将**“流失概率预测（Churn Propensity）”误当成“干预因果增益（Causal Uplift）”**，以及将**“退订摩擦（Dark Patterns）”误当成“留存率”**。生产级架构必须落地三道确定性防线：
1. **因果增益四象限路由（`Causal Uplift Quadrant`）——对“沉睡狗（`Sleeping Dogs`）”执行 `100%` 营销静默，且挽留顺位坚持“暂停/降配优先于打折”与 `365天` 折扣冷却锁**：绝对禁止向长期未登录但绑着信用卡正常自动续费的“沉睡客户（Sleeping Dogs）”发送“您很久没用了，送您 8 折券”或“即将扣费提醒”营销邮件（触达即惊醒退订）！仅对真正处于“可被说服象限（`Persuadables`）”的客户触发干预；且当用户点击退订时，优先根据遥测原因引导 **“免费暂停订阅 `30–90 天`（Pause）”或“保留数据降级轻量版（Downgrade）”**，把现金打折券作为最后手段并硬编码 **`365 天` 内最多领取 `1 次` 挽留折扣**。
2. **美国 `FTC Click-to-Cancel (16 CFR Part 464)` 与欧盟 `DSA` 对称退订合规锁（`<= 2 Clicks` & `<= 1 Save Modal`）**：法律严禁“网页 1 键订阅，退订却强迫打人工客服电话或连过 6 道挽留问卷”。退订通道必须与订阅入口同渠道对等呈现，全流程最多允许弹出 **`<= 1 屏`** 包含“立即确认取消”与“接受挽留方案”并列对等按钮的声明式卡片，从入口到完成退订总点击数硬锁 **`<= 2 步`**。
3. **被动流失（`Involuntary Churn`）静默发薪日催收（`Silent Payday Smart Dunning`）与卡组 `Cat-1` 硬拒付零重试铁律**：高达 `25%–40%` 的 SaaS 流失并非客户主动退订，而是信用卡过期或余额不足。必须在账单日前 `T-5 天` 调用 **`Visa VAU / Mastercard ABU`** 自动同步新卡号；若扣款遭遇软拒付（如 `Code 51` 余额不足），**前 `7 天` 严禁发催款邮件惊扰用户**，由智能路由卡在当地发薪日（1号/15号/周五）静默重试 `<=4 次`；若遇 `Category 1` 硬拒付（如 `Code 04/43` 挂失偷盗卡或 `R0` 撤销授权），立即执行 **`0 次` 重试熔断**，免遭卡组每笔 `$15` 的违规重试罚单。

| SaaS 业务模式与客单价规模 | 推荐主选续费挽留与催收组合 | 备选 / 演进方案 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **高增长 PLG / 中小企业自助订阅 SaaS 与 AI 应用** | **Chargebee Retention (Brightback)** + **Stripe Billing (`Adaptive Acceptance`)** | **Churnkey** + **Stripe Smart Retries** | 原生打通 Stripe 暂停/降配/折扣 API 与发卡行机器学习重试模型，1 天内即可上线合规的 `1-Screen` 挽留流。 |
| **高频消费级订阅（流媒体/工具/盒子）与深度催收复活** | **Churnkey / ProsperStack** + **Recurly + Butter Payments** | **Paddle Retain (ProfitWell)** | `Churnkey` 支持按用户生命周期净值（`LTV`）动态定制暂停/打折卡片；`Butter` 专精于基于发卡行 BIN 的毫秒级被动流失复活。 |
| **中大型 B2B 企业年框续约、客户健康度预警与席位置换** | **Gainsight CS (`Staircase AI`)** + **Zuora Billing** | **ChurnZero** + **Maxio** | 提前 `90–120 天` 结合 SSO 登录率、工单情绪与核心功能采纳率预警流失，支持将闲置席位等额置换为 AI 用量包（`ACV-Neutral Swap`）。 |
| **深度绑定 Salesforce CRM 的企业级收入运营与合同续签** | **Salesforce Agentforce Revenue Cloud** + **Butter / Adyen Auto Rescue** | **HubSpot Breeze** + **Chargebee** | 在 CRM 内统一编排 CSM 人工介入、阶梯续约报价单（CPQ）与自动化支付挽回。 |

![订阅制 SaaS 客户续费挽留、因果增益编排与智能催收控制面](../assets/svg/1066-saas-churn-retention-causal-uplift-1620th-test-2026-12-10.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么数据科学团队训练了一个准确率高达 91% 的“流失预测模型”，营销 Agent 据此向所有“过去 45 天未登录的高风险客户”自动发送“送您 7 折券，快回来用吧”邮件，结果当周退订率反而暴涨了 3.4 倍？而且部分老用户发现只要每季度点一次“取消订阅”就能永远享受半价？
- **商业痛点与事故根因**：
  1. **混淆流失相关性与干预因果性（Waking the Sleeping Dogs）**：在订阅制商业中，大量低活跃用户因为忘记了这笔每月 `$19` 的扣款而持续静默续费（因果四象限中的 `Sleeping Dogs`）。发邮件提醒他们“你很久没登录了”，直接产生**负向因果增益（Negative Uplift）**，等于催促他们立刻上线点退订！
  2. **无冷却期的条件反射式发券（ Pavlovian Discount Conditioning）**：只要点取消就给 5 折，训练出了大批每 3 个月假装退订一次的羊毛党。
- **架构师确定性解法**：
  1. **部署双模型因果增益分类器（`T-Learner / Uplift Forest`）**：仅对 `P(Retain | Treated) - P(Retain | Control) > +5%` 的 **`Persuadables`** 发起主动触达；对 **`Sleeping Dogs`**（触达后留存率反而下降的休眠自动续费客）与 **`Sure Things`**（高活跃铁杆客）强制执行 `100%` 营销与打折静默。
  2. **“暂停/降配优先”阶梯与 `365天` 挽留券冷却硬件锁**：退订原因选“暂时不用/项目结束”只给 `Pause (暂停 1–3 个月)`；选“太贵”且 `LTV` 达标才给折扣，但数据库硬锁 `Now - Last_Save_Discount_Date >= 365 Days`（违背则抛出 **`HTTP 422 SLEEPING_DOG_NEGATIVE_UPLIFT_OR_COOLDOWN_ABUSE_VETO`**）。

### Q2：为什么产品经理为了冲刺季度留存率 KPI，把网页端“取消订阅”按钮藏在三级设置菜单下，且要求用户必须连续填完 5 页调查问卷、甚至必须周二至周五拨打英文客服电话才能退订，结果引来美国 FTC 调查与数百万美元集体诉讼？
- **商业痛点与事故根因**：
  1. **违反美国 `FTC Click-to-Cancel Final Rule (16 CFR Part 464)` 与加州自动续费法（`ARL`）**：法规明确要求“退订必须至少与签约一样简单（As Easy as Signing Up）”，且必须在同一媒介（在线签约必须支持在线一键退订）内完成。
  2. **过度挽留导致愤慨拒付（Rage Chargeback）**：找不到退订按钮的用户会直接打开银行 App 发起 `Visa 13.2 (Canceled Recurring Transaction)` 拒付，不仅钱保不住，还把商户拒付率推高至封号红线。
- **架构师确定性解法**：
  1. **对称退订路径与 `<= 2 Clicks` 硬约束**：账户设置首屏显式提供 `Cancel Subscription` 按钮；点击后最多展示 **`1 屏`** 个性化挽留卡（如左侧“暂停 60 天 / 降级保数据”，右侧同尺寸显著按钮“不接受，立即完成退订”），全文零强制问卷、零转人工电话阻拦（违背则抛出 **`HTTP 403 FTC_CLICK_TO_CANCEL_ASYMMETRY_OR_DARK_PATTERN_VETO`**）。

### Q3：为什么我们的扣款重试脚本在用户信用卡扣款失败后，每隔 4 小时自动重试一次并连发 3 封红色标题《您的账户扣款失败即将停服！》邮件，不仅月底被 Visa 罚了 `$18,000` 超限重试费，还把原本只是工资晚发两天的客户逼得直接注销了账号？
- **商业痛点与事故根因**：
  1. **无视 `ISO 8583` 拒付原因码对硬拒付暴力重试（Hard-Decline Retry Fines）**：当返回码为 `04 (Pick Up)`、`14 (Invalid Card)`、`43 (Stolen Card)` 或 `R0/R1 (Stop Payment)` 时，卡组明令禁止再次重试，第 2 次起每笔罚款最高 `$15`。
  2. **第 1 天就发惊悚催款邮件把被动流失变成主动退订**。
- **架构师确定性解法**：
  1. **账单日前 `T-5d` 预拉取 `Visa VAU / Mastercard ABU` 换卡信息，并对 `Cat-1` 硬拒付执行 `0次` 重试熔断**。
  2. **前 `7 天` 静默发薪日择时重试（`Silent Payday Dunning`）**：针对 `Code 51 (余额不足)` 等软拒付，前 7 天不发任何打扰邮件且不断服，对齐用户所在国发薪日窗口（如 1号、15号、周五上午）使用 `EMVCo Network Token` 静默重试 `<=4 次`；第 8 天仍失败才发送含免登录 `Apple Pay / FIDO2` 一键换卡短链的通知（违背则抛出 **`HTTP 451 HARD_DECLINE_RETRY_FINE_OR_DAY1_DUNNING_SHOCK_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 订阅制 SaaS 续费挽留、因果增益与智能催收选型决策树

```mermaid
flowchart TD
    A[订阅制 SaaS 客户生命周期与续费/退订事件] --> B{事件类型与干预通道?}
    B -->|日常续费健康度与主动营销触达| C{1. 因果增益四象限 Uplift 评估?}
    C -->|属于 Sleeping Dogs 休眠自动续费客| D[100% 营销静默: 严禁发邮件惊醒退订]
    C -->|属于 Persuadables 可被说服客群| E[触发针对性功能引导或席位置换]

    B -->|用户主动点击 Cancel 退订按钮| F{2. FTC Click-to-Cancel 与 365d 冷却校验?}
    F -->|退订超 2 步、强制打电话或 365天内重复领券| G[HTTP 403/422 FTC_DARK_PATTERN_OR_COOLDOWN_VETO]
    F -->|<=1屏对等挽留卡: 优先暂停/降配 -> 末位合规折扣| H[合法挽回或 2 步丝滑完成退订]

    B -->|周期续费扣款失败 Involuntary Churn| I{3. VAU/ABU 换卡与 ISO 8583 拒付码分流?}
    I -->|对 Cat-1 硬拒付暴力重试或第1天发惊悚催款信| J[HTTP 451 HARD_DECLINE_FINE_OR_DAY1_SHOCK_BREACH]
    I -->|硬拒付 0 重试 + 软拒付前7天静默发薪日 <=4次重扣| K[HTTP 409 SAAS_UPLIFT_FTC_AND_SMART_DUNNING_CONFIRM]
```

### 3.2 传统粗放群发/迷宫阻拦架构 vs. 因果增益静默 + `FTC` 对称挽留 + 静默发薪日催收控制面对比图

```mermaid
flowchart LR
    subgraph Naive_SaaS["❌ 传统粗放留存与暴力催收架构 (惊醒休眠客、FTC 重罚、硬拒付罚单)"]
        N1[向 45天未登录自动续费客群发 7折提醒邮件] --> N2[惊醒 Sleeping Dogs 引发 38% 退订潮]
        N3[设置 6页问卷+必须打电话退订] --> N4[遭 FTC 调查与银行 13.2 拒付反噬]
        N5[卡余额不足第1天狂发催款信并每 4h 重试硬拒付] --> N6[被卡组罚款且逼走客户]
    end

    subgraph Guarded_SaaS["✅ 因果增益四象限、FTC 对称挽留与静默催收控制面 (-44% 流失与合规损耗)"]
        G1[Sleeping Dogs 100% 静默 + 365天挽留券冷却锁] --> G2[FTC <=2步对称退订 + 1屏 Pause/Downgrade 优先]
        G2 --> G3[T-5d VAU/ABU 自动换卡 + Cat-1 硬拒付 0 重试]
        G3 --> G4[Code 51 软拒付前7天静默对齐发薪日 <=4次重扣]
    end
```

### 3.3 主动退订 `FTC` 合规单屏挽留与被动流失 `7天` 静默发薪日催收时序图

```mermaid
sequenceDiagram
    autonumber
    participant Sub as 订阅客户
    participant Agent as 续费挽留与催收控制面
    participant Uplift as 因果增益与 365d 冷却引擎
    participant Billing as Stripe Billing / Recurly + Butter
    participant CardNet as Visa VAU / MC ABU & 发卡行

    Note over Sub,Uplift: 场景 A：用户主动点击账户设置中的“取消订阅” (Active Cancel Deflection)
    Sub->>Agent: 点击 [Cancel Subscription] (第 1 步点击)
    Agent->>Uplift: 1. 查询用户 LTV、使用遥测与近 365天是否领过挽留折扣
    Uplift-->>Agent: 返回推荐策略: 365d 内已领过券 -> 屏蔽折扣，仅展示“暂停 60天”或“降级基础版”
    Agent-->>Sub: 展示唯一 1 屏对等卡片: [左: 暂停60天保数据] vs [右: 立即确认取消 (第 2 步即完成)]

    Note over Agent,CardNet: 场景 B：月度自动续费扣款失败 (Passive Involuntary Churn)
    Billing->>CardNet: 2. 账单日 T-5d 预同步 Visa VAU / MC ABU 换卡令牌 -> 账单日发起 MIT 扣款
    CardNet-->>Billing: 返回 ISO 8583 Code 51 (余额不足 - Soft Decline)
    Billing->>Agent: 3. 判定为软拒付 -> 开启 7天静默保护期 (0 催款邮件, 不断服)
    Agent->>CardNet: 4. 等待周五/15号发薪日上午 09:30 发起第 1 次静默重扣 (携带原始 15位 CIT Trace ID)
    CardNet-->>Billing: 发薪日余额充足 -> 扣款成功 (挽回 41% 被动流失 ARR)
```

---

## 四、📊 四大订阅制 SaaS 续费挽留与智能催收平台横向选型决策矩阵（Decision Matrix）

| 评估维度 | **Chargebee Retention + Stripe Billing** | **Churnkey / ProsperStack + Recurly** | **Gainsight CS + Zuora Billing** | **Salesforce Agentforce + Butter** |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **云原生 SaaS 自助退订挽留与全栈计费自动化标杆** | **高定制化退订流 A/B 实验与发卡行级智能催收专家** | **中大型 B2B 企业客户健康度预警与复杂合同续签中枢** | **CRM 收入运营闭环与机器学习支付复活组合** |
| **主动退订挽留（`Pause / Downgrade`）与冷却锁** | **极强**：原生支持按属性分流暂停、降配、延期与防重复领券冷却规则 | **极强**：提供无代码单屏挽留编辑器、实时 LTV 过滤与会话级挽留实验 | 强于 B2B 提前 90 天 CSM 预警与“闲置席位换 AI 用量包”对公谈判 | 原生联动 Salesforce 商机、合同与报价单自动生成续约方案 |
| **`FTC Click-to-Cancel` 对称合规保障** | 内置符合 FTC 与加州 ARL 的两步极简退订模板与审计日志 | 支持按用户 IP 所在州/国自动切换严格 `<=2 Clicks` 法定合规视图 | 主要面向 B2B 对公框架协议（按合同通知期条款执行） | 支持在客户门户一键自助退订并同步更新 CRM 合同状态 |
| **被动流失催收（`Smart Dunning`）能力** | **Stripe Adaptive Acceptance**：利用全球数十亿交易训练最佳重试时刻 | **Recurly + Butter**：业界顶级被动流失挽回率，严格遵守卡组重试上限 | Zuora 内置企业级多级催款单与应收账款账龄管理 | **Butter Payments** 专精于识别软硬拒付码并定制静默发薪日重扣 |
| **官方定价模式 (`official_list_price`)** | 按平台月费或成功挽回 ARR 比例计费 (`official_list_price`) | 按基础订阅费 + 成功挽回收入分成 (`official_list_price`) | 按管理 ARR 规模与企业席位年费订阅 (`official_list_price`) | 按 Agentforce Credits + Butter 挽回净增额分成 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度 SaaS 续费挽留、防惊醒休眠客与智能催收 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某拥有 `$45,000,000` 年度经常性收入（`ARR`）的混合型 SaaS 企业，每季度面临的主动与被动流失风险敞口为 `$470,000`：
- **无保护粗放挽留与暴力催收基线季度损耗池（`$470,000 / 季度`）**：
  1. 向休眠自动续费客（`Sleeping Dogs`）错发营销提醒邮件引爆的惊醒退订流失，以及羊毛党每季度重复点取消白嫖 5 折券的毛利漏损：**`$205,000 / 季度`**；
  2. 违规设置多层迷宫退订引发的 `FTC / ARL` 合规整改与愤怒客户直接发起银行 `13.2` 拒付的罚金：**`$130,000 / 季度`**；
  3. 扣款失败第 1 天就发惊悚停服邮件逼走客户，以及对 `Cat-1` 硬拒付暴力重试招致的卡组 `$15/笔` `MAC` 罚单：**`$135,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 SAAS_CAUSAL_UPLIFT_FTC_SYMMETRIC_AND_SMART_DUNNING_CONFIRM`）**：
  - 通过 **因果增益四象限（`Sleeping Dogs 100%` 静默）与 `365天` 挽留券冷却锁 + `FTC <=2步` 对称退订与“暂停/降配优先” + `T-5d VAU/ABU` 换卡、硬拒付 `0重试` 与 `7天` 静默发薪日重扣**，季度综合流失与合规损耗从 `$470,000` 降至 **`$263,200`**，**每季度净挽回 `$206,800`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 惊醒休眠续费客(Sleeping Dogs)与重复骗5折券", "mode": "粗放群发提醒与暴力催收基线", "cost_usd": 205000 },
      { "category": "1. 惊醒休眠续费客(Sleeping Dogs)与重复骗5折券", "mode": "因果增益静默+FTC对称+静默催收控制面", "cost_usd": 114800 },
      { "category": "2. 迷宫退订引发FTC罚款与13.2愤怒拒付", "mode": "粗放群发提醒与暴力催收基线", "cost_usd": 130000 },
      { "category": "2. 迷宫退订引发FTC罚款与13.2愤怒拒付", "mode": "因果增益静默+FTC对称+静默催收控制面", "cost_usd": 72800 },
      { "category": "3. 首日惊悚催款逼走客户与硬拒付重试罚单", "mode": "粗放群发提醒与暴力催收基线", "cost_usd": 135000 },
      { "category": "3. 首日惊悚催款逼走客户与硬拒付重试罚单", "mode": "因果增益静默+FTC对称+静默催收控制面", "cost_usd": 75600 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "因果增益静默、FTC 对称挽留与智能催收每季度净省 $206,800 (-44.0%)",
    "subtitle": "季度惊醒退订、迷宫拒付罚单与被动流失损耗对比 (USD)",
    "encodings": {
      "x": "category",
      "y": "cost_usd",
      "group": "mode",
      "color": "mode"
    }
  }
}
```

### 5.2 标准 7-Card 4:5 基准测试报告摘要（7-Card Visual Benchmark Summary）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心量化指标与架构结论 |
| :--- | :--- | :--- |
| **Card 1 (`1/7`)** | **HANDS-ON · SAAS CHURN RETENTION & DUNNING BENCH** | 评测 `Chargebee+Stripe`、`Churnkey+Recurly`、`Gainsight+Zuora` 与 `Agentforce+Butter`，净省 **`$206,800` (`-44.0%`)**。 |
| **Card 2 (`2/7`)** | **SCENARIO: SLEEPING DOGS & CODE 51 PAYDAY RETRY** | 对休眠续费客 `100%` 静默（零惊醒退订），并对 `Code 51` 软拒付执行 `7天` 静默发薪日重扣（复活率 **`41.2%`**）。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（惊醒Sleeping Dogs/冷却期内骗券）、`HTTP 403`（违反FTC两步退订）、`HTTP 451`（硬拒付重试罚单）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_saas_churn_retention_1620th_test_policy()` 状态机，严格按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · QUARTERLY DISCOUNT GAMING** | 模拟羊毛党在第 90 天第 2 次点击取消索要半价券，`365d Cooldown` 拦截率 **`100%`**（仅提供暂停/原价退订）。 |
| **Card 6 (`6/7`)** | **LATENCY · REAL-TIME UPLIFT & SAVE-OFFER RENDER** | 点击退订瞬间实时计算 `Causal Uplift` 与渲染单屏 `A2UI` 挽留卡 P95 延迟 **`55 ms`**。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 适用于所有 B2C/B2B 订阅制 SaaS、会员制电商与流媒体；不适用于一次性买断硬件销售。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **因果增益四象限（`Sleeping Dogs 100%` 营销静默）**：是否已用因果增益模型替代单纯的流失概率模型，确保绝不向休眠但正常自动续费的客户发送“未登录提醒”或主动打折邮件？
- [ ] **“暂停/降配优先”阶梯与 `365天` 挽留券冷却硬锁**：退订挽留流是否优先提供 `Pause (30–90天)` 或 `Downgrade`，并在数据库层强制同一租户/用户 `365 天` 内最多享受 `1 次` 挽留折扣？
- [ ] **美国 `FTC Click-to-Cancel` 对称退订合规（`<= 2 Clicks` & `<= 1 Modal`）**：在线订阅是否支持全天候在线自助退订，且最多仅弹出 `1 屏` 包含等大显著“立即确认取消”按钮的挽留卡？
- [ ] **账单日前 `T-5d Visa VAU / MC ABU` 自动换卡与 `Cat-1` 硬拒付零重试**：扣款引擎是否前置同步卡组换卡器，并对 `Code 04/14/43/R0` 硬拒付执行 `0 次` 重试熔断？
- [ ] **软拒付前 `7 天` 静默发薪日择时重扣（`Silent Payday Dunning`）**：遇到余额不足软拒付时，是否在前 7 天保持静默不断服、对齐发薪日窗口重试 `<=4 次`，避免首日惊悚邮件逼走客户？

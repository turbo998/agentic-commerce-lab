# 🏆 B2B SaaS 产品驱动销售（`Product-Led Sales, PLS`）、企业域名聚合成单（`PQA Roll-Up`）与自助刷卡转企业对公（`Self-Serve-to-Enterprise Prorated Migration`）Agent 选型对比：`Pocus / Common Room` vs. `Stripe Billing + Salesforce` vs. `Zuora` vs. `WorkOS + Chargebee` 架构指南（🏆 全库第 1,510 项确定性单元测试重大里程碑！）

> **文档元数据（Document Metadata）**
> - **面向读者**：为混合增长型（`PLG + Enterprise Sales`）SaaS 公司设计产品合格账户（`PQA`）识别、多部门散装工作区合并、以及“信用卡月付平滑升级为对公 `Net-30` 年框且按秒折算抵扣”的 **Cloud & AI Solution Architect**
> - **核心场景**：某世界 500 强客户旗下的 6 个研发团队各自用员工信用卡开了 6 个 `$400/月` 的小团队空间，年消费已达 `$28,800` 却分散在系统里无人跟进；当客户 CIO 终于签下 `$120,000/年` 的企业级对公总合同时，由于计费系统未做原子级迁移，**那 6 张员工信用卡每个月还在被继续自动扣费**（引发客户财务震怒投诉“一企两收”）；或者销售代表（`AE`）不出力拓展新席位，直接把客户原本就有的 `$80,000` 自助刷卡流水改挂到自己名下白拿 10% 全额提成（**销售抢夺自然流佣金套利**）
> - **里程碑标记**：**🏆 全库第 1,510 项确定性单元测试重大里程碑（1,510th Deterministic Unit Test Major Milestone · Round 513 · #632 · SVG #956 · Sandbox #406）**
> - **双语版本**：[**中文 (当前)**](b2b-saas-pls-pqa-domain-rollup-stripe-pocus-1510th-test-faq.md) | [**English (`b2b-saas-pls-pqa-domain-rollup-stripe-pocus-1510th-test-faq.en.md`)**](b2b-saas-pls-pqa-domain-rollup-stripe-pocus-1510th-test-faq.en.md)

![B2B SaaS 产品驱动销售 PLS、企业域名 PQA 聚合与按秒折算迁移架构图](../assets/svg/956-b2b-saas-pls-pqa-rollup-proration-1510th-test-2026-12-05.svg)

---

## 一、📌 核心选型结论速览（Executive Summary）

现代 AI 与 SaaS 企业（如 OpenAI、Figma、Notion、Cursor、Datadog）普遍采用**“底部员工自助刷卡试用（PLG Self-Serve）+ 顶部大客户销售收网签年框（Enterprise Sales）”**的双轮驱动模式。但在从“散装自助刷卡”切向“企业级统一结算”的交接面上，若无确定性控制面，极易发生三大工程与财务灾难：
1. **散装子空间未按母公司邓白氏树（`DUNS Hierarchy`）聚合或把免费公共邮箱误判为大客户线索**：同一跨国集团的员工可能使用 `@acme.com`、`@acme-uk.co.uk` 或子公司域名注册了 8 个独立工作区；若只按单个工作区判断，永远触发不了升级阈值；反之，若不对 `@gmail.com / @outlook.com / @edu` 公共邮箱做硬隔离，高薪大客户销售（`AE`）每天会被海量个人学生用户淹没（违者拦截 `HTTP 422`）；
2. **“对公年框已生效，但底下 6 张员工信用卡还在月月自动扣款”双倍收费事故（`Card + PO Double-Billing`）**：客户签下企业级 `Net-30` 对公合同后，必须在一个分布式事务中**原子级终止该企业名下所有散装自助信用卡订阅（`cancel_at = MSA_Start_Timestamp`）**，并将各子空间尚未用完的当月/当年预付余额按秒折算（`Prorated Unused Credit`），自动生成贷项通知单（`Credit Memo`）直接冲抵首期企业对公发票（严禁一边收对公巨款、一边继续扣员工信用卡，违者拦截 `HTTP 403`）；
3. **销售抢夺自然自助流水骗提成（`Self-Serve Baseline Poaching`）与无 `DNS TXT` 验权强行合并工作区泄密**：销售佣金规则（`ROE`）必须在系统底层锁死**“存量自助 `ARR` 归公司自然增长，销售仅对净增扩展部分（`Net-New Expansion ARR >= +25%`）计提佣金”**；同时将散装工作区并入企业 `SAML SSO` 组织前，必须强制校验企业 IT 管理员完成的 **`DNS TXT` 域名所有权加密验证**（防外部人员注册同名企业空间吞并他人数据，拦截 `HTTP 451`）。

**架构师四大 B2B SaaS 产品驱动销售（`PLS`）与账单迁移平台选型结论一步到位**：
- **数据仓库原生聚合跨工作区产品使用信号（`PQA`）与大客户销售作战台**：首选 **`Pocus` 或 `Common Room`**；
- **自助信用卡订阅一键按秒折算升级为企业对公合同（`Subscription Schedules + Credit Notes`）**：首选 **`Stripe Billing + Salesforce Revenue Cloud`**；
- **超大型集团母子公司多层级合并账单（`Hierarchical Parent-Child Billing`）与 `ASC 606` 合规**：首选 **`Zuora Unified Monetization`**；
- **企业域名 `DNS TXT` 自动化验权、散装工作区收编（`Domain Capture`）与 `SAML/SCIM` 开通**：首选 **`WorkOS + Chargebee`**。

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（The "Why" & Architecture Redlines）

### Q1：某大厂 50 个工程师分散在 6 个独立团队空间里用我们的产品，且全达到了用量上限，为什么我们的 CRM 里显示的还是 6 个不起眼的小散户？
- **根因剖析**：CRM 线索按单次注册邮箱或单个 `Workspace_ID` 建档，缺乏基于企业域名与母子公司图谱的账户级聚合（`Account-Level Roll-Up`）。
- **确定性架构红线（`HTTP 422 FREEMAIL_PQL_NOISE_OR_UNCLUSTERED_DOMAIN_PQA_BREACH`）**：
  1. **公共邮箱硬过滤与 `DUNS` 母子公司域名聚类**：首先拦截 `gmail/yahoo/qq/163/.edu` 进入企业销售队列；将所有认证企业邮箱及关联子公司域名映射至唯一 `Parent_DUNS_Account_ID`；
  2. **跨空间复合 `PQA` 触发门禁**：当同一 `Parent_DUNS` 下累计满足 `Active_Seats >= 15`、分布于 `>= 3` 个部门工作区、或触及企业级安全功能（如点击 `SSO / Audit Log` 升级提示）时，才生成高优 `PQA` 派单给 `AE`（违者拦截 `HTTP 422`）。

### Q2：客户刚签完 `$100,000` 的企业对公年框，结果下个月他们副总裁的个人信用卡又被扣了 `$1,200` 原团队版月费，直接投诉到 CEO 要求退单——架构怎么 100% 杜绝？
- **根因剖析**：“新建企业对公合同”与“注销原自助信用卡订阅”是两套人工割裂的操作，销售签完单忘了通知财务去关停散装卡订阅。
- **确定性架构红线（`HTTP 403 ACTIVE_SELF_SERVE_CARD_DOUBLE_BILLING_OR_UNCREDITED_PRORATION_VETO`）**：
  1. **企业合同激活瞬间原子级清退同域信用卡订阅（`Atomic Sub-Workspace Sweep`）**：当企业 `MSA` 状态流转为 `ACTIVE` 时，受托控制面自动扫描该认证域名下全部 `Self_Serve_Subscription_IDs`，在同一事务内执行 `cancel_immediately(prorate=True)`；
  2. **剩余预付天数精确到秒折算冲抵对公首期账单**：自动汇总各子空间未消耗完的预付金额 `Sum(Unused_Prepaid_Cents)`，直接作为 `Credit_Note` 扣减首张 `Net-30` 企业发票应付额（若存在未关停的同域信用卡订阅，立即抛出 `HTTP 403` 阻断对公开票）。

### Q3：怎么防止销售代表把客户原本就有的 `$60,000/年` 自助刷卡流水简单换个对公合同抬头，一分钱新増都没卖出去却拿走 `$6,000` 新签提成？
- **根因剖析**：佣金核算未扣除合并前的历史自助付费基线（`Pre-Existing Self-Serve ARR Baseline`）。
- **确定性架构红线（`HTTP 451 SELF_SERVE_ARR_COMMISSION_POACHING_OR_UNVERIFIED_DNS_TXT_CLAIM_BREACH`）**：
  1. **增量 `ARR` 佣金隔离公式（`Incremental Expansion ARR ROE`）**：系统在 `PQA` 立项瞬间快照锁死该域名下全部存量自助年化流水 `Baseline_Self_Serve_ARR`；销售可计提佣金基数强制设为 `Commissionable_ARR = max(0, Total_Enterprise_Contract_ARR - Baseline_Self_Serve_ARR)`，且要求合同净增幅 `>= 25%`；
  2. **收编工作区前强制 `DNS TXT` 域名所有权挑战**：将散装工作区划归企业管理员统一管控前，必须校验企业主域名下的加密 `DNS TXT` 记录（未验权或零增量抢单拦截 `HTTP 451`）。

---

## 三、🧭 直观可视化图解（Mermaid 选型决策树 + `PLS & Proration` 控制面架构图 + 平滑迁移时序图）

### 3.1 B2B SaaS 产品驱动销售（`PLS`）与计费迁移平台选型决策树
```mermaid
flowchart TD
    A[B2B SaaS 产品驱动销售 PLS 与账单迁移选型] --> B{核心架构诉求是 PQA 信号挖掘、账单平滑合并，还是企业域名收编?}
    B -->|需要从 Snowflake/BigQuery 挖掘跨空间产品活跃度<br/>自动为销售聚合高意向企业账户 (PQA)| C["Pocus / Common Room<br/>(数仓原生 PQA 评分 + 跨部门工作区热力图 + 自动派单)"]
    B -->|需要将自助刷卡订阅无缝升级为对公年框<br/>并自动按秒折算退还/抵扣未用完的信用卡月费| D["Stripe Billing + Salesforce Revenue Cloud<br/>(原生按秒 Proration 贷项通知单 + 自助转对公无缝切换)"]
    B -->|大型跨国企业复杂母子公司多层级合并账单<br/>与严格 ASC 606 合同变更收入确认| E["Zuora Unified Monetization<br/>(父子账户层级汇总开票 + 自动合同合并会计分录)"]
    B -->|需要验证企业 DNS TXT 域名所有权<br/>一键收编散装影子空间并开启 SAML SSO / SCIM| F["WorkOS + Chargebee<br/>(自动化域名认领 Domain Capture + 开箱即用企业 SSO)"]
```

### 3.2 端到端 `DUNS PQA` 聚合、信用卡按秒折算清退与增量佣金控制面架构图
```mermaid
flowchart LR
    subgraph Workspaces["底部散装自助刷卡工作区"]
        W1["Team A/B/C: 6个同域名信用卡月付空间"]
        W2["Upgrade: 签署 $120k 企业 Net-30 总合同"]
    end

    subgraph ControlPlane["确定性 PLS 聚合与自助转对公受托控制面"]
        G1["Gate 1: 公共邮箱过滤与 DUNS 母子公司 PQA 聚合<br/>剔除 gmail 噪音 + 跨 >=3空间聚合派单 (HTTP 422)"]
        G2["Gate 2: 原子关停子空间信用卡与按秒折算抵扣门禁<br/>生效瞬间停扣全部员工卡 + 余额冲抵对公票 (HTTP 403)"]
        G3["Gate 3: 扣减存量自助基线计提佣金与 DNS TXT 门禁<br/>仅对净增 ARR 发提成 + 强验域名所有权 (HTTP 451)"]
    end

    subgraph Enterprise["统一企业租户与精准总账"]
        L1[零双倍扣费投诉 + 真实净增 ARR 提成 + 安全收编]
    end

    W1 --> G1
    W2 --> G2 --> G3
    G1 & G3 -->|HTTP 409/200 无缝升级企业版| L1
```

### 3.3 跨部门域名聚合 `PQA`、原子停扣 6 张员工信用卡并抵扣对公首期发票时序图
```mermaid
sequenceDiagram
    autonumber
    participant PLS as PQA 信号引擎 (Pocus / WorkOS)
    participant G as PLS 与账单迁移受托控制面
    participant BIL as 计费引擎 (Stripe Billing / Zuora)
    participant CRM as Salesforce CRM 与佣金账本

    PLS->>G: 1. 检测到 @acme.com 下有 6个独立信用卡空间 (共 28名活跃用户，存量自助 ARR=$28,800)
    G->>CRM: 2. 过滤免费邮箱并通过 DUNS 聚合生成企业级 PQA 商机，锁死存量基线 $28,800 (防 HTTP 422)
    Note over PLS,CRM: 客户 CIO 签署 $100,000/年 企业对公合同 (并完成 acme.com DNS TXT 验证)
    CRM->>G: 3. 发起企业租户合并与 Net-30 首期开票请求
    G->>BIL: 4. 原子停扣 6张员工信用卡订阅，算出未用完预付余额 $1,450 自动抵扣对公发票 (实开 $98,550，防 HTTP 403)
    G->>CRM: 5. 校验 DNS TXT 通过，按净增 ARR ($100,000 - $28,800 = $71,200) 核算 AE 佣金 (防 HTTP 451，HTTP 409)
```

---

## 四、📊 四大 B2B SaaS 产品驱动销售（`PLS`）与账单迁移平台横向选型决策矩阵

| 选型评估维度 | `Pocus / Common Room` | `Stripe Billing + Salesforce` | `Zuora` | `WorkOS + Chargebee` |
| :--- | :--- | :--- | :--- | :--- |
| **核心优势场景** | 跨工作区产品使用信号挖掘、域名聚合与销售触发编排 | 自助信用卡订阅与企业对公发票混合计费及秒级折算 | 大型跨国集团父子账户合并开票与复杂 `ASC 606` 合规 | 企业域名 `DNS TXT` 验权、影子空间自动收编与 `SAML SSO` |
| **`DUNS` 域名聚类与 `PQA` 评分** | **行业标杆**（数仓直连聚合多空间活跃度与外部融资信号） | 依赖 CRM 插件或外部数据清洗 | 偏重账单与财务结算层 | 强（实时识别同企业域名下的散装注册用户） |
| **信用卡转对公按秒折算抵扣** | 不负责底层计费结算 | **行业标杆**（原生支持取消旧卡订阅并将剩余秒数转为对公 Credit） | **行业标杆**（强大的多订阅合并与按日/按秒折算引擎） | **极强**（Chargebee 原生支持自助转离线对公发票折算） |
| **域名所有权验权与增量佣金锁** | **极强**（精准快照销售介入前的自助 ARR 基线） | **极强**（Salesforce CPQ 锁定存量基线与净增扩展 ARR） | 支持存量合同与新增合同拆分核算 | **行业标杆**（WorkOS 提供开箱即用的 DNS TXT 验证向导） |
| **官方参考定价（`official_list_price`）** | 按销售席位与数据规模阶梯 SaaS 年费 | 账单流水 `0.5%–0.8%` + Salesforce 许可 | 企业级平台年费 + 流水阶梯 | WorkOS `$125/月/SSO连接` + Chargebee 订阅费 |

---

## 五、🧪 `DUNS PQA` 聚合、信用卡折算清退与增量佣金测算（7-Card 报告摘要）

> **数据来源声明（Provenance Metadata）**：以下测算基于 `lab/webiq_commerce_demo.py` 中的确定性仿真函数 `evaluate_b2b_saas_pls_1510th_test_policy`（对应季度因既收对公发票又继续扣员工信用卡引发的拒付退单、高薪销售盲目跟进免费邮箱散户浪费的 `CAC`、以及存量自助 `ARR` 被虚报为新签提成风险池 `$470,000/季度`，`provenance: "synthetic"`, `independently_reproduced: false`；各平台费率标注为 `official_list_price`）。

| 卡片编号 | 7-Card 报告模块 | 关键量化发现与确定性门禁动作 |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | 在季度“卡+对公”双倍扣费投诉、散户噪音浪费 `CAC` 与存量流水骗提成风险池 `$470,000` 场景下，启用 `DUNS PQA` 聚合 + 原子停卡折算抵扣 + 净增 `ARR` 佣金锁后，净损耗降至 `$263,200`，**单季净省 `$206,800`（`-44.0%`）**。 |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | 拦截把免费公共邮箱派给大客户销售或未聚合子公司工作区（`HTTP 422`），否决未关停底层员工信用卡的直接对公开票（`HTTP 403`），并阻断对存量自助基线计提新签佣金或无 `DNS TXT` 强并租户（`HTTP 451`）。 |
| **Card 3** | `3/7 · WHAT I TESTED` | 验证 5 类确定性决策路径：`HTTP 200`（基线）、`HTTP 422`（免费公共邮箱噪音流入企业销售队列或未按 `DUNS` 聚合多工作区 `PQA` 拦截）、`HTTP 403`（对公合同生效后未原子关停子空间信用卡导致双倍扣费或未折算抵扣预付余额否决）、`HTTP 451`（销售侵占存量自助 `ARR` 骗取新签佣金或未验 `DNS TXT` 强并工作区拦截）、`HTTP 409`（第 1,510 项单元测试里程碑确认）。 |
| **Card 4** | `4/7 · UNDER THE HOOD` | 展示 `B2bSaasPls1510thTestPolicyInput` 数据契约与信用卡按秒折算冲抵器。 |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | 在 100 组跨月/跨年混合周期信用卡工作区合并入企业年框测试中，双倍扣费发生率与折算美分误差均为 `0`。 |
| **Card 6** | `6/7 · LATENCY` | 域名 `DUNS` 聚合、子订阅折算汇总与增量佣金基数校验耗时 P95 `< 0.7ms`。 |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**：所有同时具备自助刷卡（`PLG`）与大客户销售（`PLS`）的 B2B SaaS 及 AI 平台；**Not for**：无自助注册入口的纯传统定制外包项目。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist

- [ ] **硬过滤免费公共邮箱，并按母公司 `DUNS` 聚合跨部门散装工作区（`>=15人 / >=3空间`）生成企业级 `PQA`**：让大客户销售只打高转化确定性仗（防 `HTTP 422`）。
- [ ] **企业对公合同生效瞬间原子级取消同域全部员工信用卡订阅，并将未用完预付天数按秒折算直接冲抵对公首期发票**：100% 根除“既收对公支票又扣员工信用卡”（防 `HTTP 403`）。
- [ ] **销售佣金强制扣除立项前存量自助 `ARR` 基线（仅对净增扩展部分计提），且合并企业工作区前必验 `DNS TXT` 所有权**：防佣金套利与租户劫持（防 `HTTP 451`）。

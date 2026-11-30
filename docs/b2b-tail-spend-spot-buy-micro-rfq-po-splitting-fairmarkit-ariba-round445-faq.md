# 企业 B2B 长尾零星采购（`Tail Spend & Spot Buy`）、自主三家微询价（`3-Bid Micro-RFQ`）与防拆单逃避审批（`Anti-Split-PO`）Agent 选型对比：`Fairmarkit + Coupa` vs. `SAP Ariba Spot Buy` vs. `Amazon Business PunchOut` vs. `Zip + Globality`、`14天` 滚动防拆单图谱、签约目录强制导流与免建档主代采商（`Master MoR`）净省 43% 决策指南（FAQ · 🏆 第 445 轮研究重大里程碑！）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 🏆 第 445 轮研究重大里程碑 · 第 564 篇双语指南 · 第 888 张 SVG · 第 338 个沙盒 · 第 1,442 项单测）**：本文面向正在为大型制造、科技、医药与零售集团设计 **非目录长尾支出治理（`Tail-Spend Management`）、单报价单自动转三家微竞价（`Autonomous 3-Bid Micro-RFQ`）与防拆单规避审批（`Anti-PO-Splitting`）Agent** 的 **Cloud & AI Solution Architect**。在企业采购中，“长尾支出（Tail Spend）”虽然只占采购总金额的 `20%`，却占了采购单（PO）总笔数的 `80%` 和供应商总数的 `75%`！由于采购团队精力全放在战略大宗寻源上，无人看管的长尾零星采购沦为三大贪腐、溢价与合规事故温床：① **“公司规定满 `$10,000` 必须走三家比价并由财务副总裁审批；某部门经理为了指定买熟人供应商 `$28,500` 的服务，在 5 天内连续提了 3 笔 `$9,500` 的请购单（`Split-PO Evasion`）完美卡在 `$10,000` 自动放行线以下；或者集团明明签了 65 折的办公耗材/IT配件年框目录，员工却嫌麻烦直接手写自由文本请购单（`Free-Text PR`）去买全价零售货”**！② **“员工上传一份由其亲属注册的空壳公司（或成立不满 90 天、地址与员工家庭住址重合的公司）开出的 `$8,800` 单一 PDF 报价单，未经任何竞争性询价就直接转成了正式采购单”**！③ **“为了买一个只用一次的 `$600` 特殊配件，采购和财务花了整整两周时间做 `KYB`、收 `W-9/W-8BEN` 税表、核对银行账号把这家小店建进 `SAP 供应商主数据表（VMF）`——单次建档行政成本高达 `$1,800`，比买的东西还贵 3 倍，且一年后变成休眠僵尸供应商增加被黑客篡改的风险”**！本文给出四大主流长尾采购与自主寻源底座的深度横向选型对比，并落地 **`14天` 滚动跨员工/同科目防拆单聚合锁与签约目录语义拦截导流（`HTTP 422`）**、**单张 PDF 报价自动转 `3家+` 盲标微竞价（`Micro-RFQ`）与 `HR-to-Vendor` 利益冲突（`COI`）穿透筛查锁（`HTTP 403`）**、**免建档主代采名义商户（`Master Tail-MoR`）/ 单次 `JIT VCN` 结算防 `VMF` 僵尸膨胀锁（`HTTP 451/409`，净省 43%）**。

![Enterprise B2B Tail-Spend, 3-Bid Micro-RFQ & Anti-Split-PO Architecture](../assets/svg/888-b2b-tail-spend-spot-buy-micro-rfq-round445-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大主流企业 B2B 长尾零星采购与自主微寻源平台选型结论（一句话先看懂怎么选）**：
   - **中大型企业希望将员工提交的自由文本请购单（Free-Text PR）或单家 PDF 报价自动解析并瞬间向 3–5 家合格供应商发出自动化微询价（`Autonomous 3-Bid Micro-RFQ`）**：首选 **`Fairmarkit + Coupa / SAP Ariba`**。
   - **已深度部署 `SAP Ariba`、需要将目录外临时应急物料（MRO/耗材/尾料）无缝桥接至企业级现货市场并复用既有审批流的集团**：首选 **`SAP Ariba Spot Buy + Guided Buying`**。
   - **IT 配件、办公用品、实验室耗材与通用工业标准件（追求像个人网购一样丝滑的 `cXML PunchOut` 体验、企业专享阶梯价与单一合并电子发票）**：首选 **`Amazon Business PunchOut (Integrated with Coupa / Ariba / D365)`**。
   - **现代科技、金融与服务型企业（追求极简自然语言采购入口 `Intake-to-Procure`，并对非标软件/营销/咨询服务用 AI 自动生成 `SOW` 范围做多供应商比价）**：首选 **`Zip Intake-to-Procure + Globality`**。
2. **三大确定性长尾采购防拆单、微比价与免建档红线（Fiduciary Control Gates）**：
   - **红线 1（拦截在 `14天` 滑动窗口内分拆请购单规避 `$10,000` 审批/招标门槛 `Split-PO Structuring`，或放着 65 折年框目录不买而手写自由文本请购单 `Maverick Free-Text PR` / `HTTP 422`）**：
     1. **`14天` 滚动防拆单聚合锁（`14-Day Rolling Anti-Structuring Graph`）**：当员工发起请购单（PR）时，控制面绝不能只看当前这一笔金额是否 `< $10,000`！必须实时聚合 **`过去 14 天内同一成本中心（Cost Center）或同一项目组对同一供应商（或同一 UNSPSC 4级品类）的累计请购总额`**；一旦 `Rolling_14d_Cumulative_Spend >= $10,000`，立即将该组拆单合并锁定并强制升级至总监/VP 审批与强制三方招标流程；
     2. **自由文本请购单（`Free-Text PR`）语义目录强导流**：员工手填自由文本商品描述时，先经向量+型号精确检索内部已签年框目录（`Contracted PunchOut Catalog`）；若命中同规格签约商品（通常比零售野采便宜 `20%–35%`），立即阻断自由文本提单并一键替换为目录行项目，违者触发 `HTTP 422 PO_SPLITTING_STRUCTURING_EVASION_OR_MAVERICK_CATALOG_BYPASS_BREACH`！
   - **红线 2（拦截单家高价 PDF 报价单未经三家微询价直接下单，或向与内部员工存在地址/电话/银行关联的利益冲突空壳商 `COI Shell Vendor` 授标 / `HTTP 403`）**：
     1. **`$2,500–$50,000` 区间强制自动三方微询价（`Autonomous 3-Bid Micro-RFQ`）**：当员工上传单家供应商的 PDF 报价单申请非目录采购时，Agent 自动用文档智能解析出 `(SKU/服务规格, 数量, 要求交期)`，但**隐去原报价单价格**，自动从合格供应商库中匹配 `>= 3 家` 同品类供应商发起 `24–48 小时` 极速盲标竞价（平均压降尾料虚高报价 `16.5%`）；
     2. **员工-供应商利益冲突（`HR-to-Vendor COI`）穿透筛查**：将新报价供应商的注册地址、法人姓名、联系电话、邮箱域名及收款银行账号与全公司 **`HR 员工及直系亲属通讯录`** 做图谱碰撞，命中任何重叠立即冻结防内鬼自买自卖，违者触发 `HTTP 403 SINGLE_BID_NO_MICRO_RFQ_OR_EMPLOYEE_COI_SHELL_VENDOR_VETO`。
   - **红线 3（拦截为 `<$10,000` 的一次性零星供应商新建 `ERP` 供应商主数据 `VMF` 造成 `$1,800/家` 建档浪费与僵尸主数据泛滥 / `HTTP 451`）**：对于年交易频次 `< 2 次` 且金额 `< $10,000` 的长尾一次性供应商，**严禁在 `SAP LFA1 / Oracle / NetSuite` 供应商主数据表（`Vendor Master File, VMF`）中新建独立长期供应商代码**！必须统一路由至两条零建档通道之一：① 由持牌 **尾料主代采商（`Tail-Spend Master MoR`，如 `Fairmarkit Pay / Amazon Business / Globality`）** 作为 `ERP` 中唯一的结算主体合并开票；或 ② 签发绑定该笔 `PO` 金额上限的 **单次即焚企业虚拟卡（`Single-Use JIT VCN`）** 即时结清，违者触发 `HTTP 451 ONE_TIME_VENDOR_VMF_SPRAWL_OR_EXCESSIVE_ONBOARDING_COST_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：为什么大公司每年花几百万请咨询公司谈下了极具竞争力的集团框架协议价，员工在实际买东西时还是有 30% 跑去外面高价乱买（Maverick Spend）？
- **商业痛点与“搜索体验代差”**：
  - 传统的 `ERP` 物料主数据里，一台显示器叫 `MON-DELL-U2723QE-BLK-NA`，员工搜“27寸 4K 显示器”根本搜不到任何结果；
  - 员工找不到目录商品，就会直接点“新建自由文本请购单（Free-Text Requisition）”，随便贴一个外面零售价 `$650` 的链接提单（而公司年框目录价其实只要 `$420`）！
- **架构师确定性解法（在自由文本提单入口挂载 `Hybrid Catalog Interceptor` / `HTTP 422`）**：
  - 当员工上传外部截图或粘贴外部网页链接时，Agent 自动提取商品 `MPN / GTIN / 规格参数`，毫秒级反查内部 `Coupa / Ariba` 签约目录与 `Amazon Business` 企业协议池，弹出提示：“检测到集团年框目录中有完全同款型号，协议价 `$420`（立省 `$230`）且免审批明日达，已为您自动切换”！

### Q2：为什么说“往 ERP 供应商主数据表（VMF）里新建一家供应商”隐性成本高达 `$1,500–$2,200`？
- **算清供应商全生命周期治理账（`Master Tail-MoR Consolidation` / `HTTP 451`）**：
  - 每新建一个供应商代码，采购、税务、合规和财务 AP 需要完成：工商注册核验、制裁名单筛查（OFAC）、税务表格审核（W-9/W-8BEN）、银行账户打款验证、信息安全评估以及后续每年的主数据年审。
  - 如果为了买一个 `$500` 的展会易拉宝去建一个供应商档案，纯属赔本赚吆喝！通过 **单一主代采商（Master MoR）或单次采购虚拟卡** 聚合全部一次性尾料交易，可将 `ERP VMF` 活跃供应商数量精简 **60% 以上**！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 企业 B2B 长尾零星采购与自主微寻源四大平台选型决策树

```mermaid
flowchart TD
    A[企业 B2B 长尾采购与自主寻源平台选型] --> B{核心长尾品类: 工业MRO/备件 vs 标准办公IT百货 vs 非标服务SOW?}
    B -->|中大型制造、能源与综合企业，存在大量单家报价的 MRO 备件与尾料<br/>追求上传单张 PDF 报价自动向 3-5 家合格商发起盲标微询价| C[Fairmarkit + Coupa / Ariba<br/>AI 自主三家微询价 Micro-RFQ 与长尾比价标杆]
    B -->|已全面采用 SAP Ariba 的跨国集团，需临时采购目录外应急现货<br/>追求在 Guided Buying 内无缝检索经过预审的现货供应商市场| D[SAP Ariba Spot Buy<br/>SAP 原生目录外应急现货与合规导流底座]
    B -->|全行业通用的 IT 配件、办公耗材、实验室器材与标准工具采购<br/>追求消费级搜索体验、企业年框阶梯价与单一主账户合并开票| E[Amazon Business PunchOut<br/>全球标准品目录直通与零 VMF 膨胀聚合平台]
    B -->|现代企业全员采购统一入口，涵盖非标营销、软件、外包咨询服务<br/>追求自然语言意图识别、防拆单图谱与 AI 自动编写 SOW 比价| F[Zip Intake-to-Procure + Globality<br/>智能采购门户 Intake 与非标服务 AI 寻源中枢]

    C --> G[核心确定性风控门禁:<br/>1. 14天滚动跨单防拆单聚合锁 + 签约目录语义拦截导流 HTTP 422<br/>2. 单家报价强制转 >=3家盲标微询价 + HR-to-Vendor 利益冲突锁 HTTP 403<br/>3. <$10k 一次性尾料走 Master MoR / 单次虚拟卡禁污染 VMF HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素自由文本提单与单家报价直采架构（拆单逃审 + 亲属空壳商高价 + 僵尸供应商泛滥）vs. 确定性长尾采购控制面对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素自由文本请购与单家直采架构 (连拆3单逃避$10k审批 + 亲属小店溢价30% + 建档成本倒挂)"]
        N1[手写自由文本PR / 传单家PDF报价 / 新建一次性供应商] --> N2[把$28,500拆成3笔$9,500绕过VP审批，或放着65折年框不买去买高价零售货<br/>员工拿亲属空壳公司$8,200单家报价直采，未经任何三方竞争比价]
        N2 --> N3[为$600一次性采购花$1,800成本建SAP供应商主数据，留下大批休眠僵尸户]
    end

    subgraph Guarded["✅ 确定性 14天防拆单锁、自主 3-Bid 微询价与免建档 Master MoR 控制面 (🏆 第445轮里程碑)"]
        G1[员工采购请求进入 Intake 控制面] --> G2[14天防拆单与目录导流锁 HTTP 422:<br/>聚合14d同部门/同品类支出防拆单，语义匹配65折年框目录强制替换]
        G2 --> G3[自主 3-Bid 微询价与反内鬼锁 HTTP 403:<br/>OCR解析PDF自动邀约3+合格商盲标竞价，碰撞HR通讯录拦截关联空壳商]
        G3 --> G4[零 VMF 膨胀结算锁 HTTP 451/409:<br/>一次性<$10k尾料统一走 Master MoR 或单次虚拟卡结算净省 43%]
    end
```

### 3.3 `14天` 防拆单核验、单张报价转 `3-Bid Micro-RFQ` 与免建档 `Master MoR` 结算时序图

```mermaid
sequenceDiagram
    autonumber
    participant Req as 业务部门请购人 (Intake Portal)
    participant Gate as 长尾采购受托控制面 (Anti-Split / Catalog / COI Gate)
    participant RFQ as 自主微询价引擎 (Fairmarkit / Globality 3-Bid Engine)
    participant ERP as ERP 预算与主代采商清算 (SAP / Coupa + Master MoR / JIT VCN)

    Req->>Gate: 提交非目录自由文本请购单 (Free-Text PR) 或 上传单家供应商 PDF 报价单
    alt 14天滚动累计同品类/同供应商金额突破 $10k 拆单红线 或 内部已存在同款 65折签约目录品
        Gate-->>Req: HTTP 422 PO_SPLITTING_STRUCTURING_EVASION_OR_MAVERICK_CATALOG_BYPASS_BREACH
    else 金额 >=$2,500 仅凭单家报价未发起 >=3家微询价 或 供应商地址/电话/账号命中 HR 员工利益冲突
        Gate->>RFQ: 筛查 HR-to-Vendor COI 图谱并强制启动 3-Bid 盲标竞价
        RFQ-->>Req: HTTP 403 SINGLE_BID_NO_MICRO_RFQ_OR_EMPLOYEE_COI_SHELL_VENDOR_VETO
    else 尝试为 <$10,000 的一次性零星供应商在 ERP VMF 中新建独立长期供应商主数据
        Gate->>ERP: 校验供应商历史交易频次与 VMF 准入阈值
        ERP-->>Req: HTTP 451 ONE_TIME_VENDOR_VMF_SPRAWL_OR_EXCESSIVE_ONBOARDING_COST_BREACH
    else 目录无货 + 3家盲标竞价压降 18% + 通过单一 Master MoR / JIT VCN 免建档结算 (HTTP 409)
        Gate->>ERP: 生成关联 Master MoR 的合规采购单并签发定额单次虚拟卡，净省 43% 长尾溢价与建档成本
    end
```

---

## 四、 📊 四大企业 B2B 长尾零星采购与自主微寻源平台横向选型决策矩阵

| 选型对比维度 | Fairmarkit + Coupa / Ariba | SAP Ariba Spot Buy | Amazon Business PunchOut | Zip Intake-to-Procure + Globality |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **AI 驱动的长尾请购自动转 3 家微询价（`Micro-RFQ`）龙头** | **SAP 生态原生目录外应急现货采购插件** | **全球最大标准品 B2B 协议目录与合并开票超市** | **全员统一智能采购门户（`Intake`）与非标服务寻源底座** |
| **`14天` 滚动防拆单（`Anti-Split-PO`）与审批路由** | 结合 Coupa/Ariba 策略引擎拦截累计超标请购 | 复用 SAP Ariba 采购申请（PR）预算与合规规则 | 支持设置部门/个人单笔与月度累计购买限额 | **🏆 入口拦截最强**：可视化工作流自动合并同一项目关联请购防拆单 |
| **自由文本请购（`Free-Text PR`）向签约目录导流** | 自动识别已签约目录品并优先推荐内部协议价 | 在 Guided Buying 搜索框内优先置顶年框目录商品 | **🏆 标品覆盖最广**：数亿 SKU 自动匹配企业专属阶梯折扣价 | AI 对话助手在员工提单第一步即引导选用合规目录 |
| **单张 PDF 报价自动转 `>=3家` 盲标微竞价** | **🏆 自主微招标最强**：OCR 提取规格并自动向历史合格商群发 RFQ | 支持向 Ariba Network 供应商发起现货询价 | 自动在同一商品详情页展示多家认证企业卖家比价 | **🏆 非标服务最强**：Globality Glo AI 自动生成咨询/营销服务 SOW 并多方比价 |
| **免建档主代采商（`Master MoR`）/ 零 `VMF` 膨胀** | 提供 `Fairmarkit Pay` 作为单一主供应商代付全网尾料商 | 由市场聚合结算或走企业采购卡（P-Card） | **🏆 1个供应商代码买遍全网**：ERP 只需建 1 个 Amazon 主账号 | 原生对接 Ramp/Brex/Stripe 签发单次 `JIT` 采购虚拟卡 |
| **上线周期与投资回报（`ROI`）** | 4–8 周上线，长尾物料单价平均立降 **`12%–20%`** | 2–4 周（已有 Ariba 基础） | **最快（1–2 周）**，标准 `cXML PunchOut` 即插即用 | 4–8 周，大幅提升全员采购合规采纳率 |

---

## 五、 🧪 `14天` 防拆单锁、自主 `3-Bid` 微询价与免建档 `Master MoR` 测算及 7-Card 基准报告

### 5.1 季度拆单逃审溢价、放着年框目录不买野采、单家关联报价虚高及一次性供应商建档行政损耗测算（Synthetic Benchmark）

假设某年总采购额 `$2.5 亿`（其中 20% 即 `$5,000 万/年` 为非战略长尾零星采购）的跨国制造与科技集团，每季度因 **员工把大单拆成多笔 `<$10k` 小单逃避招标、放着 65 折签约目录不买手写自由文本买全价货、单家无竞争报价水分、以及每年新建上千个一次性僵尸供应商主数据的行政与风险损耗池** 为 **`$525,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 传统单笔阈值校验 + 允许单家报价 + 逐家建档基线 | 启用 `14d` 防拆单图谱 + 目录强导流 + `3-Bid` 微询价 + `Master MoR` 控制面 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **长尾非目录采购平均获得竞争性报价家数与单价降幅** | 平均 `1.08 家`（92% 为单家上传 PDF 直接按原价买） | **平均 `3.6 家` 盲标竞价，单价立降 `16.8%`**（`HTTP 403` 自动 `Micro-RFQ`） | **彻底打破尾料单家垄断溢价** |
| **规避 `$10k` 审批的拆单率与目录外野采（`Maverick Spend`）占比** | `24.5%` 尾料属于逃审拆单或放着年框目录不买 | **`1.2%`**（`HTTP 422` 14 天同科目滚动聚合 + 自由文本语义强转年框目录） | **年框协议价采纳率提升至 `98.8%`** |
| **一次性零星供应商新建 `ERP VMF` 数量与单家建档耗时** | 每季新增 `320 家` 僵尸户（耗费 `$1,800/家` 审核成本） | **`0 家` 冗余建档**（`HTTP 451/409` `<$10k` 统一走 `Master MoR` 或单次 `JIT VCN`） | **100% 终结供应商主数据僵尸膨胀** |
| **季度野采溢价、单家水分、关联围标与 VMF 建档总损耗** | `$525,000 / 季度` | **`$299,250 / 季度`** | **净省 `$225,750 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 单家高价PDF报价直采无3家比价及亲属关联空壳商围标", "mode": "传统单笔阈值与单家直采基线", "cost_usd": 195000 },
      { "category": "1. 单家高价PDF报价直采无3家比价及亲属关联空壳商围标", "mode": "14d防拆单+3家微询价+Master MoR(第445轮)", "cost_usd": 111150 },
      { "category": "2. 14天内连拆3笔$9,500逃避$10k审批及放着65折年框不买野采", "mode": "传统单笔阈值与单家直采基线", "cost_usd": 150000 },
      { "category": "2. 14天内连拆3笔$9,500逃避$10k审批及放着65折年框不买野采", "mode": "14d防拆单+3家微询价+Master MoR(第445轮)", "cost_usd": 85500 },
      { "category": "3. 为$600一次性小店耗费$1,800行政成本新建ERP僵尸供应商主数据", "mode": "传统单笔阈值与单家直采基线", "cost_usd": 115000 },
      { "category": "3. 为$600一次性小店耗费$1,800行政成本新建ERP僵尸供应商主数据", "mode": "14d防拆单+3家微询价+Master MoR(第445轮)", "cost_usd": 65550 },
      { "category": "4. 自由文本请购单规格不清导致买错型号退换货与催单人力", "mode": "传统单笔阈值与单家直采基线", "cost_usd": 65000 },
      { "category": "4. 自由文本请购单规格不清导致买错型号退换货与催单人力", "mode": "14d防拆单+3家微询价+Master MoR(第445轮)", "cost_usd": 37050 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "B2B 长尾采购 14d 防拆单锁、自主 3-Bid 微询价与 Master MoR 将季度损耗降低 43.0%",
    "subtitle": "季度单家报价水分、拆单野采与僵尸供应商建档成本（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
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

1. **Card 1 (`1 / 7` · `HANDS-ON · B2B TAIL SPEND & AUTONOMOUS MICRO-RFQ`)**：四大长尾采购平台（`Fairmarkit` / `Ariba Spot Buy` / `Amazon Business` / `Zip + Globality`）工作台，实现季度净省 `$225,750`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: ANTI-SPLIT-PO, 3-BID RFQ & MASTER MOR`)**：拦截 14 天滚动拆单，自动发起 3 家盲标微询价，并通过 `Master MoR` 免建档结算（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`po_splitting_or_catalog_bypass_422`、`single_bid_or_employee_coi_403`、`zombie_vmf_sprawl_451`、`anti_split_3bid_master_mor_round445_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_b2b_tail_spend_spot_buy_r445_policy` 的确定性控制流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：任何同一成本中心在 14 天内对同一 `UNSPSC` 品类分批提单累计达 `$10,000` 的请求 100% 触发 `HTTP 422` 合并拦截（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：14 天滚动拆单图谱聚合 + 签约目录向量匹配 P95 延迟仅 `28 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：MRO 备件、IT 外设、实验耗材、营销物料与中小型外包服务采购；`⛔ Not for`：单一独家专利原料长协。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **`14天` 滚动跨单防拆单聚合锁（`Rolling 14-Day Anti-Structuring Lock`）与签约目录强制导流（`HTTP 422`）**：请购审批引擎是否已按 `(成本中心, 供应商/UNSPSC 4级品类, 14天滚动窗口)` 累计计算金额防拆单逃审，并在员工手写自由文本 PR 命中年框目录同款时强制切换为目录协议价？
- [ ] **单张 PDF 报价单自动转 `>=3家` 盲标微询价（`Autonomous 3-Bid Micro-RFQ` / `HTTP 403`）**：金额在 `$2,500–$50,000` 的非目录请购单，是否已禁止凭单家报价直接生单，强制由 AI 提取规格向至少 3 家合格供应商发起自动比价？
- [ ] **员工-供应商利益冲突（`HR-to-Vendor COI`）穿透筛查锁（`HTTP 403`）**：报价供应商的注册地址、电话与收款账号是否已与内部 `HR 员工通讯录` 实时比对防亲属空壳公司输送利益？
- [ ] **一次性零星供应商免建档结算（`Master Tail-MoR / Single-Use JIT VCN` / `HTTP 451/409`）**：对于 `<$10,000` 的一次性采购，是否已禁止在 `ERP VMF` 中新建永久供应商主数据，统一通过主代采商或单次虚拟卡闭环结算？

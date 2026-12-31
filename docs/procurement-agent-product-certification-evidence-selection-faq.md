# 采购 Agent：EPEAT 等级或 ENERGY STAR 品牌宣传，不等于获准可采购 SKU

[English](procurement-agent-product-certification-evidence-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/study.html) · [SVG](../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未合格供应商、认证产品、建 RFQ/PO 或付款；未独立核任何可购买型号或环境/成本节省。

## 1. 执行选型结论

**业务场景**：员工要求 Agent 按公司可持续采购政策筛办公笔记本，再向获准供应商询价。需要串政策、官方产品证据和真实商户配置，不拿品牌 logo 替代资格。

- **EPEAT Registry** 区分品类、使用国家、tier，active 是当前满足标准；过渡期 **1.0/2.0 并存**，Gold 本身不能证明版本。[1][2]
- 实读一项 **archived notebook record** 有非 ENERGY STAR 配置例外，并注明 unique identifiers 可能未列全；仅相似家族名或缺一个 UPC 都不够断言。[3]
- **ENERGY STAR** 标识前需 product model 认证；certified/currently available 与生产配置变化重要，参与品牌不等于每台均获证。[4][5]

把 registry 当互补证据，供应商 catalog/quote 管真实可购配置与商业条款，原采购系统管批准和下单。

**有日期资格**：GEC **2025-12-10** 公告给出 2.0 过渡；当前 Finder 说 1.0 持续显示至 **2027-07-01**；官方 computer partner page 指向 **ENERGY STAR Computers v9.0**。[2][4][6] 未建立 1 月 1 日新标准、实时 SKU 库存或型号性能 benchmark。

## 2. 业务与架构师问答

### Q1：Agent 要求 EPEAT Gold，然后按最低价排序就行？

先读公司要求：品类、使用国家、最低 tier、接受版本、当前/历史注册如何处理；Agent 不得重写政策。[1][2]

过渡期 tier 和 criteria version 是不同字段，不把 1.0 Gold 与 2.0 Gold 归一，也不编造跨版本/等级通用优劣次序。反之，官方仍处过渡时，不能到 1 月 1 日就说所有 1.0 无效。[2][6]

Registry 声明每日更新，不是供应商实时库存，也不是撤证传播 SLA；记录来源/检索日，并按真实采购决策重核所需证据。[2]

### Q2：Model family 相同，能证明商户配置已获证吗？

不能。实读 archived notebook 有配置例外，明确并非所有 unique identifiers 均列在页内。[3] 模糊家族名仅为候选，缺某 UPC 需权威澄清而非模型否决。

此 archived 记录**仅说明证据结构**，不是当前采购推荐。历史库存能否接受由公司政策和实际产品证据决定，不将 archived 改称 active。

ENERGY STAR 指南要求先认证再宣传、准确 availability、相关 model 改动通知 certification body；computer partner page 指向现行规范和认可认证过程。[4][5] 厂商参与、营销页、merchant catalog 各有用途。

保留实际 model/configuration ID、官方覆盖、国家/市场与 supplier SKU 映射；不明就 `unknown`，请求可核证据，不让 Agent 自己发证。

### Q3：官方证据如何接到实际购买？

员工身份决定公司 policy/budget/approved supplier；研究工具只读获准公开证据，不持 supplier onboarding 或 spending mandate。

Agent 提议 shortlist，标版本/状态和未决匹配；供应商报价确定真实配置、价格、币种、warranty/service、库存、交付。认证不证明这些商业事实。

必要 human/finance approval 后，由原采购流程 create/release RFQ/PO，再分别读 supplier acknowledgment、交付配置和 invoice。家族认证不允许缺货时擅换 SKU。

EPEAT 将公开 online Registry 描述为 free，厂商 participation 另有费用；未核 commercial automation/API rights 或统一数据价。[1] 能读网页不等于含 enterprise connector，更非零成本采购流程。

## 3. 决策与采购架构

```mermaid
flowchart TD
    A[Agent 被要求合政策办公电脑] --> B[公司 policy country version tier budget]
    B --> C[真实型号覆盖的官方 registry 证据]
    C --> D{范围状态配置已明确}
    D -->|否| E[保留 unknown，获权威澄清]
    D -->|是| F[映射 supplier SKU 并取得真实 quote]
    F --> G[核配置价格库存服务交付]
    G --> H[买方和采购批准]
    H --> I[Native RFQ/PO 与供应商 acknowledgment]
    I --> J[交付配置 invoice funds 分别核验]
```

```mermaid
flowchart LR
    U[员工需求] --> A[采购研究 Agent]
    A --> C[控制面<br/>Company Policy Country Budget Approved supplier]
    C --> E[EPEAT Registry<br/>Version Tier Status Model/country coverage]
    C --> S[ENERGY STAR evidence<br/>Model certification/configuration]
    E --> M[建议 product-supplier mapping]
    S --> M
    M --> Q[Supplier catalog/commercial quote]
    Q --> H[获准采购审批]
    H --> O[采购数据面<br/>RFQ PO Supplier acknowledgment]
    O --> R[Receipt Configuration Invoice Payment]
```

```mermaid
sequenceDiagram
    participant U as 员工
    participant A as 采购 Agent
    participant R as 官方证据
    participant S as 获准供应商
    participant P as Purchasing owner
    U->>A: 按公司政策找电脑
    A->>R: 读 model version status coverage
    R-->>A: 证据或未决配置
    A->>S: 按准确候选范围询价
    S-->>A: 配置价格交付服务
    A->>P: Shortlist 证据缺口和商业建议
    P-->>A: 批准准确购买或澄清
    P->>S: 获准 native RFQ/PO
    S-->>P: 真实确认及交付配置
    A-->>U: 证据核验结果，不冒充认证付款
```

## 4. 证据与平台选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| EPEAT official Registry | Policy version/tier/country | 过渡、archive、配置例外 | GEC 产品注册，非库存/订单系统 | Registry free；automation rights/fee 未核；匹配刷新 |
| ENERGY STAR model evidence | 节能型号认证 | 品牌参与不同于 certified units/availability | 官方 specification/certification/Finder | Data terms 未核；型号覆盖审核 |
| 获准 supplier PIM/catalog/quote | 实际可购配置和商业条件 | 供应商描述不是独立认证 | Approved supplier、SKU/quote/service | 目录集成、报价、保修/交付、例外 |
| Agent 加 native procurement adapter | 有证据 shortlist 到获准购买 | 团队负责政策、未决映射、变更重批 | 建议架构，非已验证 registry-ERP 打包 connector | 模型、映射证据、审批、回执 |

这些是互补层，不是可互换 ecolabel 或 checkout provider。未核验通用 `official_list_price`、采购节省或能源成本预测。

## 5. 指标计划与可视化学习

计划案例：同 tier 不同 EPEAT version、active/archive、排除配置、ID 未列全、品牌但无 model 证据、supplier 替 SKU、country mismatch、价格/库存未知。

| 指标 | 值 | 证据类型 |
|---|---|---|
| Model/configuration/version 证据映射正确性 | `null` | `not_measured` |
| 获准购买、替代、P95 | `null` | `not_measured` |
| 通用 registry automation/采购费 | 未核验 | 不是 `official_list_price` |
| Policy/quote 案例与预算 | 架构示意 | `synthetic` |

`C_sourcing = 模型研究 + 官方证据映射 + supplier quote + 批准 + 交付配置/invoice 对账`。一般 ecolabel 环境估计不是本买方实测节省。

[交互 H5](../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/study.html) · [SVG](../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/index.html)。

## 6. 商业上线检查表

- [ ] 绑定员工/公司 policy、budget、approved supplier。
- [ ] 明确 category/country/tier/accepted version。
- [ ] 保留 1.0/2.0 过渡和真实 status。
- [ ] 不将 archived 示例当当前 qualified。
- [ ] 核真实 configuration 与官方 ID coverage。
- [ ] 缺 ID 保留未决，不自动否决。
- [ ] 品牌参与不同于 product certification。
- [ ] 核 data/automation terms，不假设免费 API。
- [ ] 获取真实 SKU/价格/库存/service/delivery。
- [ ] Registry 匹配不允许未批 supplier/substitution。
- [ ] 原系统批准实际 RFQ/PO 范围。
- [ ] 确认、交付配置、票、资金分别回读。

### 官方证据

1. [EPEAT program、active、country 和 participation](https://www.epeat.net/about-epeat)
2. [EPEAT Finder 版本过渡/每日更新声明](https://www.epeat.net/product-finder)
3. [有配置和 ID 提示的 archived notebook](https://www.epeat.net/product-details/75fe3d85a87b489c94dad0669f6bdb50)
4. [ENERGY STAR computer v9.0 和认证过程](https://www.energystar.gov/products/computers/partners)
5. [ENERGY STAR model labeling、availability/changes](https://www.energystar.gov/partner-resources/products_partner_resources/brand-owner/associating-label-products)
6. [GEC 2025-12-10 EPEAT 2.0 过渡公告](https://globalelectronicscouncil.org/de/news/gec-launches-epeat-2-0-2/)

AI 辅助综合，动态 Finder 未被当作单型号当前库存证明；未独立执行推荐、认证、环境 benchmark 或采购交易。

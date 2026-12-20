# 企业报价转订单：价格权威与 CRM–ERP Saga 选型 FAQ

**语言**：中文 | [English](enterprise-approved-quote-to-order-saga-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 8  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/quote-order/index.html)  
**证据**：官方资料 + `synthetic` 企业销售案例；订单转化、费用与生产时延 `not_measured`。

## ① 📌 核心选型结论速览

**客户批准的是一份完整商业报价，不是 CRM 的“赢单”标签。** Agent 把报价转为 ERP 订单之前，必须核验价格权威、主体、币种、税费、交付和付款条件。

- **Dynamics 365 Sales + Supply Chain Management**：优先利用已有 dual-write 与报价 ownership 配置，明确是否启用 SCM price master。[S1][S2]
- **既有 Salesforce CPQ + ERP**：保留 primary quote 和订单生命周期，适配 ERP 最终价格与履约；不要把 CPQ Draft/Activated 当作收款成功。[S3]
- **SAP 体系**：区分 sales order simulation、正式订单和后续单据。模拟返回报价、可用性或信用检查，不代表已创建订单。[S4]
- **跨 CRM/ERP**：Copilot Studio 做员工入口，专业代码服务持有操作账本、批准版本与补偿；模型没有直接绕开报价权威的订单权限。

**能力追踪**：本轮核验 Dynamics 官方文档（更新 2026-09-01）中的 quotation origin、ownership 与可选 SCM price-master 机制。不同系统的 Status 字段可有不同含义；不能凭同名字段进行映射。[S2] 未确认当日新发布，不把既有能力包装成热点或实测收益。

## ② 🎯 业务方与架构师 Q&A

### Q1：为什么不能让 CRM 和 ERP 各算一次价格，再取较低值？

定价包含合同折扣、数量阶梯、税费、运费与服务条件。两种算法可能不等价，低值也可能违反合同或毛利政策。指定一个最终价格权威，再由其他系统展示和同步。

Dynamics 的改进方案可让 SCM 成为 price master，Sales 不再独立做相关价格计算；该方案需要按版本与配置启用。[S1] 旧方案的折扣和舍入映射也有具体规则，不能用模型“修复”差额。最终报价、客户确认与订单金额的差异由政策审查，不是自动取最小数。

### Q2：报价已批准，为什么订单激活前还要复核？

批准之后可能发生税费、配送、信用、商品资格或价格版本变化。保存客户接受的报价版本及商业条件，ERP 回读结果若实质改变，须按企业政策重新确认或交人工。

Salesforce CPQ 官方指南说明订单来源为 primary quote；订单初始为 Draft，Activated 会锁定字段，并有价格计算完成的前置要求。[S3] 这些不是“买家已经付款”的状态。Dynamics 报价 ownership 还控制哪个系统可以推进生命周期；Origin 是来源，不是当前动作权限。[S2]

### Q3：ERP 创建订单超时，应该重建还是撤销 CRM 赢单？

两者都不能作为默认动作。先凭外部业务关联键、原操作 ID 与 ERP 订单查询回读。只在确认不存在且同一操作可安全重试时再执行；不为未知结果生成新购买意图。

补偿取决于阶段：Draft 可能可改；已激活、已履约或已开票需按正式变更/取消流程处理。预付款与账期订单的资金路径也不同。CRM、ERP 与 PSP 的成功和失败分别保留，不能用一个“全部成功”布尔值掩盖部分完成。

## ③ 🧭 可视化图解

决策树先识别价格与订单生命周期权威。

```mermaid
flowchart TD
    A["批准报价转订单"] --> B{"已有 CRM–ERP 原生集成?"}
    B -->|Dynamics 双系统| C["核验 ownership 与 SCM price master"]
    B -->|Salesforce / SAP| D["核验 CPQ / ERP 权威与映射"]
    B -->|无| E["专业代码操作账本 + API 适配"]
    C --> F["ERP 最终商业条件复核"]
    D --> F
    E --> F
    F --> G{"仍符合批准版本?"}
    G -->|否| H["重新确认或人工处理"]
    G -->|是| I["幂等建单与回读"]
```

架构图中，模拟与正式订单使用不同证据。

```mermaid
flowchart LR
    C["CRM 报价与客户接受"] --> A["Agent 结构化转换提案"]
    A --> Q["ERP 价格/资格模拟"]
    Q --> P["批准版本与商业条件门禁"]
    P --> S["持久化订单 Saga"]
    S --> O["ERP 正式订单"]
    S --> F["预付款 PSP 或账期应收"]
    O --> R["订单/发票/资金对账"]
    F --> R
    R --> C
```

未知建单结果保留原意图，先回读再决策。

```mermaid
sequenceDiagram
    actor Buyer as 企业客户
    participant CRM
    participant Gate as 转单服务
    participant ERP
    Buyer->>CRM: 接受指定报价版本
    CRM->>Gate: 当前报价与接受证据
    Gate->>ERP: 最终条件与资格复核
    ERP-->>Gate: 价格、币种、税费与付款条件
    alt 商业条件实质改变
        Gate-->>Buyer: 重新确认
    else 条件满足
        Gate->>ERP: 同一操作幂等建单
        alt 响应未知
            Gate->>ERP: 原关联键回读
            Gate-->>CRM: 明确处理中
        else 已确认创建
            Gate-->>CRM: ERP 订单 ID 与真实状态
        end
    end
```

## ④ 📊 平台选型决策矩阵

| 路径 | 适用场景 | 接入成本 | 风控与状态边界 | 生态覆盖 | 费率 / API 成本 |
|---|---|---|---|---|---|
| Dynamics dual-write | 现有 Sales + SCM | 配置、映射、版本与治理 | 明确 ownership；价格权威按启用方案；状态语义独立 | Dynamics 双系统 | 许可证与实施合同，未核验金额 |
| Salesforce CPQ + ERP | 既有 CPQ 销售流程 | ERP 适配与生命周期对齐 | Primary quote、Draft/Activated、计算完成；非付款状态 | 具体 CPQ 部署，不泛指所有 Revenue Cloud 产品 | 合同与集成成本，`not_measured` |
| SAP 原生报价/后续订单 | 既有 SAP 销售与 ERP | 原生集成配置与资格 | Simulate 不保存正式订单；后续订单仍需权限/状态核验 | 具体 SAP 产品与版本 | 许可证、服务及项目合同，未核验 |
| Copilot Studio + 连接器 | 内部销售辅助 | 相对较低；身份与连接器治理 | 只提交受控转换请求，不替代 ERP 价格权威 | 受支持连接器 | 许可 + 流程 + 人工，`not_measured` |
| Foundry + 专业代码 | 异构 CRM/ERP 与复杂补偿 | 较高；账本、部署与运维 | 版本批准、幂等回读、阶段化补偿 | 定制 API / ERP / PSP | 模型 + 工具 + 运维，`not_measured` |

这里比较的是系统组合与责任边界，不是宣称任一集成自动提供跨系统 ACID 或所有支付能力。

## ⑤ 🧪 转化、成本与 7-Card

```text
报价转有效订单率 = 符合接受条件且已确认的 ERP 订单 / 合格已接受报价
单订单完整服务成本 = 全部转换服务成本 / 有效订单
转换服务成本 = 模型 + 连接器/API + 人工复核 + 运维 + 异常补偿
报价、发票、收款分别测量；不能把 CRM 赢单数当作付款数
缺少完整记录或分母：not_measured，不默认成 0
```

预注册按报价或客户账户分组，固定价格政策与产品范围，保留弃单、信用拒绝、超时与人工处理。核验金额差异、重复订单、订单成立及回款，不能只统计“调用 ERP API 成功”。

[七卡报告](../reports/2026-12-20-commerce-selection/quote-order/index.html)保留未测结果，提供价格权威、接受版本与订单终态的计划验收。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 明确报价、价格计算与正式订单的系统权威。
- [ ] 区分 Origin、Ownership 与不同系统的 Status。
- [ ] 客户接受绑定具体版本及完整商业条件。
- [ ] 复核税费、主体、币种、交付与信用条件。
- [ ] 模拟结果不被当作正式订单或库存预留证明。
- [ ] ERP 超时用原关联键回读，不另建交易意图。
- [ ] Draft、激活、履约、开票阶段有不同变更路径。
- [ ] 预付款与账期订单有独立资金/应收流程。
- [ ] CRM 状态不掩盖 ERP/PSP 部分完成。
- [ ] 实验记录失败与人工样本，完整 TCO 不只算 token。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Dynamics：Prospect-to-cash in dual-write](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/fin-ops/data-entities/dual-write-prospect-to-cash)，更新 2026-09-01。
- [S2 Dynamics：Quotation origin and ownership](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/fin-ops/data-entities/add-efficiency-in-quote-to-cash-concept)，更新 2026-09-01。
- [S3 Salesforce：Guidelines for Setting Up CPQ Orders](https://help.salesforce.com/s/articleView?id=sf.cpq_guidelines_create_orders.htm&language=en_US&type=5)，官方索引核验，直接页仅返回 Loading。
- [S4 SAP：Sales Order – Simulate](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/19d48293097f4a2589433856b034dfa5/b64937ce2692427594ee794ad033b8b3.html)，官方索引核验，直接页未取得正文。
- [SAP：Create follow-up sales orders in ERP](https://help.sap.com/docs/sap-cloud-for-customer/solution-guide-for-sap-sales-cloud/create-follow-up-sales-orders-from-sales-quotes-directly-in-erp-system-2dfd8bf89e604031aff6c4c24f3b4f9d)，官方索引核验。

AI 辅助研究；具体许可证、配置、账户权限和生产 API 行为仍需目标环境核验。

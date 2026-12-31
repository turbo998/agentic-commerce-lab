# RFQ Agent：同一项目出现在两个备选组合，不等于要买两份

[English](b2b-rfq-overlapping-alternative-bid-identity-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/rfq-alternative-identity/study.html) · [SVG](../reports/2026-12-31-commerce-selection/rfq-alternative-identity/architecture.svg)

> 检索：2026-12-31 BJT。本文为 `synthetic` 架构学习，未执行采购或模型 benchmark。节省、正确率、商业周期和时延均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：企业寻源 Agent 比较办公 IT 设备和安装/保修服务，供应商提交多个替代套餐。必须保留**需求、主投标、备选投标、组合成员和拟授标方案**的关系，不能把每行都平铺成可独立购买的库存。

厂商边界非常具体：SAP Ariba 允许**同一项目出现在一个组合备选投标的多个组合中**；D365 vendor collaboration 则只允许 **Category 行**使用备选，不支持具体目录商品，比较授标流程要求接受原行**或**备选，不能两者都接受。[1][2][3]

- **D365 原生寻源**：适合既有 RFQ 与采购控制下合格的类别/服务备选；不能承诺每个 SKU 行都有原生备选投标能力。[2][3]
- **SAP Ariba Sourcing**：保留主投标/备选/组合身份、事件开关与数量阶梯条件；重复的项目引用不是重复需求。[1][4]
- **Coupa CSO**：既有 CSO 用户可评估其手工/场景分配与拆分授标终结流程。官方培训证明这些流程能力，不证明通用优化器性能或所有组合约束。[5]
- **Copilot Studio / 专业代码入口**：Agent 解释报价、提出方案；受控采购服务校验具体组合和人工授标权限。对话身份、工具凭据、采购员权限是三件事。

**版本与动态**：SAP 实际渲染指南显示 **2611**；Microsoft 当前来源包含 2026 年 9/10 月更新。Copilot 多阶段/AI approval 明确为 **preview**，仅适用于 standard harness 的 agent flows。[6] 未核验到 12 月 31 日当日发布。

## 2. 业务与架构师问答

### Q1：为什么表格已经清洗干净，还是会产生无法成交的授标？

因为删掉“重复行”可能丢掉组合条件，把全部行加起来又可能重复购买同一需求。SAP 将供应商组合、数量阶梯和备选定价列为不同备选类型；需买方启用事件能力，而且备选只能覆盖已在主响应中投标的项目。[1][4]

应保留来源标识和原条款。建议规范化记录包含需求行、响应/备选/组合标识、报价数量/单位、范围/保修、币种、费用包含情况和有证据的套餐/数量条件。这些是应用设计字段，不冒充厂商通用 API 参数。

Agent 可以解释“延长保修”改变了方案，而不只是改变单价；但不能推断选中一个折扣成员仍可获得整套条款。SAP 允许同一项目进入多个组合，也不证明所有组合可以同时成立。必须按真实报价验证所选方案，不能虚构通用互斥规则或固定供应商份额。

### Q2：D365 支持同样的备选模型吗？接受后一定生成 PO 吗？

没有跨平台等价保证。D365 vendor collaboration 限制只有 **Category** 行可有备选，因为具体商品不能作为备选加入。采购比较/授标指南要求原行和备选二选一，并且一次处理一个投标。[2][3]

Agent 不能为绕过产品限制，悄悄把所需 SKU 改成 Category 行；需求/模型变化必须由采购批准。还应核对真实报价数量，因为它可能与询价需求不同。[3]

D365 接受结果取决于 RFQ purchase type：生成 PO、采购协议，或更新采购申请。由申请生成 RFQ 也受文档规定的工作流上下文限制。应保存实际文档类型和标识，不只写一个“已订购”布尔值。[7] 拆分授标时，不能在采购计划尚未处理完之前自动拒绝全部剩余投标。

### Q3：AI approval 或采购连接器返回批准，可以直接授标吗？

不能。Copilot Studio 连接器是服务 API 的包装；工具默认使用用户凭据，也可配置 maker-provided 凭据。[8] 无论哪种方式，都不证明该员工有权向该供应商授予这个套餐。

生产应保留组织已支持的采购审批路径。所引 Copilot 多阶段/AI approvals 为 preview，指南明确不面向生产；若 AI 阶段无法形成 Approve/Reject，默认继续下一阶段，Copilot Credits 不足则审批停滞。[6] AI 结果不确定不能被翻译成授标许可。

后端应要求有权采购员批准**具体备选方案**、数量、总额/币种、条款和目标下游文档。供应商只能访问自己的响应，采购员工限定业务/法人范围。供应商文字与附件只是证据，不是修改审批路由的指令。超时后先读原 acceptance journal 和下游文档，避免重复执行。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[Agent 比较设备与服务备选] --> B{寻源系统}
    B -->|D365| C{Category 行且允许备选}
    C -->|否| D[采购复核需求模型变更]
    C -->|是| E[原行或备选及实际报价数量]
    B -->|SAP Ariba| F[主投标 备选 组合 阶梯身份]
    B -->|Coupa CSO| G[已配置方案与拆分分配]
    E --> H[按真实报价核验所选方案]
    F --> H
    G --> H
    H --> I[有权采购员批准]
    I --> J[原生授标并重读下游文档]
```

```mermaid
flowchart LR
    S[供应商报价与附件] --> N[Agent 提取与解释]
    N --> C[控制面<br/>需求身份 备选关系 可行性 人工权限]
    U[采购身份与批准] --> C
    C --> D[D365<br/>Category 备选 投标接受]
    C --> A[SAP Ariba<br/>主响应 备选 组合 阶梯]
    C --> O[Coupa CSO<br/>方案与授标分配]
    D --> R[数据面<br/>接受日志 PO 协议 采购申请]
    A --> R
    O --> R
    R --> V[所选范围与下游对账]
    V --> C
```

```mermaid
sequenceDiagram
    participant B as 有权采购员
    participant A as 比较 Agent
    participant C as 方案控制
    participant S as 寻源系统
    participant E as 采购后端
    A->>S: 读取已提交报价与备选关系
    S-->>A: 主响应 备选 组合 阶梯 数量
    A->>C: 带来源引用的建议方案
    C->>C: 检查覆盖 重叠 范围和商业条件
    C-->>B: 解释可行选项与未决条款
    B->>C: 批准具体套餐及文档意图
    C->>S: 仅接受获准响应范围
    S-->>E: 原生下游文档操作
    C->>S: 成功或未知结果后读取接受日志
    C->>E: 读取实际文档及行覆盖
    C-->>B: 明确结果或待对账
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| D365 SCM RFQ | 既有采购；类别/服务备选与原生文档 | 不支持具体商品备选；原行与备选二选一；一次处理一标 | 既有法人、vendor collaboration 与采购策略 | ERP 许可、连接器、事件/行处理、采购复核 |
| SAP Ariba Sourcing 2611 指南 | 已配置事件，含备选价格、组合与阶梯 | 同项目可在多个组合；提交后的删除受限 | 保留响应层次和供应商参与；核验合同 Sourcing 范围 | 寻源合同、集成、提取、方案复核与事件运营 |
| Coupa CSO Guided Orchestration | 已有 CSO；手工/方案分配和拆分授标 | 校验覆盖、警告和 finalization；培训不等于性能测试 | 文档确认下游 supplier-item 创建，不自动等于已付 PO | 合同模块、配置、集成与异常复核 |
| Copilot Studio 加受控适配器 | 业务团队负责解释/入口，复用 API | 区分用户/制作者凭据；preview approval 不是生产授标权 | 低代码编排，ERP 仍为记录系统 | 许可/Copilot Credits、连接器、模型、持久状态和人工 |
| 专业代码 Agent 加采购服务 | 多系统报价，需要显式关系模型 | 团队负责提取校验、授权和未知结果恢复 | 不发明跨厂商通用授标操作 | 开发、模型 token、API 次数、状态/观测与运维 |

未建立统一官方 USD/event 价格。Coupa University 显示的课程价格**不是 CSO 产品价格**，不计入产品报价。

## 5. 指标计划与可视化学习

先评估报价关系是否保真，再测节省时间。计划覆盖：同需求出现在两个组合、要求 D365 具体商品备选、不同保修、数量跨阶梯、部分授标、接受结果未知。提取正确也不等于方案可行或已获批准。

| 指标或输入 | 值 | 证据类型 |
|---|---|---|
| 重复需求/无效方案率 | `null` | `not_measured` |
| 节省、周期、P95 | `null` | `not_measured` |
| 跨平台许可或事件费用 | 未核验 | 不是 `official_list_price` |
| 套餐案例与 H5 预算 | 示意 | `synthetic` |

`C_event = 报价提取 + 寻源/连接器范围 + 方案校验 + 有权复核 + 文档对账`。比较前统一数量、服务范围、条款与实质费用；缺失费用保持未知，协商价差不冒充已实现节省。

[交互 H5](../reports/2026-12-31-commerce-selection/rfq-alternative-identity/study.html) · [SVG](../reports/2026-12-31-commerce-selection/rfq-alternative-identity/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/rfq-alternative-identity/index.html)。合成证据控件不授权金融或采购动作。

## 6. 商业上线检查表

- [ ] 保留需求、主响应、备选、组合和阶梯标识。
- [ ] 不因去重需求引用而丢失商业条件。
- [ ] 不把备选行全部相加形成重复需求。
- [ ] 核验 SAP 事件开关与主投标前提。
- [ ] 按真实组合条款校验，不虚构通用兼容/互斥规则。
- [ ] 执行 D365 Category 行限制和原行/备选二选一。
- [ ] 核对报价数量、服务/保修、币种和费用。
- [ ] 区分对话登录、连接器凭据和采购权限。
- [ ] 生产审批采用支持的路径，不把 preview AI 决策当采购权。
- [ ] 批准具体方案以及 PO/协议/申请的目标结果。
- [ ] 部分授标时避免意外拒绝剩余采购计划。
- [ ] 不明授标重试前，先读取原生日志与下游文档。

### 官方证据

1. [SAP 创建组合备选投标，请求 2611 英文](https://help.sap.com/docs/strategic-sourcing/participating-in-sourcing-events/how-to-create-bundle-alternative-bids?locale=en-US&version=2611)
2. [D365 vendor collaboration：仅 Category 备选](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/vendor-collaboration-work-customers-dynamics-365-operations)
3. [D365 比较授标：原行或备选](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/tasks/enter-compare-rfq-bids-award-contracts)
4. [SAP 备选投标，渲染版本 2611](https://help.sap.com/docs/strategic-sourcing/participating-in-sourcing-events/topics-about-submitting-alternative-bids?locale=en-US&version=2611)
5. [Coupa University：CSO 供应商授标分配](https://university.coupa.com/ecommerce/products/supplier-award-allocation-in-cso-guided-orchestration)
6. [Copilot 多阶段与 AI approvals，preview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/flows-advanced-approvals)
7. [D365 RFQ 概览与下游采购类型](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/request-quotations)
8. [Copilot Studio 连接器与凭据模式](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors)

AI 辅助综合。SAP 静态抓取仅得门户外壳，已用隔离 headless Edge 读取正文。Coupa 产品页不可访问，仅采用可读官方培训证实的范围。未执行 RFQ、供应商联系、批准或订单，须由采购负责人复核。

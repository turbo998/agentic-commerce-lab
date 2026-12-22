# 企业非目录采购 Agent：描述写全了、申请批了，就能自动向新供应商下单吗？

**语言**：中文 | [English](enterprise-noncatalog-request-category-supplier-po-selection-faq.en.md)

**研究班次**：2026-12-22 · Round 2 · [七卡](../reports/2026-12-22-commerce-selection/noncatalog-buying/index.html)

## ① 📌 核心选型结论速览

**自由文本解决“想买什么”，分类和供应商策略决定“允许怎么买”，原采购系统决定“何时真正发出 PO”。** 把办公用品、软件服务或培训需求补成完整申请，不等于允许 Agent 自行引入供应商、覆盖合同价或动用企业卡。

| 已有企业底座 | 优先方案 | 必须保留 |
|---|---|---|
| Dynamics 365 Supply Chain Management | 原生 category-based 非目录申请与 purchasing policies | Requester 组织策略、RFQ、审批、价格容差、人工/批量 PO 生成 |
| SAP Ariba Guided Buying | 已配置非目录表单；低频商品另核 ad hoc vendor 路径 | 本轮核到的 ad hoc 路径只适用于 goods，不可外推到 services |
| Coupa | Requisitions API 写入受控草稿/提交审批 | 自由描述与 catalog item 语义不同；提交审批不是批准/已订购 |

**证据分级**：D365 两篇官方正文已实读。SAP/Coupa 为官方搜索索引摘录；SAP 正文抓取仅返回应用壳，Coupa 当前正文返回 unsupported-browser、旧址 403。以下相关结论仅限已见摘录，完整租户配置/API 契约上线前须复核，不冒充端到端产品测试。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：D365 申请为 Approved，为什么还没有 PO？Agent 能否补一次建单？

采购申请是内部采购授权文件，PO 才是发给供应商的外部文件。D365 可通过采购分类和产品细节请求非目录项目；审批可按整单或分行路由，整单状态依赖全部行，不可拿一行已审推断整单完成。[S1]

`Approved` 也不意味着后台“漏建单”。PO creation policy 可以将非目录行、特定分类、特定供应商或预付款行留给人工；合并需求和批处理也影响何时生成。启用 **Always allow demand consolidation** 同时选择自动建 PO，会把申请留给人工处理。Agent 应解释原因、提供原申请/行状态，不能另建一份来“绕过卡住”。[S2]

Requester 与 preparer 要分清。代另一实体员工采购时，应采用实际 requester 所属组织的策略。`Category access` 不配置规则时，文档说明用户可添加所有采购分类；不能声称“没配就是默认拒绝”。自动化前应明确授权分类与组织继承，而不是只在提示词里写“不许买”。[S2]

D365 还专门警告：启用预算控制和审批后自动建 PO 时，应配置自动 PO creation batch，避免释放时预算检查反复触发。这里只记录官方配置注意事项，不在真实环境中试验。

### Q2：SAP ad hoc vendor 是不是“Agent 找到任何供应商都能刷卡”？

不是。官方索引摘录将其限定为 Buying 中可用的 ad hoc suppliers，并要求启用 Guided Buying 参数、Buying 相关参数及适用 VCard Manager 配置。不是把任意网页联系方式直接变成已获准企业供应商。[S3][S4]

已见摘录明确：**此 ad hoc 非目录路径只买 goods，不用于 services**；多行请求的所有行须使用 ad hoc vendors；审批人还可在批准前修改供应商和联系人。Guided Buying 一般 supplier selection policies 不适用于这条 ad hoc 路径，因此不能复用普通目录“已筛选供应商”的结论。[S3][S4]

控制面应在提交前标识路径、品类、公司及付款方案。审批后供应商或联系人改变，应核原生审批/订单记录和企业变更政策，不能沿用旧截图或对话中的授权。没有启用这条功能时回到受控人工流程，不让浏览器代刷企业卡补缺。

### Q3：Coupa 直接 POST 描述、单价和 supplier，是否比目录简单？

接入代码可能少，主数据责任并没有消失。官方 API 索引摘录说明 requisition line 可使用 free-form description 或 catalog item；指定 item 时必须存在，同时传 description 并不保留模型描述，而会使用 item 描述。显式 `unit-price` 会覆盖可用的默认 item 价格，不能让模型随手填一个“合理估价”。[S5]

`submit_for_approval` 的语义是创建并**尝试提交审批/buyer action**，不是“批准并下单”。Currency、requested-by 和 supplier 需满足系统 active 状态要求；实际 API 响应、错误和后续原生状态仍须回读。[S5]

因此 Agent 负责需求澄清、单位/数量/预算提案和证据链接；业务服务核实原主数据、价格来源和账户分摊，再写草稿或提交审批。未知提交结果先按原关联 ID 查证，不能无条件重复 POST。

## ③ 🧭 直观可视化图解

**决策树：先用原生采购路径，不因“非目录”取消治理。**

```mermaid
flowchart TD
    A["员工非目录需求"] --> B["识别requester/公司/品类/用途"]
    B --> C{"原底座?"}
    C -->|D365| D["Category + purchasing policies"]
    C -->|SAP Ariba| E{"已启用适用ad hoc goods路径?"}
    E -->|是| F["专用供应商/虚拟卡/审批配置"]
    E -->|否或services| G["其他获准采购流程/人工"]
    C -->|Coupa| H["受控description或item，不任意覆盖单价"]
    D --> I["原生审批和采购处理"]
    F --> I
    G --> I
    H --> I
    I --> J["回读原PO/供应商发送状态，付款另批"]
```

**架构比较：聊天入口是控制平面之上的体验层。**

```mermaid
flowchart LR
    Employee["员工需求/获准代办身份"] --> Agent["澄清规格、数量、单位和用途"]
    Agent --> Draft["结构化采购提案，不含扣款指令"]
    Policy["组织/分类/供应商/预算/价格权威"] --> Gate["确定性校验与路径选择"]
    Draft --> Gate
    Gate --> D["D365 category requisition"]
    Gate --> S["SAP获准非目录流程"]
    Gate --> C["Coupa requisition"]
    D --> Native["原生审批/采购员/RFQ"]
    S --> Native
    C --> Native
    Native --> PO["原PO生成/发布/发送结果"]
    PO --> Pay["获准支付/收货/发票流程"]
    PO --> Audit["requester与代办、版本、行和PO关联"]
```

**授权与下单时序：已批准但待人工，不再造一张订单。**

```mermaid
sequenceDiagram
    participant User as 员工
    participant Agent
    participant Gate as 策略服务
    participant ERP as 原采购平台
    participant Buyer as 采购员/审批人
    User->>Agent: 非目录需求及预算提案
    Agent->>Gate: requester/公司/分类/供应商候选/价格证据
    Gate->>ERP: 校验原主数据、权限与政策
    ERP-->>Gate: 可用路径和缺失字段
    Gate->>ERP: 受控草稿/获准提交
    ERP->>Buyer: 原审批或采购处理
    Buyer-->>ERP: 原生批准/RFQ/人工释放
    Agent->>ERP: 查询原申请行及关联PO
    alt 已批但待人工/合并/预算处理
        ERP-->>Agent: 返回真实待办与原因，不宣称已下单
    else 原PO已生成
        ERP-->>Agent: 原PO身份与可确认状态
        Agent-->>User: 说明已生成与待发送/履约边界
    end
```

## ④ 📊 多平台横向选型矩阵

| 路径 | 适用/生态 | 接入成本 | 风控与适用边界 | 费用/API 成本 |
|---|---|---|---|---|
| D365 category requisition | 已有 SCM、组织采购与预算体系 | 分类/组织/工作流/RFQ/价格与 PO policy 梳理 | 代办不改变 requester 策略；approved 与 PO generation 分开；默认分类访问需明确配置 | 许可、集成、批处理和采购员运营；本轮无核准价目，`not_measured` |
| SAP Guided Buying 普通非目录 | 已有 Ariba、表单化需求接入 | 表单、主数据、审批与原生流程 | 不将 ad hoc 特例外推到所有非目录功能 | 合同/租户配置未核，`not_measured` |
| SAP ad hoc goods 路径 | 已配置的低频商品采购/适用虚拟卡流程 | 特定参数/角色/供应商导入与联系人 | Goods-only；普通 supplier selection policy 不适用；不是任意新供应商免审 | 商业/发卡费用未核，不能把“虚拟卡”当免费 |
| Coupa Requisitions API | 已有 Coupa 采购、需要结构化接单入口 | Active 主数据/核价/分摊/审批结果回读 | 显式 unit-price 可覆盖默认价；submit 不代表批准或 ordered | 平台/集成/人工 exception TCO 未测 |

已有 ERP 治理能承接时，优先保留其业务权威；不要仅为一个自然语言入口整体迁移采购平台。跨平台工作流的价值在统一员工体验和证据，不是复制一套假审批账本。

## ⑤ 🧪 效率/成本测算与 7-Card

```text
计划验收：代另一实体员工采购 / 未配置category access / 单位不明
        /自由文本服务误走goods-only / 显式估价覆盖合同价
        /一行审批完成 / approved待人工 / 预算批处理 / 提交超时
有效自动化率 = 无人工修正且合规完成的实际PO数 / 适用并受理需求数
避免重复PO率需真实基线；不能用API请求成功率替代
TCO = 平台许可 + 主数据/政策配置 + Agent/API
    + 采购员exception工时 + 审计/对账 + 运营维护
actual_cost = null; approval_to_po_latency = null; duplicate_po_rate = null
measurement_status = not_measured
```

`official_list_price`、企业议价和合成预算必须分开；本轮未核实跨平台同范围价目，不提供虚构“每单成本”或采购节省率。[七卡](../reports/2026-12-22-commerce-selection/noncatalog-buying/index.html)为计划验收和准备度，不是真实 ERP/API benchmark。

**当前能力追踪**：核实非目录路径的原生政策与 API 语义；未将文档更新、索引抓取时间或页面壳当作新功能首发证据。

## ⑥ 🛠️ 商业上线风控与架构评审 Checklist

- [ ] Requester、preparer、legal entity 与 operating unit 分别核实。
- [ ] 分类访问、组织继承与默认行为显式配置。
- [ ] 数量、单位、用途、预算与会计分摊有权威来源。
- [ ] 供应商候选不自动成为主数据中的获准供应商。
- [ ] 非目录估价与合同/catalog 价格区分，显式覆盖须获准。
- [ ] SAP ad hoc goods-only 和多行限制按租户复核。
- [ ] SAP 普通 supplier-selection policy 的特例缺口被覆盖。
- [ ] 原平台审批、采购员处理与 RFQ 状态分别展示。
- [ ] D365 approved、manual release、batch 与 demand consolidation 分开。
- [ ] D365 预算控制/自动建单按官方批处理注意事项审查。
- [ ] API 提交结果未知先查证原请求，不重复 POST 造单。
- [ ] PO 生成、发送给供应商、供应商确认与付款分别记录。
- [ ] 供应商/联系人变更遵循原生审批和企业变更政策。
- [ ] SAP/Coupa 完整正文、版本、功能启用及响应契约上线前复核。
- [ ] 全部生产 API、企业卡和真实订单操作另行批准。

**官方来源，访问于 2026-12-22 BJT**

- [S1 D365：Purchase requisitions overview，正文已读](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-requisitions-overview)
- [S2 D365：Purchasing policies，正文已读](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-policies)
- [S3 SAP：Requesting a non-catalog item with an ad hoc vendor，官方索引摘录](https://help.sap.com/docs/buying-invoicing/guided-buying-finding-items-and-making-purchases/requesting-non-catalog-item-using-ad-hoc-vendor)
- [S4 SAP：Configuring ad hoc vendors，官方索引摘录](https://help.sap.com/docs/buying-invoicing/guided-buying-administration/configuring-support-for-ad-hoc-vendors-on-non-catalog-requests)
- [S5 Coupa：Requisitions API，官方索引摘录](https://docs.coupa.com/en/developer-documentation/the-coupa-core-api/resources/transactional-resources/requisitions-api-requisitions)

原创合成架构，无真实供应商/员工/订单或付款数据；非厂商认证、法律或采购合规保证。

# 零售退货 Agent：应用获准读数据、看见订单与顾客同意，不是同一种权限

[English](retail-return-agent-buyer-scope-minimal-data-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/return-buyer-data-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/return-buyer-data-scope/architecture.svg)

> 检索：2026-12-31 BJT。仅 `synthetic` 架构学习，未访问/执行顾客记录、消息、退货或退款。商业结果和时延均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：顾客可能从社交私信或 guest lookup 找到 AI Agent，要求退原订单中的一件商品。Agent 需要足够信息确认有权订单与合格行，不是自动导出顾客完整地址、支付细节、历史与风控档案。

关键厂商边界：Shopify `returnCalculate` 对登录顾客无权访问的订单，可以**返回 null 而没有 errors**；`orderRequestReturn` 成功只建立 **REQUESTED** 退货，等待商户批准或拒绝，不是已批准退款。[1][2][3]

- **Shopify Customer Account API**：采用已认证顾客上下文、获准数据访问、准确 scopes 与原订单行资格，是面向顾客申请的原生边界。[1][4][5]
- **D365 Commerce**：Guest order lookup 可单独配置且无需登录；个人信息显示默认 **Never**。查询可见性不证明退货/退款身份与权限。[6]
- **Gorgias 加 Shopify**：社交渠道身份确认与动作确认是两个检查点；尊重渠道/商店集成边界，不在渠道之间搬运完整客户档案。[7][8]

**有日期的动态**：Shopify **2026-11-10** 公告增加按市场配置自助退货/取消，并警告没有规则却启用退货，会允许无限时申请。[9] Gorgias 社交指南**更新于 12 月 22 日**、动作指南**更新于 12 月 7 日**，这是文档更新，不冒充功能上线日。未核验到 12 月 31 日当日发布。

## 2. 业务与架构师问答

### Q1：应用已获 protected-data 审批，不是已经验证顾客了吗？

不是。Shopify protected-data access 管的是**应用**可以处理什么。Public app 需要文档规定的审核；custom app 有不同申请路径，部分从店铺管理后台创建的应用还有套餐条件。订单本身就是 protected customer data，即使删去姓名/email 也一样。[5]

Customer Account 认证教程另外要求顾客登录、customer access token，并为该集成申请姓名/email 的 Level 2 访问。[4] 不能声称“提示词不含个人字段”就免除平台访问要求；应把必要身份数据留在受控后端，只给模型最小商业上下文。

Scopes 又是另一层：`customer_read_orders` 用于资格与计算，`orderRequestReturn` 需要 `customer_write_customers`。[1][2][3] 安装应用、手填邮箱、知道订单 ID、已连接工具，都不能互相代替顾客已认证的订单访问。

应明确处理 null 与 errors。官方文档列明另一顾客订单计算可为 null/无 errors；受保护字段删减也可能伴随 HTTP 200 与 GraphQL errors。[3][5] 不能解释成零退款、“没有欺诈”，或获准跨全部租户搜索此人。

### Q2：退货 Agent 真正应该读什么？什么时候转人工？

在已核验商店/顾客/订单范围内，读取已履约且可退行标识、剩余可退数量、支持的原因，以及顾客可见计算金额/费用。指南说明，当下单时存在退货规则，资格遵循该时点规则；不能拿今天的通用 FAQ 或顾客使用的语言替代原订单规则。[1]

可退与不可退行列表分别分页。保留原行、数量与原因，遇到跨单缓存 ID 或数量过期，应拒绝/刷新而不是让模型猜着修正。[1][2] Presentment 与 shop 币种用途不同；展示正确顾客币种，并标为预览，不是已到账现金。

模型通常只需受限引用、所选商品/数量、原因、资格状态与允许下一步；解释资格不需要完整收货地址、卡尾号、全部购买历史或原始证件。额外身份/风控调查，应进入独立获准的商户流程，指定人工责任人与最小证据范围。

D365 guest lookup 正体现这种分离：订单状态可见时，仍可隐藏个人资料；文档称 **Never** 为最安全显示选项。[6] 不应为对话方便降低该设置，更不能从只读查询推导退货权。

### Q3：顾客在 Instagram 说“同意”，可以执行订单动作吗？

单凭这句话不行。Gorgias 社交指南先确认订单相关顾客身份：已关联社交账号可识别，否则通过一次性 email/SMS 验证码关联客户档案；失败转团队。关联成功后用于未来会话，不是每条消息都重新验证。[7]

另一个 **Shopper must validate before action runs** 控件用于同意具体动作。文档规定的不可逆动作默认开启，但可确认风险后关闭，动作条件也可配置。[8] 所以“Gorgias 所有动作永远逐次确认”和“说 yes 就完成身份验证”都不准确。

一个 Instagram/Messenger integration 同时只能由 AI Agent 监控**一家店**；Chat 专用 Order Management/Flows 不能直接用于社交渠道。[7] 应确认实际渠道、订阅与连接店铺，不保证门户能力平移。

Shopify 请求成功后，应展示返回 ID 与 **REQUESTED**，说明商户审核待处理；商户批准、收货、发起退款、处理商结算是独立后续证据。结果不明时先对账原请求，不能再发一个申请或擅自补偿。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[顾客申请退原订单商品] --> B{入口路径}
    B -->|Shopify account| C[顾客登录与获准数据 scopes]
    B -->|D365 guest lookup| D[最小化只读可见性]
    B -->|Gorgias social| E[已关联档案或渠道验证]
    D --> F[另建退货权限]
    C --> G[原订单资格与最小数据]
    E --> G
    F --> G
    G --> H{身份范围与动作同意有效}
    H -->|否或不明确| I[获准商户人工复核]
    H -->|是| J[申请退货并报告 REQUESTED]
    J --> K[独立商户审核和退款回执]
```

```mermaid
flowchart LR
    U[顾客渠道] --> A[Agent 解释所选退货]
    A --> C[控制面<br/>商店 顾客 订单范围 最小字段 动作同意]
    C --> S[Shopify Customer Account<br/>资格 计算 申请]
    C --> D[D365 Commerce<br/>Guest lookup 数据显示策略]
    C --> G[Gorgias Shopify<br/>渠道身份 动作控制]
    D --> H[获准商户退货流程]
    G --> H
    S --> H
    H --> R[数据面<br/>退货申请 商户决策 实物 退款]
    R --> V[范围内状态与独立回执]
    V --> A
    C --> X[独立身份或风控复核<br/>模型不接收完整档案]
```

```mermaid
sequenceDiagram
    participant U as 顾客
    participant A as 退货 Agent
    participant C as 范围控制
    participant P as 商业后端
    participant M as 商户审核人
    U->>A: 退选定商品
    A->>C: 最小建议与渠道上下文
    C->>C: 核验商店 顾客 订单与身份路径
    C->>P: 读取当前原订单合格行
    P-->>C: 数量 原因 计算或未知
    C-->>U: 所选范围 费用与申请状态说明
    U->>C: 确认本次申请
    C->>P: 提交获准退货请求
    P-->>C: Return ID REQUESTED 或错误
    C-->>U: 已申请，不是已退款
    M->>P: 独立批准或拒绝流程
    C->>P: 读取后续退货和退款证据
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Shopify Customer Account API 2026-10 | 顾客原生自助；登录、受保护数据与 scopes 配置 | null/无错不是零；请求为 REQUESTED；绑定行/数量 | 商户保留决策/退款权；指南最低 API 2026-01 | 应用/运行/模型、API 集成、退货处理与商户复核 |
| D365 Commerce guest lookup | 既有 Commerce；渠道配置与显示策略 | 可未登录查询；保持最小显示并另建退货控制 | 电商/POS/呼叫中心订单可见性，非通用退款端点 | Commerce/托管、配置、客服与集成 |
| Gorgias AI Agent 加 Shopify social | 已连接 Shopify、AI Agent 订阅与渠道配置 | 身份与动作同意分开；一个社交集成对应一家店 | Instagram 私信/Messenger；Chat 门户能力不自动可用 | Helpdesk/AI Agent 合同、集成、会话运营和升级人工 |
| 自建 Agent 加商户适配器 | 多后端/渠道且需显式范围授权 | 团队负责最小数据、身份异常与未知请求恢复 | 保留各厂商能力，不把广权 merchant token 放提示词 | 模型、适配器/状态/观测、获准数据处理和人工 |

未核验统一每退货平台价。产品/数据资格与商户审核投入需纳入 TCO；少传提示词字段不免除应用访问要求。

## 5. 指标计划与可视化学习

计划案例：订单不可访问返回 null/无错、跨单缓存行、过期数量、字段删减、未验证社交顾客、复用已关联档案、申请已受理但商户待审。不能从一次成功聊天推断退款或风控误报率。

| 指标或输入 | 值 | 证据类型 |
|---|---|---|
| 正确范围申请 / 不必要 PII 暴露 | `null` | `not_measured` |
| 转化、退款成功率、P95 | `null` | `not_measured` |
| 统一 USD/return 单价 | 未核验 | 不是 `official_list_price` |
| 案例与运维预算 | 示意 | `synthetic` |

`C_request = 身份/渠道运营 + 模型/运行 + 商户 API/状态 + 获准复核 + 对账`。逆向物流、库存回收与实际退款，和软件处理成本分别核算。

[交互 H5](../reports/2026-12-31-commerce-selection/return-buyer-data-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/return-buyer-data-scope/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/return-buyer-data-scope/index.html)。任何合成勾选都不验证真人或授权资金。

## 6. 商业上线检查表

- [ ] 分离应用数据审批、API scopes、顾客身份与动作同意。
- [ ] 每次读取/申请绑定正确商店、顾客和原订单。
- [ ] 必要身份数据留受控后端，不进入通用提示词。
- [ ] null/无错与字段删减属于未决访问/数据状态，不补零。
- [ ] 读取当前合格行/数量，两个 connection 独立分页。
- [ ] 使用真实订单规则、市场配置和顾客可见币种。
- [ ] 简单资格解释不披露完整地址/卡信息/历史。
- [ ] 保持 D365 guest lookup 的个人数据最小化。
- [ ] 分别验证 Gorgias 社交身份与动作控制。
- [ ] 核验实际店铺/渠道订阅和门户能力边界。
- [ ] 额外身份/风控调查转有责任人的获准流程。
- [ ] REQUESTED、商户批准、退款到账分开报告。

### 官方证据

1. [Shopify 自助退货指南](https://shopify.dev/docs/apps/build/orders-fulfillment/returns-apps/build-self-serve-returns)
2. [Customer API 2026-10 orderRequestReturn](https://shopify.dev/docs/api/customer/2026-10/mutations/orderRequestReturn)
3. [Customer API 2026-10 returnCalculate](https://shopify.dev/docs/api/customer/2026-10/queries/returnCalculate)
4. [Shopify Customer Account 认证](https://shopify.dev/docs/storefronts/headless/building-with-the-customer-account-api/authenticate-customers)
5. [Shopify protected customer data](https://shopify.dev/docs/apps/launch/protected-customer-data)
6. [D365 Commerce guest lookup 与个人数据显示](https://learn.microsoft.com/en-us/dynamics365/commerce/order-lookup-guest)
7. [Gorgias 社交身份/渠道指南，12 月 22 日更新](https://helpcenter.gorgias.com/en-US/enable-ai-agent-on-instagram-and-facebook-messenger-7355524)
8. [Gorgias 动作条件/确认，12 月 7 日更新](https://helpcenter.gorgias.com/en-US/allow-ai-agent-to-perform-actions-567325)
9. [Shopify 11 月 10 日按市场自助退货公告](https://changelog.shopify.com/posts/configure-self-serve-returns-and-cancellations-for-each-market-you-sell-in)

AI 辅助综合，未真实验证身份或执行商户动作。Shopify 认证教程存在嵌入代码加载失败，本文仅采用可读的文档要求。上线须商户隐私、客服与支付负责人复核。

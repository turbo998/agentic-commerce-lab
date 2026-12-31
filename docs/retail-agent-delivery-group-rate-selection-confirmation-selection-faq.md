# 零售导购 Agent 配送选型：读到运费，不等于选中配送或取得最终扣款批准

[English](retail-agent-delivery-group-rate-selection-confirmation-selection-faq.en.md) · [本班目录](research/2026-12-31-commercial-agent-selection-index.md) · [业务工作台](../reports/2026-12-31-commerce-selection/delivery-group-confirmation/study.html) · [高清SVG](../reports/2026-12-31-commerce-selection/delivery-group-confirmation/architecture.svg)

> 核验：2026-12-31 BJT。场景为 `synthetic`；未调用真实商户购物车、承运商或支付服务，商业效果与接口性能为 `not_measured`。不把架构学习材料冒充模型 benchmark。

## 1. 📌 核心选型结论速览

**业务痛点**：顾客让 Agent 买一套商品，其中一件门店自提、一件配送。Agent 只读第一配送组、把尚未返回的费率当免费，或认为查询承运商报价就已经选好配送。结账回来后它又恢复旧选择，造成地址误用、费用跳变和弃购。

**结论**：商品发现、配送报价、逐组选择、顾客确认、结账支付及订单回执是不同阶段。模型提出商品/履约建议；商户服务持有当前 cart、组与选项关联、费用版本和批准。没有结果不能补零或自动选择“第一个”。

- **Shopify 已有商户**：使用当前 `Cart.deliveryGroups`，逐组读取商品、方式、选项和选择。固定 `2026-10` API 也不能继续假定只有一个 shipping group：12月公告说明所有 Storefront 版本均受 ship+pickup 变化影响。[S1][S2]
- **D365 Commerce**：复用既有商业引擎，以实际 cart line 的 shipping/pickup 配置读取配送选项；全 pickup 与包含 ship-to 行的前提不同。Commerce MCP 仍 preview，不能把工具可用当目标租户已获生产资格。[M1]
- **自建 Agent + 商户 API**：适合跨后台、多渠道的统一体验，但自行负责完整配送组状态、批准失效和结账恢复；不是再建一套由模型估运费的影子商业引擎。

**近期能力雷达**：Shopify 12月2日公告说明从12月7日起逐步向所有版本扩展 pickup groups；当前操作指南另写12月9日。两者日期并不完全一致，本指南不宣称单一精确全量上线日，以目标商店验收为准。[S1][S2] 未核验到12月31日当天新发布。

## 2. 🎯 业务方与架构师 Q&A

### Q1：Catalog 已有配送价，为什么到 cart 还要重新查？

Shopify 12月4日 Catalog 公告说明，每个 physical variant 最多提供两种代表性运费选项；需要 carrier quote 的费率可能不含，商户定制也可能让 Catalog 中的选项在 checkout 被隐藏。`fulfillment` 缺失表示未知，不是免运费；最终价格以 checkout 为准。[S3]

Catalog 用于发现和初步筛选，不能作为全部商品合并后的配送总额。明确记录原商品/规格、目的地上下文、费用单位和读取时点，再进入当前商户 cart。显示预计费用和未知项，而不是编造一个含税包邮承诺。

### Q2：carrier rates 已经返回，为什么 cart 总额没有变？

官方 `@defer` 指南明确：**获取 carrier-calculated rates 不选择 delivery option，也不更新 cart.cost**，需随后调用 `cartSelectedDeliveryOptionsUpdate`。[S4] 首个响应可能只有商品成本而费率尚未返回，不能把初始 subtotal 当含配送的最终批准金额。

选择必须使用当前组 ID 与该组实际选项 handle；处理 `userErrors`、`warnings` 后重新读全组和成本。[S2][S5] mutation 可能改变组与组 ID。`selectedDeliveryOption=null` 就显示未选，不猜标题或按数组位置匹配。

一般未变组可以不传，但官方指南另提醒：两个组共享一行（例如订阅及首送）时，省略组也可能被重算，应传其当前选择以保留。[S2] 这是产品特定语义，不是通用“PATCH 全保持”或“全数组替换”的猜测。

### Q3：顾客从 checkout 返回，能否重放之前选项后继续付款？

先从 Storefront API 重新读取，不用客户端旧缓存覆盖 checkout 的选择。指南要求先检查 GraphQL errors，再解释 null cart；购物车删除可能滞后，不能把“cart 仍在”或“cart 不见”单独当支付证明。[S2]

`CartCost` 是估计成本，可能在 checkout 变化；`totalAmountEstimated` 等标识不等于资金授权。[S6] 目的地、配送范围或金额变化时，应按商户政策更新顾客确认；该批准绑定是本文架构建议，不宣称平台自动替商户实现付款委托。

成功生成 `checkoutUrl` 或 D365 payment link 只是进入支付页面。订单、支付与履约状态分别回读；超时保留同一购物车/结账关联，不因未知结果自动新建第二笔付款。[S7][M1]

## 3. 🧭 端到端架构图解

### 选型决策树

```mermaid
flowchart TD
    A[顾客提出混合自提与配送意图] --> B{商业后台主责}
    B -->|Shopify| C[完整读取deliveryGroups与当前选项]
    B -->|D365 Commerce| D[按cart line读取配送与pickup条件]
    B -->|跨系统| E[专业代码适配商户API]
    C --> F{费率完整且当前选择有效吗}
    D --> F
    E --> F
    F -->|否| G[显示pending并继续核验]
    F -->|是| H[顾客确认当前范围和费用]
    H --> I[商户checkout与独立订单支付回执]
```

### 控制面与数据面

```mermaid
flowchart LR
    U[顾客意图与目的地] --> A[Agent商品发现和履约提案]
    A --> C[控制面<br/>顾客范围 当前cart 逐组选项 费用确认]
    subgraph Shopify[Shopify路径]
        Q[Catalog预计配送] --> G[cart组与carrier rates]
        G --> S[逐组选择与重新读取]
    end
    subgraph Commerce[D365路径]
        D[cart行和地址] --> O[配送选项与pickup配置]
        O --> L[行履约选择与payment link]
    end
    C --> G
    C --> D
    S --> K[受控checkout]
    L --> K
    K --> R[数据面<br/>订单 支付交易 履约事件 对账]
    R --> C
```

### 读取、确认与支付时序

```mermaid
sequenceDiagram
    participant U as 顾客
    participant A as Agent
    participant C as 商户控制服务
    participant M as 商业API
    participant P as Checkout与支付
    U->>A: 商品及ship/pickup诉求
    A->>C: 结构化提案
    C->>M: 当前cart与所有配送组
    M-->>C: 组ID 选项 预计费率或pending
    C-->>U: 分组展示与未确定项
    U->>C: 选择具体方式
    C->>M: 更新当前组选择
    C->>M: 回读组 选项和cost
    C-->>U: 确认当前范围与费用
    U->>P: 进入商户支付页面
    P-->>C: 独立支付和订单证据
    C->>M: checkout返回时重新读取
    C-->>U: 明确结果或待核验状态
```

## 4. 📊 平台/方案决策矩阵

| 路径 | 场景/接入成本 | 授权与可靠性 | 生态责任与局限 | 成本单位/TCO |
|---|---|---|---|---|
| Shopify Storefront + 商户 Agent | 已有 Shopify；需要完整组分页、异步费率与checkout回读 | 组/handle关联；pending不当免费；费用变化重新确认 | Shopify原cart与checkout主责；不能只以Catalog预计价付款 | 计划/应用、模型、商户API、结账和客服成本分列；统一价未核验 |
| D365 Commerce MCP + Copilot Studio/自建host | 既有 Commerce engine；核验preview、云CSU、实际身份及后台条件 | 地址与ship-to/pickup规则分开；支付链接不等于paid | 原促销、配送和订单逻辑复用；不是跨商户checkout保证 | 平台许可/使用量、Commerce、托管/连接、执行与人工分别计量 |
| Foundry/专业代码 + 商户适配 | 多商业后台、复杂偏好与自定义HITL | 应用持有cart状态、费用确认、错误与恢复；不依靠模型估价 | 团队负责平台差异、映射与验收，不自动拥有商业资格 | 模型/检索、API、状态存储、观测、审阅和故障成本；`not_measured` |

选择依据是顾客能否理解**每件商品到哪里、用什么方式、费用是否仍待确定**，而不是单次tool call多少。无已核验跨平台 `official_list_price`、省费比例或端到端性能排名。

## 5. 🧪 效果、预算与七卡报告

对同类合格混合购物车，分别测量配送分组展示正确率、未选/未知费率处理、顾客确认后跳价、checkout完成、订单付款和售后联系。所有指标本轮均为 `null / not_measured`，不以工具返回200替代商业转化。

`C_cart = 商品检索/模型 + 商户API/平台 + 费率/结账 + 状态/观测 + 人工异常`。

交互页只用显式输入的合成数量和每cart预算计算，不自填官方费率；必要字段为空则未知，显式零不等于缺失。

| 项目 | 值 | 等级 |
|---|---|---|
| 转化提升、付款成功、P95 | `null` | `not_measured` |
| 全平台每cart统一美元价 | 未核验 | 非 `official_list_price` |
| 场景/架构与预算 | 合成推演 | `synthetic`，非生产或模型实测 |

[交互H5](../reports/2026-12-31-commerce-selection/delivery-group-confirmation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/delivery-group-confirmation/architecture.svg) · [七卡速读](../reports/2026-12-31-commerce-selection/delivery-group-confirmation/index.html)。无封存模型评测数据，不绘制概率或性能条。

## 6. 🛠️ 商业上线 Checklist

- [ ] 商品发现价、carrier rates、已选方式与最终checkout金额分层。
- [ ] 不假设deliveryGroups只有一个或每组都是shipping。
- [ ] 完整分页读取组和商品行，使用当前ID与handle，不按数组下标推断。
- [ ] 安全保存完整cart标识，不将含key的资源标识写入公开日志。[S2]
- [ ] 接收延迟费率时显示pending；缺失Catalog fulfillment不当免费。
- [ ] 处理userErrors/warnings，mutation后重读组及cost。
- [ ] 识别共享行引起的省略组重算，不误承诺原选择完全保持。
- [ ] pickup地点和shipping地址分别展示，不把groupType当delivery method。
- [ ] checkout返回后读取服务端现状，不重放缓存选择。
- [ ] 多地址或无组情景按官方限制处理，不能断言无运费。
- [ ] 费用/目的地/范围变更使旧批准失效；支付和订单独立验收。
- [ ] 平台preview、身份、租户资格与商业费用在目标环境验证。

### 官方来源

- [S1 Shopify 12月2日 delivery groups公告](https://shopify.dev/changelog/posts/cart-delivery-groups-can-include-a-pickup-group)
- [S2 Read delivery information](https://shopify.dev/docs/storefronts/headless/building-with-the-storefront-api/cart/delivery-groups)
- [S3 Shopify 12月4日 Catalog配送估计公告](https://shopify.dev/changelog/posts/catalog-api-returns-shipping-prices-and-delivery)
- [S4 Carrier rates与defer](https://shopify.dev/docs/storefronts/headless/building-with-the-storefront-api/defer)
- [S5 2026-10 cartSelectedDeliveryOptionsUpdate](https://shopify.dev/docs/api/storefront/2026-10/mutations/cartSelectedDeliveryOptionsUpdate)
- [S6 2026-10 CartCost](https://shopify.dev/docs/api/storefront/2026-10/objects/CartCost)
- [S7 2026-10 Cart](https://shopify.dev/docs/api/storefront/2026-10/objects/Cart)
- [M1 D365 Commerce MCP，preview](https://learn.microsoft.com/en-us/dynamics365/commerce/commerce-mcp)

AI-assisted architectural synthesis. 产品事实来源已读取，实际商户/支付/履约未执行；商户、支付与客户体验负责人需评审。官方产品图标只表示真实产品，非厂商背书。

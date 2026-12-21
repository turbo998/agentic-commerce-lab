# 商家接入AI购物渠道：商品Feed、ACP/UCP、购物车转移与结账怎么选？

**语言**：中文 | [English](retail-merchant-ai-channel-feeds-checkout-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 19  
[交互H5](../reports/2026-12-21-commerce-selection/merchant-ai-channels/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/merchant-ai-channels/index.html)

## ① 📌 核心选型结论速览

**商家要把“被发现”“能带购物车去官网”“能在某AI渠道结账”拆成三种能力。** 实现公开协议不自动获得平台准入，上传feed也不更新实时购物车或确认购买。

| 商家目标 | 优先路径 | 不要误解为 |
|---|---|---|
| 在ChatGPT提供更准的实体商品目录 | 当前Business Hub/产品feed流程 | 自动内嵌结账或自动展示排名 |
| 在ChatGPT结构化查商品/操作购物车 | 当前plugin/支持的checkout或handoff | feed本身已经能下单 |
| 通用agent-ready交易接口 | ACP/UCP的适用版本/能力 | 所有AI平台已接入/全地区全商品可卖 |
| Google相关UCP接入面 | Merchant Center + 实际项目准入/产品属性/API | 协议支持所有复杂场景，因此该渠道都开放 |
| Shopify Agentic plan商家 | 按该plan与各渠道后台配置 | 所有Shopify计划、渠道、用户都默认direct checkout |

没有真实商家申请、feed上传、平台开关修改、购物或支付；转化、曝光/排名、库存时效及TCO `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：实现ACP、把Feed传上去，就会自动出现在ChatGPT且能直接买了吗？

不会。ACP官方FAQ明确平台各自管理商家参与流程，实现协议不自动获得listing。[S1] OpenAI当前feed guide又明确：feed提供结构化目录、browser是另一能力，实时网站或plugin仍检查当前offer；上传前需按Business Hub流程完成身份等要求。[S2]

当前产品schema是一行一个可购买item/variant，稳定item/group/offer标识，不能把price拼进offer ID；发现eligibility不保证展示，checkout需单独启用。[S3] 未知库存可使用规定的unknown状态，不能把空值当有货或用同一行模糊多个尺码。

商家应保留PIM/ERP/电商后台到渠道的稳定映射、版本和同步异常，实时交易仍由原商家报价/库存/订单系统验证。Feed被接收不等于库存被预留。

### Q2：UCP、Google接入和Shopify Agentic storefronts是不是同一范围？

不是。ACP/UCP提供协议能力，具体平台再决定商业参与、商品与用户范围。Google当前Merchant Center integration hub文档描述US逐步early access/select merchants；不能把它扩写为所有UCP商家全球已可用。[S4]

Google还区分checkout opt-in与cart transfer opt-out：checkout eligibility缺失默认false；符合条件商品在声明cart能力等前提下，cart eligibility缺失可保持可转移。订阅、预售等在该Google checkout面的限制，也不能扩写为UCP协议本身不支持这些商业类型。[S5][S6]

Shopify现读Agentic plan指南专指**不以Shopify在线商店为前台**的该plan商家；direct selling默认关闭，需完成设置并按实际渠道opt-in。不同渠道用Shopify Catalog、Google Merchant Center等不同目录路径，后台显示实际可用选项。[S7] 不用旧搜索摘要替代当前正文或后台资格。

### Q3：后端API看起来通了，最容易在哪些地方“买错/静默开了不该开的渠道”？

第一是item/variant/seller offer映射。Google feed ID应匹配Checkout API，否则使用规定merchant_item_id映射；不能让模型按标题猜尺码或卖家。[S5] OpenAI plugin指南也强调按具体地点返回variant价格/可售/履约与checkoutability，unknown、不可售地区和有货但不支持checkout应区分。[S8]

第二是Google `native_commerce`属性组每次上传**整体覆盖**，不是局部patch；应带全适用checkout/cart flags，避免原本排除的标志被清空后改变渠道行为。[S5]

第三是混同guest discovery与私有订单访问。OpenAI当前plugin指南支持未登录发现/建购物车、登录后保留cart，但私有订单/checkout身份与授权仍应按该集成落实；做不了必要步骤时返回明确handoff，不假装已经下单。[S8]

## ③ 🧭 直观可视化图解

先决定商家当前想开哪种能力。

```mermaid
flowchart TD
    A["商家AI渠道接入"] --> B{"目标"}
    B -->|商品被发现| F["当前渠道feed/Catalog/Merchant Center"]
    B -->|购物车转官网| C["支持的cart transfer/handoff"]
    B -->|渠道内购买| X["商家/渠道/商品准入 + checkout能力"]
    F --> V["稳定item/variant/offer与最新数据"]
    C --> V
    X --> V
    V --> R["实时商家报价/库存/购物车校验"]
    R --> P["客户批准 + 支付/订单原结果"]
```

Feed、协议适配与商家交易核心分层，而不是各自建一份库存真相。

```mermaid
flowchart LR
    PIM["商品主数据/ERP/电商目录"] --> M["item/variant/offer与国家/币种映射"]
    M --> F["OpenAI feed / Shopify Catalog / Merchant Center"]
    F --> D["AI渠道发现/比较"]
    D --> G["plugin/ACP/UCP/网站handoff适配"]
    G --> C["原商家cart/报价/库存/履约"]
    C --> A["客户确认与适用支付授权"]
    A --> O["订单/资金/售后原系统"]
    O --> R["渠道与商家对账/真实回执"]
```

渠道没开checkout，不通过改数据标志冒充开通。

```mermaid
sequenceDiagram
    participant Merchant as 商家
    participant Channel as AI渠道
    participant Buyer as 客户
    participant Backend as 商家后端
    Merchant->>Channel: 按实际准入提交目录/能力配置
    Channel-->>Buyer: 符合条件的发现结果，不是订单
    Buyer->>Channel: 选择具体商品/variant/卖家
    Channel->>Backend: 当前价格/地区/库存/checkoutability
    alt 本渠道或必要步骤不支持
        Backend-->>Buyer: 明确原因/支持的官网handoff
    else 支持且获客户批准
        Channel->>Backend: 当前cart与授权范围内结账
        Backend-->>Channel: 原订单/支付结果或明确待处理
        Channel-->>Buyer: 如实回执与商家售后入口
    end
```

## ④ 📊 多平台/协议横向选型决策矩阵

| 路径 | 应用/生态 | 接入成本 | 关键安全/运行边界 | 费用/TCO |
|---|---|---|---|---|
| OpenAI feed | 实体商品发现 | Business Hub/标识/快照交付/数据质量 | Feed非cart/order；发现资格非展示/checkout保证 | 数据同步、商家准入与实际渠道条款 |
| OpenAI plugin/browser | 现有网站或结构化动作 | browser流程维护，或plugin/账户/交易适配 | 商家后端掌控当前事实；必要步骤handoff；plugin非自动更快 | 开发/运行/后端/收款与支持 |
| ACP | 程序化商业checkout | 适用标准/现有PSP与订单系统 | 协议实现非平台listing；商家仍需接受具体交易 | 标准开放不等于平台/PSP免费 |
| UCP + Google接入 | 适用Google购物cart/checkout | Merchant Center、产品属性/能力与测试 | 项目准入/商品限制/checkout-cart默认语义分开 | 平台/集成/商家运营/支付条款 |
| Shopify Agentic plan | 非Shopify前台商家接AI渠道 | 身份/政策/外部URL、渠道目录与同步 | plan特定默认关闭/opt-in；按实际后台/用户渠道资格 | plan/渠道/checkout/收款/适配合同 |

这不是所有协议都同样覆盖所有平台的保证。平台、计划、国家、商品和客户可用性需分别验收；未核定统一公开费率。

## ⑤ 🧪 转化/成本测算与7-Card

```text
计划：同组不同尺码/多卖家offer/unknown库存/变价但ID稳定
      /checkout未开/cart排除标志被覆盖/部分variant/guest登录cart保留
TCO = 主数据治理/同步 + 渠道准入/配置 + 协议或plugin/网站适配
    + 实时报价库存 + 支付/履约/售后/对账与观测
漏斗分母：合格发现→真实可售→cart→客户批准→原订单成功
不把feed行数/被发现/页面回跳重复算为转化
真实曝光、转化提升、checkout成功率、时延、费率/成本：not_measured
```

[H5三场景](../reports/2026-12-21-commerce-selection/merchant-ai-channels/workbench.html)覆盖feed已接收但checkout未开、cart/checkout不同默认、flag整组覆盖；[七卡](../reports/2026-12-21-commerce-selection/merchant-ai-channels/index.html)为准备度，非收入或模型benchmark。

**当日能力跟踪**：本班现读OpenAI当前Business Hub/feed/plugin文档、Google cart opt-out与整组覆盖规则、Shopify Agentic plan的当前正文。旧索引的ChatGPT路径摘要不作为今天全量checkout可用的证明；仍以官方条件和实际后台验收。[S2–S8] 未做商家生产开通或当日发布断言。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 按feed/发现/cart transfer/checkout分别定义目标与权威。
- [ ] 商家/平台/计划/国家/商品/客户资格分别确认。
- [ ] 协议开放实现不当自动listing或免费服务保证。
- [ ] item/group/offer ID稳定，变价不生成新offer身份。
- [ ] variant/卖家/地区/币种映射到真实后端，不按标题猜。
- [ ] 库存unknown、缺失、不可配送与有货分别呈现。
- [ ] Feed/目录更新失败与延迟可见，不冒充实时预留。
- [ ] Google checkout/cart flags按各自默认和整组覆盖更新。
- [ ] Shopify plan/渠道默认与后台选项按当前设置验。
- [ ] Guest发现/购物车与登录后私有数据分开。
- [ ] 当前cart/税费/配送/总价变化按范围重确认。
- [ ] 必要步骤不支持时明确handoff，不伪造下单成功。
- [ ] 订单/支付/履约/售后保持商家业务键和幂等对账。
- [ ] 真实上传/开渠道/买卖/支付与生产验证另行批准；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 ACP与平台准入FAQ](https://www.agenticcommerce.dev/)
- [S2 OpenAI提交Feed](https://developers.openai.com/commerce/guides/submit-product-feeds.md)
- [S3 OpenAI当前商品schema](https://developers.openai.com/commerce/specs/file-upload/products.md)
- [S4 Google UCP integration hub](https://developers.google.com/merchant/ucp/guides/merchant-center/overview)
- [S5 Merchant Center产品/eligibility](https://developers.google.com/merchant/ucp/guides/overview/merchant-center)
- [S6 UCP能力概览](https://ucp.dev/)
- [S7 Shopify Agentic plan设置](https://help.shopify.com/en/manual/online-sales-channels/agentic-storefronts/agentic-plan-setup.md)
- [S8 OpenAI plugin交易责任](https://developers.openai.com/commerce/guides/build-a-plugin.md)

H5官方Microsoft图标仅标识参考商品/履约ERP Supply Chain Management，不代替协议/渠道图标或表示现成连接器。AI辅助方案研究，无真实商家操作。

# 商业 Agent 跨版本上线：Admin、webhook 与 Function 不是一个版本开关

[English](commerce-api-version-vector-event-cutover-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 2026-12-31 BJT 核验。面向订阅组合商品与 SaaS 续费事件 Agent。架构为 `synthetic`，商业/模型 KPI 为 `not_measured`；未调用租户、订单或付款接口。后续公开文档观察独立封存，不是本篇架构结论的证据替身。

## 📌 核心选型结论速览

**发布门禁应检查“版本向量 + 商店资格 + 业务同意”，而不是单一 API 日期字符串。** Shopify 的 Admin 请求、webhook subscription 和已部署 Cart Transform Function 版本分别管理；新字段存在，也不代表 opt-in、entitlement 或运行时资格已满足。[S1][S2]

**北京时间跨年不是 Shopify 稳定版切换点。** 官方政策为季度首日 17:00 UTC；2027-01-01 17:00 UTC 换算为 **2027-01-02 01:00 BJT**。所以本班 2027-01-01 05:15–05:45 BJT 收官并不能以日期为由宣称 2027-01 已稳定。[S1] 这是日历推导，不是商店可用性实测。

Stripe 另有选择：snapshot endpoint 固定其 payload 版本；thin notification 的投递格式不随 API 升级而改，但后续取 event/resource 的 API 仍有版本约束。**无版本通知不等于业务数据无版本，取到最新对象也不等于取回事件发生时对象。**[S3][S4]

## 🎯 Q&A：升级后为何仍会静默漏功能、误重试？

### Q1：Admin 已切到 2027-01，为什么组合订阅仍没转换、新字段也没来？

官方 selling plans × bundles 公告分别要求：group 的 `preservesTransformations=true`；动态转换的已部署 Function 自身目标为 2027-01+；原有资格/entitlements；webhook subscription 版本也为 2027-01+ 才包含 `preserves_transformations`。仅改 GraphQL URL 不会自动改变后面几项。[S2]

保存 `requested_version` 与响应 `X-Shopify-API-Version`；目标已不可访问时 Shopify 会 fall forward 到最旧可访问 stable，不保证请求哪个旧版就真跑哪个旧版。缺少新字段可能是旧payload或投影缺失，不能直接当成商户明确 false，更不能触发合同修改。[S1]

### Q2：把新旧事件接收器一起打开，怎样确保不会重复续费/发权益？

先对新路径做**影子解码与决策比较，不产生业务写入**。确定切换点、唯一 active consumer、共享幂等动作账本和失败回滚队列，再放开写入。供应商签名核验用官方SDK和原始请求体，不自己改造算法；验签仅证明来源，不证明这次业务动作仍获准。[S3][S5]

Stripe snapshot→thin 迁移中，同一底层动作可产生两个不同事件ID。官方要求从**取回的 complete thin event**读取 `snapshot_event` 作为跨路径幂等关联；原始 thin notification 不含这个字段。无法建立关联时隔离复核，不以时间接近猜测同一交易。[S4]

### Q3：thin 的 fetchRelatedObject 返回“现在状态”，能直接重建过去退款/续费依据吗？

不能。完整 event 的 `changes.before/after`（若有）是变更证据；相关对象的 GET 是最新状态。两者各有用途：当前状态用于执行前重验证，历史事件用于说明当时发生什么。最新订阅已取消，不能证明过去从未有效；最新付款已退款，也不能把原付款事件改写为“从未收款”。[S4]

Shopify 不保证同一或不同 topic 的顺序，且不能只依赖 webhook 一定送达；需定期从原生系统对账补漏。[S5] 对账是恢复数据，不是授权再执行一次资金动作。

## 🧭 图解：选事件契约、隔离解码与迁移切换

[学习台](../reports/2026-12-31-commerce-peer/study.html#version-vector-cutover) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/version-vector-cutover/architecture.svg)

```mermaid
flowchart TD
    A["商业Agent升级"] --> B{"平台与事件格式"}
    B -->|Shopify| C["核Admin响应版 + webhook版 + Function部署版"]
    C --> D["再核opt-in、资格与商店真实行为"]
    B -->|Stripe snapshot| E["endpoint/SDK版本兼容 + 历史快照解码"]
    B -->|Stripe thin| F["通知验签 → 取complete event / latest resource"]
    E --> G["影子比较 → 单写切换 → 对账"]
    F --> G
    D --> G
```

```mermaid
flowchart LR
    O["旧事件路径"] --> I["Durable inbox：来源/版本/事件身份"]
    N["新事件路径（先shadow）"] --> I
    I --> D["按实际版本/格式解码；未知隔离"]
    D --> H["历史证据：event / changes"]
    D --> C["当前事实：原生GET"]
    H --> P["控制面：批准版本 + 唯一active writer + 动作幂等"]
    C --> P
    P --> E["ERP/权益投影；获准才交易执行"]
```

```mermaid
sequenceDiagram
    participant V as 供应商
    participant O as 旧handler
    participant N as 新handler
    participant L as 动作账本
    V->>O: 旧格式事件
    O->>L: 已核身份/格式，按当前策略处理
    V->>N: 新格式事件/notification
    N->>V: 必要时取complete event与related object
    N->>L: shadow决策，仅比较不执行
    Note over O,L: 人工批准切换；同一业务副作用只允许一个执行者
    V->>N: 重复或迟到事件
    N->>L: 跨路径事件关联 + 原生对象 + 动作幂等
    L-->>N: 已处理则不再发权益/扣款；未知进入对账
```

## 📊 事件与版本选型矩阵

| 路径 | 场景 / 生态覆盖 | 接入与运维 | 风控 / 语义边界 | 成本 |
|---|---|---|---|---|
| Shopify 多面版本向量 | 组合商品、续费、目录/ERP 同步 | Admin/webhook/Function 分开盘点、opt-in、响应版本回读 | URL版本不代表实际版本；字段缺失不等于false；schema不授新权限 | 版本矩阵测试、Function部署、对账与例外；数字未测 |
| Stripe snapshot | 已有依赖事件内资源对象的处理器 | endpoint与SDK兼容、双端点影子/切换 | 版本升级与双投递不自动幂等；保留历史格式解析 | payload/存储/测试/迁移运维；单价未核 |
| Stripe thin | 希望通知配置与资源API升级解耦 | 取complete event、必要资源回读与失败恢复 | notification无snapshot_event/changes；latest非历史快照 | 额外取数/API用量与延迟需测；不宣称必然更便宜 |

不存在一个“最新版”变量能覆盖所有部署面。版本向量是本研究的应用建模建议，不是供应商单一字段。

## 🧪 上线质量、成本与七卡报告

`C_migration = 兼容矩阵测试 + 影子存储/取数 + 双路运维 + 对账补漏 + 人工例外`。shadow期间应分别统计接收数、解码差异、期望动作差异、最终副作用与回滚遗漏；通知数翻倍不是业务量翻倍。

| 项目 | 结果 / 证据属性 |
|---|---|
| 转化提升、付款成功率、P95、迁移停机时长 | `not_measured` / JSON `null` |
| 本班公开文档观察 | 已独立封存12轮元数据；不等于商店API验证，也不是架构结论的证据替身 |
| 17:00 UTC → 次日01:00 BJT | 官方日历规则 + UTC+08:00 换算 |
| `official_list_price` 数字 | 本轮未核验，额外请求不套用虚构单价 |

[七卡](../reports/2026-12-31-commerce-peer/version-vector-cutover/index.html)只展示合成迁移契约与待测项，不绘制未测的thin延迟优势。公开文档hash变化只表示内容变化，必须复读语义；hash不变不证明商店没有rollout。

**本班观察补件**：[封存的公开文档元数据](../reports/2026-12-31-commerce-peer/version-vector-cutover/public-document-observations.json)记录23:40至次日04:50 BJT的12轮、4份文档、48次成功请求；4个初始基线之后的44个指纹均未变。名义间隔30分钟，含截止时的最后一次采样；这不是商店API、模型或支付测试，也不据此宣布GA、无rollout或全行业没有新能力。

**能力雷达**：Shopify bundles公告发布于2026-11-27、metadata更新于2026-12-09。Stripe thin迁移当前官方文档已核验，但本轮未核实首次发布日期或当日热度。不会把脚本观察到的网页变化称为产品突破。

## 🛠️ 上线架构评审 Checklist

- [ ] 用带时区的计划日期，不以本地零点或schema存在判定GA。
- [ ] Shopify Admin/webhook/Function与group opt-in、资格分别列入release manifest。
- [ ] 核响应实际版本；新字段缺失、明确false与解析失败分别处理。
- [ ] 官方SDK验签与raw body完整性保留；凭证不进入模型上下文。
- [ ] 新路径先shadow无副作用，再由获准的单一consumer执行。
- [ ] Thin notification、complete event与latest resource有独立类型和用途。
- [ ] 跨snapshot/thin关联用明确snapshot_event，缺失不猜测。
- [ ] 幂等覆盖业务动作，不仅HTTP投递；重复事件不重复发权益或收款。
- [ ] 回滚保留未处理事件，定期原生对账；补数据不默认重做交易。

### 官方来源

- [S1 · Shopify API versioning与17:00 UTC发布规则](https://shopify.dev/docs/api/usage/versioning)
- [S2 · Selling plans × bundles：三个版本面与资格](https://shopify.dev/changelog/posts/selling-plans-x-bundles)
- [S3 · Stripe webhook versioning](https://docs.stripe.com/webhooks/versioning)
- [S4 · Snapshot→thin迁移、snapshot_event与latest语义](https://docs.stripe.com/webhooks/migrate-snapshot-to-thin-events)
- [S5 · Shopify webhook顺序与对账](https://shopify.dev/docs/apps/build/webhooks)

原创 AI 辅助架构研究；未进行商店rollout验证或生产迁移。

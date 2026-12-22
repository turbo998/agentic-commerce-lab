# 零售履行控制：解决一个hold，不能顺带清除其他放行条件

[English](retail-fulfillment-multiple-holds-selective-release-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/fulfillment-hold-scope/index.html)

## ① 摘要：省略holdIds是释放全部，不只是智能体刚解决的原因

**Shopify `fulfillmentOrderReleaseHold`明确警告：不传`holdIds`会释放该fulfillment order全部hold。** 地址校验智能体解决本原因后，应传准确已获批hold ID，不用通用release把库存或复核hold也清掉。[S1][S2]

**合成案例：**零售订单分别有地址与库存复核hold。客户补全地址，但库存问题尚未解决，智能体只提议释放地址hold。未执行hold、履行、发货、通知或库存mutation。

本题是**多原因履行hold身份与选择性释放**，不是购物车库存预留、退款收货或真实发货。官方一手正文访问日期为**2026-12-23 BJT**；API固定**Admin GraphQL `2026-10`**。S3说明多hold从**2025-01**起，按ID释放从**2024-10**支持，不当作2026年12月新发布。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标均为`null`。架构就绪研究，不是实测模型benchmark。

## ② Q1 / Q2 / Q3：用原生hold身份，不用单一订单布尔值

### Q1：handle、hold ID与创建app有什么区别？

S1/S4说明handle只在**单app、单fulfillment order**内唯一，不跨店/app/order全局唯一。同app多个hold需不同handle；兼容默认空字符串不能表示多份独立原因。

保存原生hold ID、fulfillment-order ID、创建app、handle、reason及`heldByRequestingApp`。重复handle报错不证明新hold已创建，也不证明旧原因已解决，应查当前状态并核对同原因意图。

S1记载每app每fulfillment order最多**10个active hold**。这是API限额，不是实测吞吐或建议业务分段。不为腾位而释放仍有效hold；只有语义/商业批准允许才合并，否则转负责人处理容量例外。

API权限不是对每种原因的商业释放权。智能体通常只释放自身已解决hold是**应用治理规则**，不是声称厂商原生禁止一切跨app释放。更广释放应有明确范围及负责人批准。

### Q2：释放一个hold，为什么不等于OPEN、已付或已发货？

准确传`holdIds`，S2只释放属于指定fulfillment order的hold；若还有其他hold，例子保持`ON_HOLD`。不能循环“释放到OPEN”、重试时漏ID，或仅凭HTTP状态成功而不看`userErrors`及读回。

全部hold清除后仍需读实际状态/支持动作。`OPEN`不是已建fulfillment、承运交接、银行到账或库存预留保证；付款及可用性按商家释放策略独立取证。

S1的部分行hold可能返回**remaining fulfillment order**，应保存返回身份及数量，不假定所有原行仍在同一对象。S3也说明已held时再带行拆分input加hold不支持；调用前核准确operation与当前supported actions。

不同merchant/third-party/marketplace角色读写scope不同，S1/S2还要求用户`fulfill_and_ship_orders`权限。传hold ID不补足店铺、app或员工授权缺失。

### Q3：hold资源事件为何不同于订单状态事件？

S3区分每个原因变化的**`fulfillment_holds/added`、`/released`**与整单状态转换的**`fulfillment_orders/placed_on_hold`、`/hold_released`**。还有其他hold时释放一项，不是整单最终解除事件。

只监听聚合状态转换，可能漏掉已held时新增原因。用支持的资源事件加原生读回，去重并保存当前hold集合。事件到达本身不是释放批准。

S3说明旧GraphQL版本和REST视图可能只返回最早active hold，即便有多个。只看到一个，不证明其他阻断不存在。固定并核读/写/webhook真实版本，不把兼容性不完整视图当all-clear权威。

Mutation结果未知时，先读当前获授权集合，不把重试扩成release-all。复核中出现新原因应保留，修复与发货需当前权限。本文未验证厂商compare-and-swap或跨系统原子释放保证。

## ③ 三幅图：释放范围、原因台账与授权

逻辑角色不使用虚构厂商图标。

### 决策树

```mermaid
flowchart TD
    A["一个履行hold原因已解决"] --> B["读完整当前hold集合及原生身份"]
    B --> C{"准确ID和商业权限已知？"}
    C -->|否| H["复核，不发通用release"]
    C -->|是| D{"所选ID属于该fulfillment order？"}
    D -->|否| H
    D -->|是| E["只释放明确获批holdIds"]
    E --> F["查userErrors及当前集合"]
    F --> G{"仍有其他hold？"}
    G -->|是| I["保留ON_HOLD及未解决原因"]
    G -->|否| J["读实际支持动作和商家履行政策"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["商业释放控制面"]
        A["智能体已解决原因方案"] --> P["原因负责人及准确hold-ID批准"]
        P --> L["持久逐原因权限台账"]
    end
    subgraph DP["履行数据面"]
        E["独立hold事件"] --> R["完整原生hold集合读回"]
        O["聚合订单事件"] --> R
        L --> S["选择性释放适配器"]
        R --> S
        S --> H["原生mutation及userErrors"]
        H --> R
        R --> F["当前订单及商家释放策略"]
        I["独立付款及库存证据"] --> F
        F --> X["单独授权履行"]
    end
```

### 授权与选择性释放时序

```mermaid
sequenceDiagram
    participant A as 地址智能体
    participant O as 原因负责人
    participant S as Shopify适配器
    participant W as 履行协调器
    A->>S: 读当前hold ID、owner及原因
    S-->>A: 地址hold及独立库存复核hold
    A->>O: 仅地址原因解决证据
    O->>A: 批准准确地址hold ID及order
    A->>S: 显式holdIds选择性释放
    S-->>A: 原生结果及userErrors
    A->>S: 读剩余集合及真实订单状态
    S-->>W: 库存hold仍在，订单ON_HOLD
    W->>W: 保留库存复核，不因地址解决就发货
    Note over A,W: 后续履行满足全部当前策略前提
```

## ④ 比较矩阵：选择能识别原因的释放契约

| 机制 | 适配 | 集成 | 风险/前提 | 生态边界 | 成本依据 |
|---|---|---|---|---|---|
| 显式hold ID释放 | 解决准确已批准阻断 | 正确order/hold ID、scope、员工权限及读回 | 其他hold仍可阻断；查原生错误 | Admin GraphQL履行控制 | 集成及原因复核 |
| 省略ID释放全部 | 显式批准全部原因的决策 | 完整当前集合及更广权限 | 默认清除无关原因，非安全方便重试 | 广泛商业放行 | 更高复核及误发敞口 |
| Per-app handle映射 | 同app跟踪独立原因 | App/order作用域handle加真实hold ID | 非全局幂等，重复/限额错误需处理 | App级身份映射 | 状态持久化及例外 |
| Hold资源事件 | 观察逐原因变化 | 支持的added/released及原生查询 | 不等于整单状态转换 | 事件到状态对账 | 监控及事件处理 |
| 旧单hold视图 | 仅兼容查询 | 核实际版本和可见范围 | 最早可见项不是完整all-clear | 旧GraphQL/REST限制 | 迁移与适配维护 |
| 履行协调器 | 判断真实可发货 | 当前hold、动作、库存付款及策略 | 清hold不等于发货或已付 | 商家/WMS/承运边界 | 运营及恢复 |

## ⑤ 成本收益：hold少了，不等于实测放行或发货改善

[七卡就绪报告](../reports/2026-12-22-commerce-selection/fulfillment-hold-scope/index.html)保留`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有测hold处理、发货准确率或释放提速。

- `获批释放集合 = 有准确权限和原因解决证据的当前hold ID`。
- `剩余hold = Mutation后真实原生读回`，不把本地集合减法冒称跨并发app原子事实。
- `发货资格 = 当前支持动作 + 商家策略 + 所需付款及库存证据`，不用“一个校验过了”捷径。
- `C_total = 适用平台及App条款 + 原因身份状态 + 事件对账 + 负责人复核 + 履行集成 + 例外`。
- `B_net = 核实避免的工作及提前误发 - 增量成本 - 核实损失`；不虚构ROI。

**官方价目：**未验证数字化Shopify/App/履行费表。API hold限额不是费率或负载实测；合成订单量、复核时长和损失敞口未指定，不归零。

## ⑥ 上线清单与官方来源

- [ ] 固定实际GraphQL与webhook版本。
- [ ] 读完整原生集合，不用旧最早单项视图。
- [ ] 映射店/app/order/hold ID及作用域handle。
- [ ] 保留独立原因与各自负责人。
- [ ] 遵守duplicate handle及active限额。
- [ ] 不为容量删除有效原因。
- [ ] 核实际scope及fulfill/ship员工权限。
- [ ] 释放批准绑定明确hold ID及解决证据。
- [ ] Release-all需单独广泛批准。
- [ ] 结果未知重试不省略holdIds。
- [ ] 检查GraphQL userErrors并实际读回。
- [ ] 保存拆分/remaining order身份。
- [ ] 区分资源事件与聚合状态事件。
- [ ] 保留其他及并发新增阻断。
- [ ] 履行前重读库存、付款及商家策略。
- [ ] OPEN不等于已发、已付或库存保证；均未执行。

官方一手正文访问日期：**2026-12-23 BJT**。

- **S1** [放置hold，2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/fulfillmentOrderHold)：权限、handle、限额、原生错误及remaining-order。
- **S2** [释放hold，2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/fulfillmentOrderReleaseHold)：明确ID、省略ID全释放警告及剩余hold。
- **S3** [多hold迁移changelog](https://shopify.dev/changelog/posts/apply-multiple-holds-to-a-single-fulfillment-order)：生效版本、拆分限制、独立/聚合事件及旧视图。
- **S4** [FulfillmentHold对象，2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/FulfillmentHold)：原生身份、创建app及作用域handle。

AI辅助原创架构综合。商家履行与原因负责人批准真实释放和发货；本研究未执行。

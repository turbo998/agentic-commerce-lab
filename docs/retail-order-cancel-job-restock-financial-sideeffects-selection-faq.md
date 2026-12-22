# 零售取消订单：Job完成、库存恢复与财务结清分别取证

[English](retail-order-cancel-job-restock-financial-sideeffects-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/order-cancel-sideeffects/index.html)

## ① 摘要：接受取消job，不证明取消成功或库存已恢复

**Shopify取消订单是异步且不可逆的。** 应读实际取消结果、status/errors及order，再独立核支付授权、退款、write-off余额及库存。返回job ID或`done=true`不等于全部商业结果。[S1][S2][S3]

**合成案例：**零售客户要求发货前取消，但下单后履行地点已停用。智能体需区分取消成功、库存真恢复与客户款项去向。未取消、退款、调库存、通知或操作物流标签。

本题是**取消资格、异步结果与联动副作用**，不是退款目的地选型或选择性履行hold释放。官方一手正文访问日期为**2026-12-23 BJT**，API固定**Admin GraphQL `2026-10`**；核实际schema、scope、员工权限及履行服务合同。不宣称新发布、GA、费用或SLA。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标均为`null`。架构就绪研究，不是实测模型benchmark。

## ② Q1 / Q2 / Q3：批准整个取消效果，而不只看标签

### Q1：什么证明取消已成功？

S1返回即时`orderCancelUserErrors`及异步job；S2的`done`表示排队/运行完成，另有`errors`、`order`和`status`，S3枚举为`STARTED`、`FAILED`、`SUCCEEDED`。不能只看HTTP成功、即时无错或job执行完，必须读真实结果和order。

资格仍重要：已取消、未解决payment authorization状态、active return、不能取消的outstanding fulfillments都可能阻止。S4还说明第三方履行协调及部分履行后的限制。按原生资格/错误处理，不把一条Admin UI路径套所有API和渠道。

取消后不能恢复原订单；还可改notes/tags不等于undo。替代采购、return或refund要独立批准，不是内建事务回滚。

### Q2：停用地点上restock=true为何不保证可用库存？

S1明确按支付状态区分：分配给已停用地点的**已付**订单，若要求restock，因库存不能回该地点而取消失败；**未付**订单可取消成功，但即使`restock=true`也**不会在任何地点恢复库存**，committed量并非自然回available。

批准计划含库存恢复时，不能为强行成功而静默关restock。应说明真实地点/支付状态例外，由商家单独决定支持的库存修复；后续手工调整另授权并取证。取消不证明实物已退或仓库已收。

取消、committed/available、地点状态及真实修复分别跟踪。未付取消成功但库存未恢复，仍应显示库存例外，不能报全链路商业恢复完成。

### Q3：授权释放、退款、write-off与通知怎样联动？

S1说明成功取消会void未capture的授权，**不受refund method选择影响**；这不同于captured资金退款。同页也把无pending authorization列为资格，不能把待定/未解决authorization与有效已授权/已capture混成一态，依原生状态及错误判断。

退款选择/目的地需明确批准。S1弃用旧`refund`Boolean，提供`refundMethod`；S4对合格单笔Admin取消提供later refund。**不立即退款不表示保留授权hold。** 不能拿已取消授权继续当未来扣款权限。

取消refund若把相关order total降至剩余write-off以下，系统可自动减少已有非现金write-off。这是会计余额变化，不是收回曾减免现金。读真实write-off及refund，不依旧余额再补偿一次。

S4警告bulk取消可能不显示退款提示，对已退订单触发重复refund；其UI指导要求此类情形单独处理并选择适当later路径。这不证明API批处理都具有相同UI语义；应逐单按当前状态设计，不虚构通用安全bulk默认。

API `notifyCustomer`默认false，而S4单笔Admin流程默认选中通知；API/UI分别建契约，消息需实际授权。Staff note不是客户通知。第三方履行及已购shipping label可能需后续处理；取消订单不证明承运拦截或label已void/退款。

## ③ 三幅图：取消资格、副作用台账与授权

逻辑角色不使用虚构厂商图标。

### 决策树

```mermaid
flowchart TD
    A["客户请求整单取消"] --> B["读付款、return、履行及地点"]
    B --> C{"可取消且不可逆效果已批准？"}
    C -->|否或未知| H["复核或支持的退货退款替代"]
    C -->|是| D{"地点停用且要求restock？"}
    D -->|已付| I["原生restock取消失败，负责人决策"]
    D -->|未付| J["可取消但库存不恢复"]
    D -->|否| E["支持的显式取消"]
    J --> E
    E --> F["跟踪原生job status/errors及order"]
    F --> G["库存、授权、退款及write-off分别对账"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["商业取消控制面"]
        A["智能体取消方案"] --> P["准确订单、不可逆及副作用批准"]
        P --> O["商家负责人决策"]
    end
    subgraph DP["订单及恢复数据面"]
        O --> C["支持的取消适配器"]
        C --> J["异步job结果及真实order"]
        J --> I["真实库存及地点"]
        J --> V["授权void状态"]
        J --> R["Captured付款refund"]
        J --> W["Write-off调整"]
        I --> E["多台账对账及例外"]
        V --> E
        R --> E
        W --> E
        E --> F["独立履行承运跟进与授权通知"]
    end
```

### 授权与异步取消时序

```mermaid
sequenceDiagram
    participant A as 智能体
    participant M as 商家审批人
    participant S as Shopify适配器
    participant L as 恢复台账
    A->>S: 读真实资格、资金、履行、地点及库存
    A->>M: 准确取消、restock、refund及通知效果
    M->>S: 批准支持的不可逆取消
    S-->>L: 即时errors与job身份
    L->>S: 查结果至done并核status/errors
    S-->>L: 原生成功或失败及order
    L->>S: 读库存、授权、refund与write-off真实状态
    alt 取消成功但库存未恢复
        L-->>M: 明示库存例外，不报全恢复
    else 原生取消失败
        L-->>M: 真实限制，不静默改批准效果
    end
    Note over A,M: 承运、库存修复及更多资金动作另授权
```

## ④ 比较矩阵：取消、补库存、退款及归档不互换

| 机制 | 适配 | 集成 | 风险/前提 | 生态边界 | 成本依据 |
|---|---|---|---|---|---|
| 整单取消 | 合格不可逆停止 | 原生资格、即时errors、job/result及order | 不可undo；履行/退货/付款限制 | 订单生命周期 | 平台/App条款及复核 |
| 异步结果 | 确认真正取消结果 | done、status/errors及order | Done非成功，接受非完成 | GraphQL job/result契约 | 监控及例外 |
| Restock请求 | 批准committed库存处置 | 地点、支付状态及真实库存 | 已付/停用可失败，未付/停用可无库存恢复 | 库存与订单分开 | 修复及损失敞口 |
| 授权void | 取消时释放未capture授权 | 原支付授权状态 | 不受refund method选择影响，非现金退款 | 网关生命周期 | 实际provider条款及对账 |
| Captured refund/write-off | 获批资金/会计效果 | 原生refund及真实减免余额 | 既有credit/bulk UI可双退 | 资金与非现金会计分开 | 费用、支持及敞口 |
| 归档/通知/承运跟进 | 独立行政及运营任务 | 准确操作权限及结果 | 归档非取消，note非email，取消非承运拦截 | Admin、消息及履行服务 | 运营及外部条款 |

## ⑤ 成本收益：取消成功不是库存或现金恢复指标

[七卡就绪报告](../reports/2026-12-22-commerce-selection/order-cancel-sideeffects/index.html)保留`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有测取消时长、库存恢复、退款成功或避免损失。

- `取消结果 = 真实job status/errors + 当前order状态`。
- `恢复库存 = 真实库存读回`，不是请求restock flag或cancelled。
- `客户现金返还 = 真实成功refund证据`，不是授权void或write-off减少。
- `C_total = 适用平台支付条款 + 取消跟踪 + 库存对账 + 财务对账 + 履行跟进 + 例外`。
- `B_net = 核实避免的工作及错误 - 增量成本 - 核实损失`；不虚构ROI。

**官方价目：**未验证数字化Shopify、处理商、承运或App费表。S4说明卡交易费在退款时不返，但实际费用仍需独立合同/价目核验。金额、用量及时长未知，不归零。

## ⑥ 上线清单与官方来源

- [ ] 核实际schema、scope及员工取消/退款权限。
- [ ] 取得不可逆取消的准确授权。
- [ ] 读当前return、履行及付款资格。
- [ ] 不假设已取消第三方履行，先协调。
- [ ] 查即时错误并保存job/result身份。
- [ ] 分别读done、status/errors及order。
- [ ] 核停用地点已付/未付分支。
- [ ] 不凭restock=true承诺库存恢复。
- [ ] 不静默关闭已批准restock强行成功。
- [ ] 授权void与captured退款分开。
- [ ] 核refundMethod，不沿用弃用Boolean假设。
- [ ] 读真实refund及write-off变化。
- [ ] 已退款bulk UI操作遵守文档复核。
- [ ] API通知默认与Admin默认分开。
- [ ] 承运/label/库存修复独立跟踪。
- [ ] 诚实报告部分恢复；未操作订单或消息。

官方一手正文访问日期：**2026-12-23 BJT**。

- **S1** [orderCancel，2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/orderCancel)：资格、不可逆、异步、授权/refund/write-off及地点库存分支。
- **S2** [OrderCancelJobResult，2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/OrderCancelJobResult)：done、errors、status及order。
- **S3** [OrderCancelStatus，2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/enums/OrderCancelStatus)：STARTED/FAILED/SUCCEEDED。
- **S4** [取消订单](https://help.shopify.com/en/manual/fulfillment/managing-orders/canceling-orders.md)：Admin later-refund/bulk警告、通知及履行/标签后续。
- **S5** [OrderCancelRefundMethodInput，2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/input-objects/OrderCancelRefundMethodInput)：当前原路/store-credit输入，不是通用现金终态。

AI辅助原创架构综合。商家财务、库存及履行负责人批准真实取消与恢复；本研究未执行。

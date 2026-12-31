# 批发购物 Agent：买方公司审批与卖方草稿审核，不是同一道门

[English](b2b-agent-buyer-po-seller-draft-approval-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/study.html) · [SVG](../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未操作公司规则、PO、draft、批准、最终订单或付款。商业 KPI/时延均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：员工让 AI Agent 购买批发办公用品，买方经理可能要批预算，卖家可能要审核商业条款，付款人还需完成支付；三者属于不同控制面。

具体平台差异：

- **Adobe Commerce B2B Purchase Orders** 实现 company-role 审批规则；PO 获批后，创建者可能还需回来输入在线支付信息，再生成最终订单。[1][2]
- **Shopify B2B checkout-to-draft** 将 company location 订单交**商户**审核，初次 checkout 不收款；它本身不证明买方经理已批支出。[3]
- 普通 **Purchase Order 离线支付方式/PO 编号**，不等于公司采购审批功能。[1]

需要买方公司审批时选对应原生流程，需要卖方确认时选 seller draft review；两者都需要就明确串接，不把 approved 全部归一。

**动态与资格**：Adobe approval-rule 指南更新于 **2026-12-20**。[2] 当前 Shopify 文档将 core B2B/checkout-to-draft 列于 Basic/Grow/Advanced/Plus，不包括 Starter/Retail；部分目录和 advanced payments 仍受套餐限制。[4] 未核验 1 月 1 日同日发布或目标店铺生产行为。

## 2. 业务与架构师问答

### Q1：Agent 到底创建了哪种“采购订单”？

Adobe 将标准离线 Purchase Order payment method（Magento Open Source 也有）与 **B2B extension 的公司 PO workflow** 分开；后者需安装 B2B、对公司开启 Purchase Orders。[1] 选择支付名称或输入编号，不产生预算经理批准。

Storefront API 也区分 `placePurchaseOrder`（从 cart 建 PO）与 `placeOrderForPurchaseOrder`（将已批 PO 转最终订单）。后者成功使 PO 为 `ORDER_PLACED`。[5][6] 工具名应说明真实效果，不能只因包含 place order 就当下单完成。

Shopify 需保留 buyer company/location 和 seller draft identity，另存必要买方内部批准；商户确认不等于员工内部采购权。[3]

### Q2：Approved 证明经理审了同一个当前篮子吗？

不普遍成立。Adobe 支持配置 autoapproval 与 company administrator 行为；其 flow guide 说明即使无规则也会显示 submitted for approval，无需审批时可直接完成。多条适用规则需所有不同 required approvers，另受文档规定的角色/自动批准行为影响。[1][2]

规则指南还有 sole approver 同时为 creator 的自动批准条件。应看实际 role/config/history，不能声称 Approved 都由另一位人类审过。Agent 使用员工合法角色，不为方便接更广 company-admin 账号。

Adobe PO 创建时快照 item price、discount、shipping price，之后商品改价仍用原价；但 disabled/out-of-stock 仍可阻止最终下单。[1] 应保留已批快照并核验可用性，不能静默重算已批 PO，或声称批准价就锁住库存。

### Q3：批准后，Agent 能自动走完 checkout 吗？

仅按文档支付/config 路径和真实付款权。Adobe offline PO 可在必要审批后自动转换；online details 在批准后录入。所引最新 approval-rule 指南列 PayPal Express/Braintree，不代表任意 online provider 都支持。[1][2]

Flow guide 要求 in-context checkout，不支持 out-of-context；并列明 gift card/store credit/reward points 与 online PO payment 混用不支持。这是产品路径限制，不应换 UI 绕过批准。[1]

Shopify draft submission 初始未付款，商户审核后才走支持的订单/付款。[3] 套餐也应准确：Basic/Grow/Advanced 最多三项 active B2B-market catalog assignments，direct company/location catalogs 与 advanced payments 为 Plus-specific。[4] 本文不研究支付方式展示或凭据复用。

结果不明时对账原 PO/draft 和最终订单，再决定是否再次 place。订单、真实支付、履约独立读取；payment terms 或离线订单生成不是已收现金回执。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[员工让 Agent 批发采购用品] --> B{需要哪方批准}
    B -->|买方公司预算| C[Adobe B2B PO 或获准外部采购流程]
    B -->|卖方条款审核| D[Shopify checkout-to-draft 商户审核]
    B -->|两者都要| E[买方与卖方控制分开]
    C --> F[核验实际 role rule 和获批条款]
    D --> F
    E --> F
    F --> G[核验产品可用性及支持支付路径]
    G --> H[获准最终订单放置]
    H --> I[独立订单 支付 履约回执]
```

```mermaid
flowchart LR
    U[买方员工] --> A[购物 Agent 建议]
    A --> B[买方控制面<br/>Company Role Budget PO approval]
    A --> S[卖方控制面<br/>Company location Draft Terms acceptance]
    B --> D[Adobe B2B PO workflow<br/>批准后支持的最终放单]
    S --> H[Shopify B2B draft workflow<br/>商户审核后订单付款]
    D --> P[数据面<br/>最终订单和实际付款人操作]
    H --> P
    P --> R[Invoice Payment Fulfillment evidence]
    R --> L[商业对账]
    L --> B
    L --> S
```

```mermaid
sequenceDiagram
    participant U as 员工
    participant A as 购物 Agent
    participant B as 买方审批
    participant S as 卖方平台
    participant P as 付款人
    U->>A: 购买准确批发商品
    A->>B: 公司角色 预算和建议条款
    B-->>A: 必需批准或真实自动批准事实
    A->>S: 支持的 PO 或 draft 提交
    S-->>A: PO/draft 状态，不是资金回执
    A->>S: 核验快照 可用性和商户审核
    A-->>P: 必要时完成支持的付款步骤
    P->>S: 获准付款或约定离线条款
    A->>S: 读取原最终订单与支付结果
    A-->>U: 买方批准 卖方审核 订单 资金分开
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Adobe Commerce B2B company POs | 原生买方 company-role/rule 控制 | 自动批准不同于人工审；快照价不同于当前库存 | 公司启用 B2B，支持的支付/checkout 路径 | Commerce/B2B 合同、role/rule、审批和最终放单 |
| Adobe offline PO payment method | 记录约定离线支付/编号 | 不是 B2B 审批功能，订单可仍未收款 | Adobe Commerce/Magento Open Source 配置 | 支付管理、应收和对账 |
| Shopify B2B checkout-to-draft | 商户确认前审核 B2B 订单 | 卖方审核不是买方预算审批；初次未付款 | 支持套餐 core B2B；direct catalogs/advanced payments 有别 | 套餐/apps、买方审批集成、商户审核和付款 |
| Agent 加外部采购审批 | 同时连接买方治理和卖方流程 | 团队负责主体/条款绑定、状态映射和重复放单恢复 | 买方采购和卖方 commerce 各自权威 | 模型、适配器、审批状态、异常与财务 |

未核验数字厂商费或通用 `official_list_price`。一方审批 UI 不代替另一方商业权限。

## 5. 指标计划与可视化学习

计划案例：offline PO 名称但无 workflow、无规则仍显示 submitted、sole-approver 自动批准、多位 required approvers、价格已批但缺货、不支持 online path、卖方 draft 审过但买方未批、最终放单未知。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 正确买卖双方批准与最终订单范围 | `null` | `not_measured` |
| 获准订单完成、重复订单、P95 | `null` | `not_measured` |
| 统一每已批采购价格 | 未核验 | 不是 `official_list_price` |
| 案例与运营预算 | 架构示意 | `synthetic` |

`C_purchase = 模型/cart + 公司 role/rule + 买方批准 + 卖方审核 + 支持的付款放单 + 对账`。获批 PO、卖方确认 draft、最终订单、已收款分别统计。

[交互 H5](../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/study.html) · [SVG](../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/index.html)。

## 6. 商业上线检查表

- [ ] 区分 offline PO 编号/支付与公司审批 workflow。
- [ ] 买方经理、员工、卖方审核、付款人身份分开。
- [ ] 核验实际 B2B edition/company/plan 配置。
- [ ] 读取有效 roles、条件和真实审批历史。
- [ ] Banner/autoapproved 不冒充另一位人工审查。
- [ ] 保留已批 PO 快照并校验当前库存。
- [ ] Create-PO 与最终 place-order 操作分开。
- [ ] 核验 online/offline、in-context 支付支持。
- [ ] 不绕过不支持 checkout 或混合支付限制。
- [ ] Shopify seller review 与 buyer approval 另记。
- [ ] 再次最终放单前对账原 PO/draft。
- [ ] 最终订单、现金/条款、履约分别核验。

### 官方证据

1. [Adobe B2B PO 流程与支付限制](https://experienceleague.adobe.com/en/docs/commerce-admin/b2b/purchase-orders/purchase-order-flow)
2. [Adobe approval rules，12 月 20 日更新](https://experienceleague.adobe.com/en/docs/commerce-admin/b2b/purchase-orders/account-dashboard-approval-rules)
3. [Shopify company/location checkout-to-draft](https://help.shopify.com/en/manual/b2b/checkout-and-orders/checkout-settings.md)
4. [Shopify 当前 B2B plan features](https://help.shopify.com/en/manual/b2b/getting-started/plan-features.md)
5. [Adobe PO functions 与不同放单操作](https://experienceleague.adobe.com/en/tools/commerce-storefront/dropins-b2b/purchase-order/functions/)
6. [Adobe placeOrderForPurchaseOrder 最终订单](https://developer.adobe.com/commerce/webapi/graphql/schema/b2b/purchase-order/mutations/place-order)

AI 辅助综合，未真实测试角色、审批或付款。买方采购、卖方 commerce 和支付负责人须核验部署规则。

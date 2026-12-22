# B2B结账定金：提交复核、定金收妥与尾款到期是不同状态

[English](b2b-deposit-review-payment-term-collection-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/b2b-deposit-review/index.html)

## ① 摘要：结账展示定金，不代表已经收到

**Shopify company location若设置为提交草稿待复核，结账显示定金但不会立即capture。** 商家需复核确认，再用支持的扣款、invoice或核实后手工收款记录路径。尾款付款条款也不会自行保证到期收妥。[S1][S2][S3]

**合成案例：**批发商要求零售客户的季节性订单满足已批准定金条件后才释放，尾款按协议到期。智能体准备条款并说明真实状态。本研究未提交订单、扣卡、登记付款、发送发票/邮件或创建Flow workflow。

本题是**卖方B2B定金资格及复核/收款顺序**，不是消费者预售、银行异步结算或买方ERP供应商预付款应用。官方一手正文访问日期为**2026-12-23 BJT**。S1/S2明确要求定金功能使用**Shopify Plus**；S3的存卡要求**Shopify Payments**及对应客户/地点权限。不能把某项前提推广到全部B2B功能，也不以抓取日期宣称首发。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标均为`null`。架构就绪研究，不是实测模型benchmark。

## ② Q1 / Q2 / Q3：条款、复核、付款证据与发货政策独立

### Q1：定金按什么算，尾款何时到期？

S1支持company location或草稿订单条款；定金先付，其余按实际条款。Net期从订单placed起算；普通“due on fulfillment”指全部商品履行完成，固定日期可用于单独草稿订单。

**S2明确说草稿定金按订单subtotal百分比，不含税与运费。** 不能拿grand total乘定金比例冒称文档规则。保留货币、折扣口径，读取原生要求的定金与尾款金额。

S4动态条款教程用cart total作条件，但资格门槛不是定金计算基数；它区分`FULFILLMENT_CREATED`与`ORDER_FULFILLED`，不能把逐批与整单到期合并。该教程未固定版本，上线前核实际Function API版本、账户资格及operation支持。教程比例、日期、门槛只是示例，不是强制政策或价目。

### Q2：复核结账、手工支付和存卡怎样影响收款状态？

要求复核的company location提交的是**draft**。S2说明商家Create order或客户收到invoice后提交付款前，订单尚未完成；S1/S3说明复核结账选择定金/卡不会立即扣款。复核接受与实际定金收款分开。

普通定金收款中，S1说明成功capture后为`Partially paid`；手工方法在商家记录已收付款前为`Payment pending`。后台记录不是独立银行到账证明；声称已付或按商家政策放行前需核外部回执。

S3说明客户向company location存卡，有该地点权限的客户可使用/管理。商家员工还需相应权限，草稿扣款有专属权限。存卡不是给智能体无限支出授权。实际扣款必须绑定已批准订单、金额、客户/地点及当前策略；研究和模型上下文不处理卡信息。

S3还说明删除地点存卡会阻止未来订单使用，但原先用该卡下的既有pending订单仍可能可扣。不能承诺删除存卡会取消既有义务或阻止一切旧订单扣款；授权争议交商业负责人，不虚构撤销语义。

### Q3：到期日一到就会自动收尾款吗？

仅付款条款不会。S1/S3说明存卡不会单因到期自动扣。S3另描述**配置好的Shopify Flow**，使用schedule due触发器及B2B存卡扣款action。区分“到期”“自动化已配且触发”“尝试扣款”“真实结果”。

买家可在客户账户中于到期前或到期后付款；overdue显示不证明扣款失败，也不是新同意。另行授权扣款前应重读余额及已有付款，防止买家先付后又扣。自动化与客户自助是并发路径。

商家发货释放规则应明确。Due on fulfillment本来就可能允许信用敞口，定金后才放行是商业选择，不是所有Shopify订单的统一要求。不能收到定金就把整单标已付，也不能为触发到期而假标履行完成。实际草稿/通知模板需核验但不发送；S1提醒定制invoice模板可能需更新定金展示。

## ③ 三幅图：定金资格、独立台账及授权收款

逻辑角色使用文本，不虚构厂商图标。

### 决策树

```mermaid
flowchart TD
    A["B2B定金及尾款订单"] --> B{"Plus资格与条款已批准？"}
    B -->|否或未知| H["复核或支持的替代，不承诺定金功能"]
    B -->|是| C{"结账需提交复核？"}
    C -->|是| D["Draft及显示定金，未立即收款"]
    C -->|否| E["受支持定金支付路径"]
    D --> F["商家批准及独立授权收款"]
    E --> G["读取真实定金结果"]
    F --> G
    G --> I{"释放政策满足？"}
    I -->|否| J["Hold或显式信用决策"]
    I -->|是| K["授权履行，跟踪尾款及实际到期事件"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["商业控制面"]
        A["智能体条款方案"] --> P["商家信用、定金及释放政策"]
        P --> R["授权company location及准确订单批准"]
    end
    subgraph DP["订单及收款数据面"]
        R --> D["Checkout或待复核草稿"]
        D --> T["实际定金与付款schedule"]
        T --> C["支持的扣卡、自助付款或手工记录"]
        C --> L["付款台账及外部到账证据"]
        L --> F["按政策履行"]
        F --> S["真实到期事件"]
        S --> W["已配置收款自动化或负责人操作"]
        W --> C
        L --> E["尾款及ERP对账"]
        T --> E
    end
```

### 授权、定金与尾款时序

```mermaid
sequenceDiagram
    participant B as 授权企业买家
    participant A as 智能体及策略服务
    participant O as 订单适配器
    participant M as 商家审批人
    participant P as 付款台账
    B->>O: 用company location提交checkout
    O-->>A: 待复核草稿、显示定金及真实条款
    A->>M: 准确订单、subtotal基数、条款及释放策略
    M->>O: 批准支持的订单确认
    M->>O: 独立授权定金收款或核实手工记录
    O-->>P: 真实付款结果，不是定金显示
    P-->>A: 已付部分与尾款
    A->>O: 应用获批履行策略
    opt 后续到期且已配置收款权限
        A->>P: 重读余额与买家中途付款
        A->>O: 支持且获授权的尾款收取
        O-->>P: 真实尝试及付款结果
    end
```

## ④ 比较矩阵：定金政策不是通用已付标志

| 机制 | 适配 | 集成 | 风险/前提 | 生态边界 | 成本依据 |
|---|---|---|---|---|---|
| Company-location定金 | 常规批发预付要求 | 实际地点条款及定金结果 | Plus；到期与释放政策独立 | Shopify B2B商业配置 | 计划、支付及运营条款 |
| 带定金待复核draft | 接单前商家批准 | 草稿身份、确认及单独收款 | 显示定金未capture | 商家复核workflow | 复核与例外工作量 |
| 手工定金支付 | 支持的外部支付路径 | 核实到账才记录，并对账 | 记录前pending；记录不是银行证明 | 商家/银行对账 | 银行条款及cash application |
| B2B存卡 | 支持的本单/后续扣款 | Shopify Payments及地点/客户/员工权限 | 到期不自动扣；删除有旧单边界 | 支付方式与商业授权分开 | 处理费、访问治理及支持 |
| 已配置schedule-due Flow | 获批尾款自动收款 | 真实trigger/action及结果 | 到期/触发/尝试/已付分离，客户可并发付款 | Workflow执行，不是授信 | 配置、监控及恢复 |
| 动态付款条款 | 条件化合格checkout | 固定Function版本及事件语义 | 门槛不等于定金基数；逐批不同整单 | Checkout定制 | App/集成及政策治理 |

## ⑤ 成本收益：收真实尾款，不再扣一遍原订单毛额

[七卡就绪报告](../reports/2026-12-22-commerce-selection/b2b-deposit-review/index.html)保留`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有测收款、信用损失减少或结账转化。

- `草稿定金基数 = 文档所述不含税与运费的订单subtotal`；用原生金额及舍入，不假定grand total。
- `可收尾款 = 实际付款与调整后的原生未付余额`，获批操作前重读。
- `C_total = 适用Plus及支付条款 + 复核工作 + Function或Flow集成 + 到账对账 + 收款例外 + 信用敞口`。
- `B_net = 核实避免的工作及错误 - 增量成本 - 核实损失`；不虚构ROI或性能条。

**官方价目：**未验证数字化Shopify计划、支付、App或银行费表。文档示例定金率/门槛不是费率，也不是本合成企业已批准政策。金额、量、信用损失及人工时长未指定，不等于零。

## ⑥ 上线清单与官方来源

- [ ] 核验Plus定金资格及实际商家配置。
- [ ] 将客户和company location绑定正确订单。
- [ ] 取得商家授信、定金与释放政策权限。
- [ ] 区分待复核draft与已接受订单。
- [ ] 不将显示定金/选卡报告为收款。
- [ ] 草稿定金按subtotal，不含税和运费。
- [ ] 读取原生定金、尾款及币种舍入。
- [ ] 区分net、固定日、逐批及整单事件。
- [ ] 到期、扣款配置及真实结果分别记录。
- [ ] 手工支付先核到账再记录或报已付。
- [ ] 核验Shopify Payments及存卡权限。
- [ ] 删除存卡时准确说明既有订单边界。
- [ ] 后续扣款前重读买家中途付款。
- [ ] 核验Function/Flow实际支持，本研究不创建workflow。
- [ ] 复核定制invoice定金模板但不发送。
- [ ] 发货按显式政策，不操纵已付/履行标签。

官方一手正文访问日期：**2026-12-23 BJT**。

- **S1** [B2B付款条款与定金](https://help.shopify.com/en/manual/b2b/checkout-and-orders/payment-terms.md)：Plus资格、定金/复核状态、手工方法、到期和通知注意事项。
- **S2** [B2B草稿订单](https://help.shopify.com/en/manual/b2b/checkout-and-orders/draft-orders.md)：真实完成、草稿定金subtotal基数与复核配置。
- **S3** [B2B存卡](https://help.shopify.com/en/manual/b2b/checkout-and-orders/vaulted-cards.md)：Shopify Payments、地点权限、到期不自动扣、配置Flow及删除边界。
- **S4** [动态付款条款](https://shopify.dev/docs/apps/build/checkout/payments/payment-terms)：门槛与定金区别、事件语义及Function定制；未经核验的固定版本部署不自动继承教程支持。

AI辅助原创架构综合。商家信用、财务及履行负责人批准实际条款及动作；本研究未执行。

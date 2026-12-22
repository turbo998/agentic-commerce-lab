# B2B供应商预付款：已过账预付、发票应用与新付款授权分开

[English](b2b-vendor-prepayment-application-import-blocking-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/vendor-prepayment-application/index.html)

## ① 摘要：最终发票继续自动处理，不证明预付款已成功应用

**预付款应用是独立取证的会计分配，不是发票匹配或新汇款。** Dynamics 365 Finance区分PO关联的prepayment invoice与prepayment journal voucher。导入发票自动化还分别配置是否自动应用预付，以及应用失败是否阻断后续自动化。[S1–S3]

**合成案例：**零售商预付供应商季节性包装采购款，较小的首批交付发票经集成导入。智能体不能因发票流程继续就再次付毛额，也不能未经批准改控制项来“解除阻塞”。

本题是**供应商预付应用与导入失败策略**，不是早付现金折扣、消费者定金或通用应付扣款/导出。未创建或修改PO、日记账、付款、发票、workflow或配置。

官方一手正文访问日期为**2026-12-23 BJT**。资料描述D365 Finance配置与不同录入路径；更新metadata不是首发/GA公告。需核实际租户版本、feature、法律实体、posting profile与许可。不据此宣称通用费用、SLA或生产成绩。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标均为`null`。架构就绪研究，不是实测模型benchmark。

## ② Q1 / Q2 / Q3：预付单据不自动证明付款或收货匹配

### Q1：PO预付发票与prepayment journal voucher等价吗？

不等价。S1的PO方法先定义预付值、过账预付发票、实际付款并结算，再将已结算预付款应用至标准发票，支付批准后的剩余应付。只有已过账预付发票，不证明定金已付。

Journal voucher方法把付款标为prepayment，使用配置的posting profile；它不提供相同PO级预付跟踪，但可以将已过账预付标记用于PO结算。不能把PO应用字段及跟踪保证复制到journal路径。

S1说明一个PO只能挂一份预付定义；需要多笔预付时使用文档描述的journal方法，不虚构多个PO定义表示里程碑。税、账户与财务维度按各自配置和辖区规则复核；本文不是会计意见。

### Q2：为什么较小的首张导入发票可能需要人工分配？

S2说明导入自动化按PO号寻找对应预付，合格时新增应用行。一个PO多张发票时，预付应用至**首张相关导入发票**，不保证是业务日期最早或余额最大的一张。预付超过发票金额时自动应用失败，需要人工处理，不能假定会自动按最大可用金额部分分配。

一张发票涉及多个PO时，可应用相关各PO的预付。保留法律实体、vendor、PO、预付、标准发票与应用身份；导入顺序确实影响处理。

S2说明应用行**不参加invoice matching**，所以不证明包装已收到、价格/数量正确或三方匹配完成。收货/服务证据独立匹配，单独批准付款前读实际剩余应付。

S1的`Prepayment application policy`针对手工创建最终发票，明确说data entity发票不使用该策略；S2/S3另描述**导入发票自动化的独立开关**。它们不是一个万能“Automatic”开关，应按实际入口与适用配置核验，不能将页面混为一谈。

### Q3：切换Include in automated processing只是无害重试吗？

未必。S2/S3区分**自动应用**和**应用失败阻断后续流程**。启用阻断时，失败发票保持pending/blocked直至处理；不阻断时后续自动化可继续，预付仍可在settlement时应用。Workflow继续不证明应用成功，也不证明可安全付毛额。

S2描述暂时移出自动化以手工应用预付，再重新纳入；也描述显式**手工bypass**：重新纳入并确认忽略已有预付，会在automation history写入bypass。智能体不能把这个选择说成普通刷新。任何例外都需财务负责人批准，并记录为何仍未应用预付。

S1区分撤销预付**应用**与撤销原**付款结算**。标准发票已应用后，付款settlement reversal受限；文档支持的application reversal可让预付应用于另一发票。两者都不是供应商现金退款。应读真实voucher/应用余额，选择受支持且单独获批的路径，不为修复标签而发补偿汇款。

## ③ 三幅图：预付方法、会计架构与授权处理

逻辑角色使用文本，不虚构产品图标。

### 决策树

```mermaid
flowchart TD
    A["有潜在预付的供应商发票"] --> B{"PO预付发票还是journal方法？"}
    B --> C["读取真实付款、settlement与待应用余额"]
    C --> D{"手工录入还是导入？"}
    D -->|手工| E["核手工应用策略"]
    D -->|导入| F["核独立导入应用与失败阻断配置"]
    E --> G{"合格分配实际应用成功？"}
    F --> G
    G -->|是| H["读真实应用，独立匹配收货"]
    G -->|否或未知| I["财务例外，不静默bypass或再付毛额"]
    H --> J["仅批准真实剩余应付"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["采购财务控制面"]
        A["智能体分配方案"] --> P["法律实体、供应商、PO及预付权限"]
        P --> F["财务批准应用或例外"]
    end
    subgraph DP["会计数据面"]
        O["PO及预付定义"] --> V["预付发票"]
        V --> S["真实已付已结算预付"]
        J["Prepayment journal路径"] --> S
        I["标准供应商发票及导入来源"] --> X["受支持应用处理"]
        S --> X
        F --> X
        X --> L["应用台账与预付余额"]
        I --> M["独立收货及发票匹配"]
        L --> R["剩余应付对账"]
        M --> R
        R --> B["单独授权付款及银行证据"]
    end
```

### 授权与应用时序

```mermaid
sequenceDiagram
    participant A as 智能体
    participant D as D365适配器
    participant F as 财务负责人
    participant L as 应用台账
    A->>D: 读发票来源、PO、预付付款结算及控制
    D-->>A: 首张相关导入发票与真实可用预付
    alt 自动应用成功
        D-->>L: 原生应用行及余额
    else 预付超过首票或其他失败
        D-->>A: 原生失败与真实阻断或继续状态
        A->>F: 分配例外、剩余应付及证据
        F->>D: 批准支持的手工应用或显式例外
        D-->>L: 真实应用或bypass记录，不假定成功
    end
    A->>D: 读独立收货匹配及当前剩余应付
    A-->>F: 分别说明预付应用、收货与应付
    Note over A,F: 新付款或供应商退款需要独立授权
```

## ④ 比较矩阵：选择实际预付方法及发票入口

| 机制 | 适配 | 集成 | 风险/前提 | 生态边界 | 成本依据 |
|---|---|---|---|---|---|
| PO预付发票 | 需要PO级跟踪的供应商定金 | PO定义、预付发票、真实付款settlement、最终应用 | 过账不等于已付；单一PO定义；撤销限制 | D365采购/AP科目与维度 | 许可、配置及财务运营 |
| Prepayment journal voucher | 无同样PO发票跟踪或多笔预付需要 | Prepayment标志、posting profile及settlement | 不是PO发票跟踪契约；税单独判断 | AP/AR journal框架 | 过账控制与对账 |
| 手工最终发票应用 | 财务手工建票并配置应用策略 | 已结算预付及手工入口策略 | 不能假定该策略控制data entity导入 | AP录票workflow | 复核及分配 |
| 导入发票自动应用 | 合格PO预付匹配导入发票 | 独立导入开关、PO查找与首票处理 | 超额可能失败；应用行不参与matching | 发票导入与AP自动化 | 集成及例外工作量 |
| 失败阻断/显式bypass | 管理未解决应用例外 | 阻断配置、真实history及负责人批准 | 继续/bypass不是已应用，避免重复毛额付款 | Workflow治理，不动资金 | 财务复核及审计 |

## ⑤ 成本收益：应用已有预付，不是新增节省或现金支出

[七卡就绪报告](../reports/2026-12-22-commerce-selection/vendor-prepayment-application/index.html)保留`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。导入顺序、超额预付及撤销只规划，未执行。

- `剩余可应用预付 = 原生已结算预付 - 净有效应用`，按受支持voucher/应用余额及撤销核对，不重复减已撤销应用。
- `剩余应付 = 有效预付应用及其他结算后的原生标准发票余额`，不默认使用导入毛额。
- `应用现金流 = 分配动作本身没有新增汇款`；银行付款/退款证据独立。
- `C_total = 适用D365条款 + 过账及导入配置 + Matching集成 + 应用对账 + 例外复核 + 审计`。
- `B_net = 核实避免的工作及重复付款 - 增量成本 - 核实损失`；未实测自动化率或财务收益。

**官方价目：**未验证数字化D365、集成或支付费用表。合成发票金额、业务量与任务时长均未指定，不推定零费用、定金百分比或商业保证。

## ⑥ 上线清单与官方来源

- [ ] 识别实际法律实体、vendor、PO及标准发票。
- [ ] 区分PO预付发票与journal voucher。
- [ ] 核验真实付款settlement，不只看预付已过账。
- [ ] 读取原生待应用余额及既有应用。
- [ ] 建模多阶段预付前检查PO单一定义限制。
- [ ] 保留发票手工/导入来源及处理顺序。
- [ ] 手工应用策略与导入开关分开核验。
- [ ] 检测首张相关导入发票上的超额预付。
- [ ] 独立匹配收货、价格与数量，不用应用行替代。
- [ ] 读取失败阻断配置及真实automation history。
- [ ] 不靠切换自动化掩盖或静默跳过例外。
- [ ] 显式bypass必须有负责人批准和可见记录。
- [ ] 独立批准付款前读真实剩余应付。
- [ ] 区分应用撤销与付款settlement撤销。
- [ ] 不把两种撤销当供应商现金退款。
- [ ] 核实际版本、feature、posting profile及合同费用。

官方一手正文访问日期：**2026-12-23 BJT**。

- **S1** [Prepayment invoices versus prepayments](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/prepayments-invoices-vs-prepayments)：方法差别、真实settlement、手工策略、单PO定义与不同撤销。
- **S2** [自动应用供应商预付](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/apply-prepymnts-overview)：按导入顺序应用、超额失败、排除matching及显式bypass。
- **S3** [供应商发票自动化配置](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/vnd-invoice-set-up-options)：独立应用/阻断控制、workflow前提及纳入状态。

AI辅助原创架构综合。采购、财务及会计负责人批准真实分配、例外和付款；本研究未执行。

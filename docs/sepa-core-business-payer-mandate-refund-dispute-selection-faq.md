# 企业买家SEPA扣款：企业账户不等于SDD B2B方案

[English](sepa-core-business-payer-mandate-refund-dispute-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/sepa-core-servicing/index.html)

## ① 摘要：Stripe企业买家扣款仍适用Core退款与争议契约

**Stripe明确支持企业及个人账户的SEPA Direct Debit Core，不支持SEPA Direct Debit B2B scheme。** “B2B客户”不会自动消除Core退款权，也不产生B2B方案终局性契约。这与SEPA Instant信用转账或泛称pay-by-bank不同。[S1][S2]

**合成案例：**SaaS供应商从零售企业账户收欧元发票款，之后客户要求服务补偿，同时可能向银行提出争议。智能体核mandate、原付款、退款及争议，不承诺卡式证据抗辩，也不无协调再发一份credit。本研究未操作mandate、扣款、退款、争议回应或客户消息。

官方一手正文访问日期为**2026-12-23 BJT**。S1要求账户批准/验证、支持商家/客户地区、EUR presentment及适用行业/交易限制。加入方案不等于所有provider/账户准入，不宣称新发布、GA、费用或SLA。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标均为`null`。方案期限是法律/运营契约事实，不是性能实测。

## ② Q1 / Q2 / Q3：方案、mandate可用性与资金是不同事实

### Q1：Core、B2B与企业用Core有什么区别？

European Payments Council描述两套SDD方案。B2B专供企业付款方，对PSP是可选支持，mandate检查/退款规则不同，不代表每家企业都必须或可以使用。[S2]

Core中，EPC说明扣款后**八周**内可无理由要求退款，未经授权扣款可在**13个月**内申请。Stripe的Core售后说明保留这些期限，企业账户也仍用Core。不能只凭公司身份选“无退款”B2B假设。

Stripe说明SEPA Direct Debit没有manual/partial/multiple capture模型。不能将卡的授权/请款控制搬来，假定可等履行后再capture银行扣款。用真实processing/settlement与单独批准的信用/履行策略。本研究不执行付款或评估保护机制。

### Q2：active multi-use mandate能证明已付、最终或无限商业授权吗？

不能。S3中`active`表示可发起付款，`inactive`不可用于未来付款，`pending`尚未确定。Single/multi-use描述付款许可范围，不是发票余额、买方采购批准或服务交付证明。

扣款绑定实际creditor/账户、已接受mandate、payment method、客户及获批义务。沿成熟托管/provider路径，不把银行账号放进智能体prompt。EPC说明creditor保留原mandate及变更/取消证据责任；实际provider/法律分工另行复核。

S1说明争议可能使multi-use mandate失效。争议后查真实status，inactive时重新取得acceptance，不静默重试旧mandate。新active也不清除旧争议或自动证明新商业义务。

Stripe未公布客户联系银行到provider创建争议的固定时长。因此本地当前没有争议，不证明银行端没有在途争议。

### Q3：为什么主动退款不保证避免双重credit？

S1说明SEPA退款是**独立银行入账**，不是原扣款reversal，而且不能取消。它建议原款完全settled后再退并与客户协调；实际Refund对象/事件核终态，创建不代表到账。

Stripe与Adyen都提醒：商家退款后仍可能发生银行chargeback，导致客户收两笔。应用本地refund/dispute锁可减少本地智能体重复动作，但**锁不住客户银行，也不能保证跨方案互斥**。原扣款、商家退款及银行争议分别记账；并发/未知转售后复核，不自动再退。

S1/S4说明没有卡式商家提交证据/申诉流程。不能承诺把已接受mandate证据交Dashboard/Disputes API就能representment获胜。与客户另行商定归还款项时，需要获授权的**新付款**，不是撤销已终局银行争议；Stripe说明dispute fee不返。

原生reason code不扩写：S4说明因隐私某些详细原因可被通用码替代。通用reason不证明欺诈、余额不足或客户不当行为。保留未知与真实售后契约。

## ③ 三幅图：方案分流、售后台账及授权处理

逻辑角色不使用虚构厂商图标。

### 决策树

```mermaid
flowchart TD
    A["企业买家欧元银行收款"] --> B{"真实支付产品及scheme已核验？"}
    B -->|否| H["复核账户和scheme，不宣称最终"]
    B -->|Stripe SEPA Direct Debit| C["Core，企业账户也相同"]
    B -->|其他provider| D["核实际Core/B2B支持及合同"]
    C --> E["读mandate、原付款及商业义务"]
    D --> E
    E --> F{"退款或银行争议在途/未知？"}
    F -->|是| G["协调独立台账及售后复核"]
    F -->|否| I["受支持且独立授权的扣款或退款"]
    G --> J["不承诺卡式申诉或锁住银行"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["商业控制面"]
        A["智能体售后方案"] --> P["已批准义务、scheme及动作权限"]
        P --> O["客户及财务负责人复核"]
    end
    subgraph DP["银行扣款售后数据面"]
        M["接受记录及当前mandate状态"] --> D["原扣款生命周期"]
        O --> D
        D --> L["付款及settlement台账"]
        L --> R["独立批准商家退款"]
        B["客户银行"] --> C["独立银行争议"]
        C --> L
        R --> E["退款及双重credit对账"]
        C --> E
        E --> X["支持及获批新解决路径"]
        C --> M
    end
```

### 授权与退款争议时序

```mermaid
sequenceDiagram
    participant A as 智能体
    participant F as 财务负责人
    participant P as Provider适配器
    participant B as 买家银行
    A->>P: 读真实Core、mandate、扣款退款与争议
    A->>F: 售后请求、settlement及并发credit未知项
    F->>F: 通过批准流程与客户协调
    opt 独立批准已settled付款退款
        F->>P: 受支持商家退款
        P-->>A: 真实Refund状态
    end
    opt 银行独立争议发生
        B-->>P: 银行退款或chargeback结果
        P-->>A: 原生争议与可能mandate变化
        A->>P: 重读原款、退款及mandate
        A-->>F: 独立credits及未解决敞口
    end
    Note over A,F: 本地锁不能阻银行动作，任何新付款另授权
```

## ④ 比较矩阵：先认scheme，再设计售后自动化

| 机制 | 适配 | 集成 | 风险/前提 | 生态边界 | 成本依据 |
|---|---|---|---|---|---|
| Stripe SDD Core企业买家 | 合格企业发票EUR扣款 | 获批能力、接受mandate与真实生命周期 | 不是SDD B2B，Core权利仍在 | Stripe支持Core轨道 | 账户价目、运营与损失 |
| 支持PSP的SDD B2B | 合格企业及真实B2B协议 | PSP支持、mandate确认及方案合同 | PSP可选，Stripe S1不提供 | EPC B2B，不是公司名称标志 | PSP真实条款及集成 |
| Active multi-use mandate | 支持的重复扣款 | 当前mandate/方式/客户映射 | 可发起，不是已付或无限授权 | 授权记录 | 同意运营及保留 |
| 商家SEPA退款 | 核settlement后批准credit | 独立Refund对象及终态 | 不能取消，不阻独立银行入账 | Provider退款与银行争议分开 | 退款条款及双credit敞口 |
| 银行争议售后 | 反映银行Core退款/chargeback | 原生reason、事件及mandate重读 | 无卡式证据申诉；原因可能有限 | 银行决定及客户协商 | 争议款、费用及复核 |
| 本地售后协调器 | 防本地重复自动动作 | 原付款共享台账及准确权限 | 不能锁外部银行，不保证无双退 | 应用治理 | 监控、支持及对账 |

## ⑤ 成本收益：退款权期限不是损失率实测

[七卡就绪报告](../reports/2026-12-22-commerce-selection/sepa-core-servicing/index.html)保留`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有测扣款成功、争议发生率、恢复率或到账时长。

- `客户credits = 真实成功商家退款 + 真实银行争议入账`，按原扣款和真实settlement对账，不假定互相取消。
- `净收款 = 原生已收 - 实际退款 - 实际争议 - 实际适用费用`，未定项保留未知。
- `C_total = 适用provider条款 + Mandate及义务控制 + Settlement监控 + 售后复核 + 对账 + 核实credit损失`。
- `B_net = 核实避免的工作及本地重复动作 - 增量成本 - 核实损失`；不虚构ROI。

**官方价目：**未验证数字化SEPA费表。S1说明dispute fee依settlement币种不同，银行争议后另行商定还款也不返该费。实际账户价格、用量及损失未知，不归零。八周/13个月是scheme事实，不是延迟条或收益预测。

## ⑥ 上线清单与官方来源

- [ ] 记录实际scheme，不仅记B2B/B2C身份。
- [ ] SDD扣款与SEPA Instant转账分开。
- [ ] 核provider批准、国家、币种、行业及限额。
- [ ] 不承诺Stripe提供SDD B2B scheme。
- [ ] 保留已批准义务与接受mandate映射。
- [ ] 未来使用前读active/pending/inactive。
- [ ] 可发起与已付/settled/最终分开。
- [ ] 不将卡manual capture套SDD。
- [ ] 争议后重读mandate状态。
- [ ] 保留买家权利及scheme期限。
- [ ] 核settlement后才作支持的退款决定。
- [ ] 读Refund真实状态，不把创建当到账。
- [ ] 商家退款与银行credit分别跟踪。
- [ ] 不宣称本地锁能阻银行争议。
- [ ] 不提供卡式申诉，不扩写通用reason。
- [ ] 任何新付款独立授权；未做客户/银行操作。

官方一手正文访问日期：**2026-12-23 BJT**。

- **S1** [Stripe SEPA Direct Debit](https://docs.stripe.com/payments/sepa-debit)：仅Core、资格、退款争议、mandate重验与未固定争议到达时长。
- **S2** [EPC SDD概览](https://www.europeanpaymentscouncil.eu/what-we-do/sepa-direct-debit)：Core/B2B差别、退款权与mandate责任。
- **S3** [Stripe Mandate对象](https://docs.stripe.com/api/mandates/object)：实际可用状态及单次/多次范围。
- **S4** [Adyen SEPA chargebacks](https://docs.adyen.com/risk-management/chargeback-guidelines/sepa-chargebacks/)：退款后独立银行动作、无dispute management及有限/通用reason。不从售后页推定Adyen全部账户准入。

AI辅助原创架构综合。支付、法务及财务负责人复核真实scheme条款与售后权限；本研究未执行。

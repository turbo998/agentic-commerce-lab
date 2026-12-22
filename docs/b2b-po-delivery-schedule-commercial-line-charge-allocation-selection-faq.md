# B2B交付计划：拆分PO行可能同时改变数量与附加费总额

[English](b2b-po-delivery-schedule-commercial-line-charge-allocation-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/po-delivery-charge-scope/index.html)

## ① 摘要：原commercial line变header，收货开票按delivery lines

**D365交付计划将原订单行改为商业header，收货/发票按delivery lines处理。** 修改交付行数量会更新header合计；另一个独立选择是把固定gross charge复制给每次交付，或按数量分摊原附加费，两者合计可能不同。[S1][S2]

**合成案例：**零售企业在一份已批准采购数量下，分不同日期/地点购入季节性门店包装。智能体只提议调期，不扩大采购，不能重复计header数量或静默倍增供应商收费。

本题是**PO交付行身份、数量守恒及附加费分配选择**，不是数量阶梯资格、采购协议call-off或通用PO版本acknowledgment。未操作PO、交付计划、收货、发票或供应商消息。

官方一手正文访问日期为**2026-12-23 BJT**。S1使用demo数据演示，S2描述订单模型；不能据此认定当前许可价、上线日期、全部租户开启或SLA。需核实际D365 SCM配置、角色、单位、charge code和PO批准流程。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标均为`null`。架构就绪研究，不是实测模型benchmark。

## ② Q1 / Q2 / Q3：排程修改不是自动数量中性

### Q1：原商业行和全部交付行应一起求采购数量吗？

不应。S1/S2说明原行变成**Order line with multiple deliveries**，充当header；delivery lines承载真实数量、日期、运输方式及storage dimensions，并用于收货/开票及相应打印单据。

对账需把每条delivery line映射原commercial header及批准义务，不能把parent与children当两份采购量或收入/成本承诺。单据只显示交付行不显示header符合模型，不代表原协议消失。

交付计划可变化日期、数量、运输方式、site/warehouse；这些属于商业/运营范围，不是装饰标签。拆分提案保留supplier、legal entity、产品、单位及当前原生行身份。

### Q2：改child数量为何可能扩大已批准采购？

S1/S2说明commercial line自动更新为**全部delivery quantity之和**。Parent不是不可变预算上限。仅调期的方案应在前后校验同单位子行之和仍等于已批准量。

供应商要求加货或变更交付范围时，应把真实数量/金额变化走适用PO批准。不能靠旧header值自动约束智能体对子行的更改；原生update成功仍可能未经商业授权。

S2说明有适用trade agreement总单折扣时，交付拆分仍保留该资格；不是通用折扣保证，实际协议、产品/数量/单位/日期条件及原生价格仍须核。总件数不变也不证明净成本不变。

### Q3：Copy gross amounts与Allocate to delivery lines有何不同？

S1明确区分：**Copy gross amounts**把原charge金额复制到每条交付行；**Allocate to delivery lines**按交付数量分配原charge。两者名称不表示相同金额守恒。

固定gross charge复制给更多交付，会扩大合计。如果合同本来按每次交付收取，可能正确；若是一次性订单行费，则可能错误。智能体需核已批准收费模型，不总选更便宜结果，也不假设默认公平。

读取原生charge code、category、basis、currency、数量及合计；最终批准含真实舍入、税及其他调整。按数量不自动等于重量、目的地或承运实际成本分摊；本文未验证万能运费算法。

交付日期是计划要求，不是供应商已ack、实际收货或银行结算。按delivery身份及真实单据核已收/已开票量。付款、取消或补偿需独立批准，不能因一批调期就发退款。

## ③ 三幅图：排程选择、行层级与授权

逻辑角色不使用虚构厂商图标。

### 决策树

```mermaid
flowchart TD
    A["拆分已批准PO行"] --> B["读原量、单位、附加费合同及权限"]
    B --> C{"仅调期且总量范围守恒？"}
    C -->|否或未知| H["取得真实数量金额范围批准"]
    C -->|是| D{"固定费用一次还是每批收？"}
    D -->|一次且批准按数量分配| E["支持的delivery分摊"]
    D -->|明确每批收| F["审每批复制gross charge"]
    D -->|未知| H
    E --> G["读原生header、children、charge及合计"]
    F --> G
    G --> I["核获批合计及实际收货开票映射"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["采购控制面"]
        A["智能体排程方案"] --> P["已批准总量、交付范围及收费模型"]
        P --> O["PO负责人授权"]
    end
    subgraph DP["订单行数据面"]
        O --> H["Commercial header及汇总数量"]
        H --> D["原生交付行、日期及目的地"]
        C["复制gross或数量分摊选择"] --> D
        D --> R["真实product receipts"]
        D --> I["真实供应商发票行"]
        D --> Q["数量及charge读回校验"]
        H --> Q
        R --> E["收货/发票/义务对账"]
        I --> E
        Q --> E
        E --> F["独立批准应付及例外"]
    end
```

### 授权与排程时序

```mermaid
sequenceDiagram
    participant A as 智能体
    participant P as PO负责人
    participant D as D365适配器
    participant E as 采购台账
    A->>D: 读原商业行、单位、charge及真实状态
    A->>P: 总量不变的交付拆分及明确收费模型
    P->>D: 批准准确排程及charge方式
    D->>D: 支持的原生交付计划创建或修改
    D-->>E: Commercial header及交付行身份
    A->>D: 读实际child之和、charge及总义务
    alt 数量或成本超批准
        A-->>P: 真实delta例外，不静默扩购
    else 范围及合计满足
        A-->>E: 已核计划，不是已收货证明
    end
    D-->>E: 后续按delivery身份的真实收货和发票
    Note over A,E: 付款及后续商业变更另行授权
```

## ④ 比较矩阵：选择收费契约，不只选交付布局

| 机制 | 适配 | 集成 | 风险/前提 | 生态边界 | 成本依据 |
|---|---|---|---|---|---|
| Commercial header | 一份采购跨交付计划 | Parent-child及批准义务映射 | 不与子行重复计量 | 订单商业身份 | 映射及审计 |
| Delivery lines | 不同日期/数量/方式/storage | 原生行ID、单位、site及单据 | Child改量更新总量，排程非收货 | 采购、收货及AP | 交付与对账运营 |
| Copy gross amounts | 合同明确每批固定费 | 每交付行原生复制charge | 增行可增总额 | Charge分配，不是成本优化 | 真实复制费及税 |
| Allocate to delivery lines | 已批准按数量分摊原费 | 原charge、child数量及原生舍入 | 非自动重量/目的地/承运成本 | 数量分摊契约 | 原费及真实调整 |
| 仅调期校验门 | 原承诺内重排 | 前后总量、单位、范围及金额 | 原生成功不是商业授权 | 智能体策略与PO批准 | 校验及负责人复核 |
| 真实收货/发票匹配 | 核履行及应付 | 交付行单据与数量 | 计划日期/打印行不是settled付款 | 收货/AP/银行边界 | 匹配及例外 |

## ⑤ 成本收益：采购header少，不证明采购成本低

[七卡就绪报告](../reports/2026-12-22-commerce-selection/po-delivery-charge-scope/index.html)保留`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有测排程、发票、节省或交付性能。

- `Commercial数量 = 同兼容单位原生delivery数量之和`，不是header加children。
- 简单固定费场景下，`其他调整前复制charge合计 = 交付行数 × 原固定gross charge`。
- 批准数量分配时，`第i批charge基数 = 原charge × 第i批数量 / 总交付量`，以原生舍入及实际charge规则为准，真实返回金额才是会计证据。
- `C_total = 实际条款货款 + 最终交付附加费 + 真实税及调整 + 集成 + 对账 + 例外`。
- `B_net = 核实避免的工作及错误 - 增量成本 - 核实损失`；拆单本身不虚构节省。

**官方价目：**未验证数字化D365、供应商或运费价目。文档demo数量/日期不是商业价目或本案例负载。用量、金额及时长未知，不归零。

## ⑥ 上线清单与官方来源

- [ ] 核法律实体、供应商、产品及当前PO权限。
- [ ] 读原生commercial header与child身份。
- [ ] 不重复计算header与delivery数量。
- [ ] 同兼容单位比较数量。
- [ ] 仅调期拆分应守已批准总量。
- [ ] 增量或新目的地按真实范围变化处理。
- [ ] 核实际trade agreement及折扣条件。
- [ ] 核一次收费或按交付收费合同。
- [ ] 显式选择copy-gross或allocation。
- [ ] 重读charge code、category、basis及币种。
- [ ] 纳入真实舍入、税及其他调整。
- [ ] 不把数量分摊当运费成本分摊。
- [ ] 真实收货发票按delivery-line身份匹配。
- [ ] 计划日期与实际交付/ack分开。
- [ ] 未批准数量/成本delta转例外，不静默提交。
- [ ] 付款、取消或退款单独授权；均未执行。

官方一手正文访问日期：**2026-12-23 BJT**。

- **S1** [创建带交付计划PO](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/tasks/create-purchase-order-delivery-schedule)：采购行层级、child数量、charge复制/分摊及收货处理。
- **S2** [Delivery schedules](https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/delivery-schedules)：commercial/delivery模型、多交付维度、处理及有条件trade-agreement折扣。

AI辅助原创架构综合。采购、财务及收货负责人批准实际排程与收费；本研究未执行。

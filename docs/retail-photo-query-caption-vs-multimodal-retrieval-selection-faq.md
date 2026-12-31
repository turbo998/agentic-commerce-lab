# 拍照找货 Agent：目录已经索引图片，为何仍不能接顾客的图片查询？

[English](retail-photo-query-caption-vs-multimodal-retrieval-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验2027-01-01 BJT，归2026-12-31夜班。服饰/配件/家居拍照找相似商品；聚焦入库与查询路径选型，不重写既有bbox/尺码平替专题。案例 `synthetic`、业务 `not_measured`；未上传真实图片或调用视觉模型/商品服务。

## 📌 核心选型结论速览

**“数据里有图”不等于“查询可以传图”。** 如果需求是解释商品图/文档内容，image verbalization→文本embedding很有用；如果顾客要上传照片找相似款，需核真正的image-query encoder/vectorizer与索引空间，或明确增加有损的“查询图片描述→文本检索”应用路径。

Foundry IQ（Azure AI Search）现行文档区分两条路径：GenAI Prompt skill给图片写描述后检索文字；direct multimodal embeddings将图文放入共享空间。其quickstart明确，仅前一条路径不自动接受image query，需AML/Azure Vision multimodal embedding对应vectorizer；部分Azure Vision skill标为preview，不能把整条能力一概视为GA。[S1][S2]

**以“顾客输入→查询编码→索引表示→原图/目录证据”选架构，不按“multimodal”标签选。** AWS Nova提供共享空间embedding组件；Google Vision API Product Search则围绕商家product set/reference images提供图片找货。两者不等于同一个零售搜索、全网Lens或checkout产品。[S3]–[S6]

## 🎯 Q&A：怎样支持真正的照片查询，而不是换个入口搜caption？

### Q1：索引能返回商品图片，为什么手机上传图片仍不工作？

图片可能只是结果中的引用，向量实际来自LLM生成的描述。Azure文档明确GenAI Prompt skill本身不提供image-to-vector查询vectorizer；查询端要有匹配能力。[S1][S2]

可选两条诚实路径：配置兼容的直接多模态索引/查询；或应用先描述用户照片，再以匹配的文本encoder检索caption。后者应标为文本代理，计额外模型/隐私/延迟，可能丢掉纹理、局部图案或用户限定，不包装成原始视觉相似度保证。

“含caption的索引不能查图”也不是普遍定律：若另配兼容多模态encoder/query vectorizer，能力会不同。必须核实际字段/profile/模型，而非从caption存在与否推断全部配置。

### Q2：两个模型向量维数相同，或同一模型支持图和文，就能随意混用吗？

不能。查询与库存目录向量应按兼容模型/版本、空间、维度、目的与处理配置匹配；换模型/表示可能需重嵌入与独立索引验证，不是补零、裁剪或改字段名即可兼容。

“图+文字限定”还需核联合查询契约。AWS电商样例分别编码商品图/描述，在应用中构造组合向量；这是样例编排，不是所有模型/数据库天然接受任意联合payload或通用最佳融合算法。[S3][S4]

保留原图引用、PIM商品ID、编码版本与检索来源。直接向量本身不会解释为何相似；需要说明时可结合有来源的目录属性/描述，但不能从照片推定材质、品牌真伪或准确SKU。[S1]

### Q3：Azure、AWS、Google哪条路径更适合零售业务？

已有Azure企业检索、需图文解释/来源引用：核verbalization与direct路径，必要时保留两个字段/分支，不把生成说明当权威商品属性。已有Bedrock/向量存储与工程团队：Nova作为编码组件，自己负责目录关系、查询编排和商业系统。

要按自有参考商品集找相似货：核Google Vision Product Search产品/参考图与已索引product set路径，其查询当前只指定一个product category，还可按product labels过滤。**不要把它与Vertex AI Search for commerce混为一个API，或当成Google Lens全网搜货。**[S5][S6]

无论选哪家，相似候选不是精确同款/可买承诺。再交给[当前variant资格与checkout控制](retail-personal-shopping-variant-merchandising-gate-selection-faq.md)：核商户、具体选项、价格/库存和买家批准，订单/付款分别回执。

## 🧭 图解：入库、查询与商业权威分层

[交互式query-path预检](../reports/2026-12-31-commerce-peer/study.html#photo-query-path) · [文字标识架构SVG](../reports/2026-12-31-commerce-peer/photo-query-path/architecture.svg)

```mermaid
flowchart TD
    A["顾客要文字问图，还是拍照找货？"] --> B{"真实查询模态？"}
    B -->|文字解释/检索图片内容| T["Verbalization + 文本embedding，保留原图来源"]
    B -->|原始图片相似查询| I["Direct multimodal + 等效query vectorizer/原生product search"]
    B -->|照片先变描述| P["显式caption→text代理；额外模型与有损转换"]
    T --> C["核实际encoder/profile/空间/数据权限"]
    I --> C
    P --> C
    C --> Q{"输入路径契约已核？<br>若图+文，另核联合方法"}
    Q -->|未核| H["需求澄清/工程验证，不静默丢图片"]
    Q -->|适用契约已核| R["原图/目录证据 + 相似候选"]
    R --> S["准确variant、当前cart、买家批准与独立回执"]
```

```mermaid
flowchart LR
    P["商家PIM + 获准商品图"] --> D["描述/文本encoder分支"]
    P --> E["Direct multimodal encoder分支"]
    D --> X["文本/图像向量与来源索引"]
    E --> X
    U["顾客文字/图片 + 使用同意"] --> Q["查询路径选择与匹配encoder"]
    Q --> X
    X --> R["候选catalog IDs / reference images"]
    R --> C["商业事实：variant/当前价格库存"]
    C --> B["买家确认 → 受控checkout"]
    B --> L["订单与付款回执"]
```

```mermaid
sequenceDiagram
    participant U as 顾客
    participant A as 导购Agent/查询适配
    participant S as 检索服务/目录
    participant C as 商家cart/checkout
    U->>A: 图片与明确的文字条件（若有）
    A->>A: 核图像使用同意、路径、encoder/空间与联合输入能力
    A->>S: 受支持的编码查询，不把image硬塞text接口
    S-->>A: 相似候选与原图/目录引用
    A-->>U: 区分相似款与已证同款，说明证据/限制
    U->>A: 选准确商品/选项
    A->>C: 核实时价格/库存与当前cart
    C-->>U: 可信总额/条款与确认入口
    U->>C: 确认并按需完成付款
    C-->>A: 原生订单与支付分别回执
```

## 📊 平台/表示路径矩阵

| 路径 | 应用/输入边界 | 要自己补齐什么 | 费用/选型注意 |
|---|---|---|---|
| Azure verbalization→text | 擅长文字查图中信息/解释；不能从入库自动推出image query | 匹配文本query；若照片caption代理须显式，保原图与PIM证据 | 入库每图生成描述+embedding；查询代理可能另一次生成 [S1][S2] |
| Azure direct multimodal | 图片相似查找；等效encoder/vectorizer与模型能力 | 来源、解释/属性核实、目录映射；混合分支需分字段治理 | 不需描述生成LLM不等免费；embedding、搜索/存储另计，核preview/区域 [S1][S2] |
| Nova + 向量存储 | 跨模态编码组件，可自建图/文与组合检索 | 向量存储、目录、查询方法、证据与交易后端，不是整套commerce | 编码与存储/查询/运维、重嵌入分别计；样例质量/费用非本轮实测 [S3][S4] |
| Vision API Product Search | 顾客图→自有product set/reference images | 资源/索引、类别/labels、实时商业事实，不是全网检索或下单 | Prediction按images计费+catalog storage等，不按HTTP请求数直接代替 [S5]–[S7] |

不提供“同图准确率最高/毫秒最快”排名；无跨平台数据、相同目录与真实query实验。

## 🧪 质量、转换损失与TCO

测可接受相似候选、错误同款声明、限定条件丢失、零结果、后续加购/退货与每核实商业结果成本。把图片转caption可能改变表示；不能只测caption文字能否搜到，就声称照片同款检索通过。

`C = 新增/变更商品图处理 + 描述生成（若用）+ 目录embedding/重嵌入 + 图片query编码或caption代理 + 索引/存储/预测 + 实时商业读取 + 人审/运维`。

| 数据 | 状态 / 属性 |
|---|---|
| 真实检索质量、转化、P95、错误同款、模型用量与总账单 | `not_measured` / JSON `null` |
| Google在线prediction表 | `official_list_price`：每1000 images，月档0–1000 free、1001–5,000,000为USD4.50、5,000,001–20,000,000为USD1.80 [S7] |
| Storage价 | 页面同时呈现hour/month/consumption-model文案，未自动换算统一每月价；需复核SKU/计算器 [S7] |
| Azure/AWS数字rate与最便宜结论 | 本轮未核 / 不输出 |

[价格证据](../reports/2026-12-31-commerce-peer/photo-query-path/price-evidence.json)保留表格单位与storage解释缺口，不生成假账单。一个HTTP批次、一个输入图、多个候选/检测对象不是可随意等价的计费单位。

[七卡](../reports/2026-12-31-commerce-peer/photo-query-path/index.html)与预检仅推演两条明确profile：caption+**text-only**与direct multimodal。下拉输入是合成假设，不检查真实模型/云配置；不上传图片、不生成向量，不涵盖所有混合编码拓扑。

**能力雷达**：跟踪现行Azure入库/query能力与AWS/Google照片找货路径；AWS样例正文标2026-01-09，不把本轮抓取日包装为新发布。未证当日最热/生产账号已启用。

## 🛠️ 上线评审 Checklist

- [ ] 明确文本查图、图查图或图+文需求，不把入库模态当query能力。
- [ ] 核索引实际表示、encoder/版本/空间/维度/目的与query vectorizer。
- [ ] 文本代理保留转换身份与用户条件，不承诺视觉同款或无信息损失。
- [ ] 联合query按具体API/应用契约验证，不把样例融合当通用原生能力。
- [ ] 原图、PIM ID、编码/描述来源与候选映射可追踪；不捏造bbox/scores。
- [ ] 描述/相似度不当材质、品牌真伪、具体SKU或价格库存权威。
- [ ] 图片使用/保留/外发有同意与最小化，嵌入也不当自动匿名/合规保证。
- [ ] 不把Product Search、commerce search与公网图片搜索混成一种权限/能力。
- [ ] 模型/表示迁移先验证重嵌入与查询兼容，保留可恢复版本。
- [ ] 按实际images/模型用量/存储/预测单位核账，不用请求数或候选数乱套单价。
- [ ] 当前variant/cart、买家确认、下单与付款回执另设商业控制面。
- [ ] 官方preview/区域/计价复核与商家真实质量/转化实验独立完成。

### 官方来源

- [S1 · Azure多模态两条表示与查询路径](https://learn.microsoft.com/en-us/azure/search/multimodal-search-overview)
- [S2 · Azure quickstart及image-query vectorizer要求](https://learn.microsoft.com/en-us/azure/search/search-get-started-portal-image-search)
- [S3 · Nova Multimodal Embeddings使用指南](https://docs.aws.amazon.com/nova/latest/userguide/nova-embeddings.html)
- [S4 · AWS电商crossmodal样例，2026-01-09](https://aws.amazon.com/blogs/machine-learning/crossmodal-search-with-amazon-nova-multimodal-embeddings/)
- [S5 · Google Vision Product Search产品范围](https://docs.cloud.google.com/vision/product-search/docs)
- [S6 · Product-set图片查询/类别/labels](https://docs.cloud.google.com/vision/product-search/docs/searching)
- [S7 · Google Product Search在线价表](https://cloud.google.com/vision/product-search/pricing)

> ⚠️ **2027-01-01核验。** Azure契约由两份官方文档交叉核验，High；实际商家配置/效果未测。功能、区域与价格会变，报价前复核[Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/)和对应供应商。原创 AI 辅助研究，无视觉模型或商业动作执行。

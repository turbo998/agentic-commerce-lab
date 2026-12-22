# 零售助理遥测：店面事件、用途受控pixel与结账同意是不同合同

[English](retail-storefront-events-pixel-purpose-checkout-consent-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/storefront-consent-contracts/index.html)

## ① 结论：发出了店面事件，不等于允许外发行为数据

**给智能体接遥测前，先确定运行时和用途。** Shopify隐私要求明确指出，标准店面`shopify:*`事件无论买家是否同意跟踪都会触发；采集分析/营销行为数据应使用尊重买家选择的web pixels。App pixel只有在访客满足全部声明为必需的隐私权限时才加载。[S1][S2]

**合成场景：** 零售购物助理需要功能性的购物车反馈，商家另想做行为分析，移动客户端还要把真实访客同意带入Shopify checkout。功能UI事件、pixel采集、出售/共享退出及支付授权不是一个权限。

本题研究**原生店面/pixel/移动端同意传递**，不是此前CDP身份图谱/受众抑制或隐私删除。未操作店面、购物车、客户、偏好、pixel、分析目标或opt-out，未采集客户/行为数据。

官方正文访问于**2026-12-23 BJT**。S6的`latest`解析为**Admin API 2026-10**；移动流程要求Checkout Kit及Storefront API访问。须核实际应用/API/SDK、商家隐私设置、分发、scopes及法律审核。不推定首发/GA、普遍法律默认值、转化增益或SLA。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业KPI为`null`。仅架构就绪研究，不是模型实测benchmark。

## ② Q1 / Q2 / Q3：不要把不同同意表示压成一个布尔值

### Q1：监听`shopify:cart:*`或订阅`all_events`就能做分析数据源吗？

事件可支持功能UI，但不授予分析权限。店面目录含购物车/页面/商品/搜索事件，S1说明事件发生不等于跟踪同意；不能因浏览器投递了事件，就复制payload到模型记忆、营销仓库或广告端点。须先确定声明用途和获准的数据路径。[S1][S4]

Web Pixel Analytics另有`page_viewed`、`all_events`、`all_standard_events`等订阅，不是店面`shopify:*`命名空间的自动别名。广泛订阅也不是用途豁免，更不证明商家批准了每个字段和去向。[S5]

App pixel要准确声明必需的analytics/marketing/preferences/sale-of-data设置；manager仅在全部必需权限满足时加载。过度声明会阻止本可允许的采集，少报实际用途也不是合法优化。Custom pixel通过商家UI配置，而不是app扩展文件。原生pixel加载不会自动治理无关服务端/模型转发，下游仍须用途/保留/去向政策。[S2]

### Q2：如何初始化和更新权限，同时不伪造访客同意？

浏览器Customer Privacy API的`Allowed`方法综合商家设置、检测位置及访客选择。`currentVisitorConsent()`只返回`yes`、`no`、空/未设的原始选择，缺少另两类因素；不能把空字符串当明确同意，也不能声称它是平台一律拒绝。默认行为取决于配置地区；应用可对不可用状态采取保守政策，但不能冒称Shopify默认。[S3]

先读初始状态再等变化：浏览器`visitorConsentCollected`在选择改变时触发，不会因刚加listener就触发。Pixel sandbox应使用`init.customerPrivacy`及其`customerPrivacy.subscribe('visitorConsentCollected', ...)`合同。浏览器event detail字段与pixel权限属性名不同，应做类型化适配，而非直接搬键名。[S2][S3]

S3要求只在访客交互之后记录同意，不得自动代表访客操作。LLM、页面加载或商家安装都不能替访客点接受；也不能直接修改Shopify cookies。出售/共享opt-out独立于其他用途；在配置退出地区，GPC会被自动尊重，不能用`setTrackingConsent`改变。分析偏好不授权重置数据出售退出。

### Q3：移动checkout和服务端opt-out与浏览器同意有何不同？

Checkout Kit指南在创建cart时通过Storefront `@inContext`带`visitorConsent`，Shopify将其编码到该cart的`checkoutUrl`并在结账应用。四个可选字段为`analytics`、`preferences`、`marketing`、`saleOfData`；省略是**未提供**，不是已准许。该context不授予购买/capture权限，也不免除买家审阅。[S7]

移动指南中的ATT/UMP映射是明确要求开发者判断的示例。ATT跨app跟踪许可或泛化“已取得同意”不证明四个Shopify用途全部获准。应按实际展示通知、用途、地区及平台规则由专业人员审核映射。不能声称应用内改同意会自动更新缓存checkout URL；须核受支持的当前cart交接与实际结果。

服务端出售/共享退出使用`dataSaleOptOut`，要求正确店铺内的邮箱及`write_privacy_settings`。官方还记载重要副作用：邮箱尚无客户时，会**创建客户**、打`created-by-dns-form`标签并记录退出、返回ID。它不是只读存在性查询，也不能证明原先有买家。需按授权隐私流程检查`userErrors`和真实输出；不得为测试真人或营销入会执行。[S6]

## ③ 三张图：用途决策、运行时架构与访客授权顺序

文字角色为逻辑组件，不是虚构厂商图标。

### 用途与运行时决策树

```mermaid
flowchart TD
    A["零售助理需要事件"] --> B{"用途？"}
    B -->|功能UI| C["范围内店面事件处理，不附带无关跟踪"]
    B -->|分析或营销| D["正确web pixel合同及必需用途"]
    B -->|移动checkout交接| E["Cart context带真实访客同意"]
    B -->|出售或共享退出| F["正确浏览器或授权服务端隐私路径"]
    D --> G{"全部声明必需权限满足？"}
    G -->|否或未知| H["不采集或转发未授权数据"]
    G -->|是| I["最小用途限定payload"]
    E --> J["核当前checkout交接，省略不等于准许"]
    F --> K["尊重GPC及明确mutation副作用"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["同意与用途控制平面"]
        V["访客交互及真实偏好"] --> P["商家地区设置与用途政策"]
        P --> A["浏览器Allowed或类型化pixel状态"]
        P --> M["经审核的移动用途映射"]
    end
    subgraph DP["商业应用数据平面"]
        U["功能店面事件"] --> F["购物车UI及范围内助理反馈"]
        A --> G["Pixel manager及去向政策"]
        G --> E["最小获准分析或营销payload"]
        M --> C["Storefront cart visitorConsent"]
        C --> K["Checkout Kit交接"]
        O["授权出售共享退出流程"] --> S["店铺范围mutation及userErrors"]
        E --> L["最小化处理证据"]
        K --> L
        S --> L
    end
```

### 访客授权与结账顺序

```mermaid
sequenceDiagram
    participant V as 访客
    participant U as 店面或移动应用
    participant P as 隐私运行时
    participant X as Pixel及去向适配器
    participant C as Cart与checkout
    U->>P: 读取初始可用用途及商家上下文
    V->>U: 需要时实际选择具体用途
    U->>P: 通过受支持API记录该交互
    P-->>U: 当前Allowed用途或类型化状态变化
    P-->>X: 加载资格与后续权限变化
    X->>X: 最小化payload并核用途/去向
    opt 买家请求移动checkout
        U->>C: 带真实visitorConsent创建cart
        C-->>U: 包含提交context的checkout URL
        U-->>V: 结账交接，不是自动支付授权
    end
    Note over U,X: 功能事件不授予分析或出售数据权限
```

## ④ 对照矩阵：按运行时、用途和副作用选型

| 合同 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本基础 |
|---|---|---|---|---|---|
| 店面`shopify:*` | 功能购物车/商品/页面交互 | 正确事件命名空间及最小handler | 无论同意均触发；不是分析捷径 | UI状态，不是全面模型/营销采集 | UI集成及数据最小化 |
| App/custom web pixels | 获准分析/营销 | App TOML或商家UI、必需用途、初始/变化状态 | 全部必需权限控制加载；广订阅不豁免 | Pixel运行时，不自动覆盖所有下游 | Pixel适配、去向及隐私运营 |
| 浏览器Customer Privacy API | 读处理权限及记录访客选择 | 初始Allowed、变化listener及真实交互 | 选择不同于Allowed；禁自动同意/改cookie | 商家/地区/访客context，不是购买授权 | Banner/运行时及治理 |
| 移动Checkout Kit context | 将应用真实选择带进checkout | 审核用途映射及cart visitorConsent | 省略不等于准许；ATT/UMP不自动全用途同意 | 结账交接，不是全跨app同步 | Native UI/SDK、交接和核验 |
| `dataSaleOptOut` | 授权服务端客户退出 | 正确店铺、邮箱、scope、userErrors及ID | 可创建客户；不是只读查询或营销入会 | 隐私mutation，不修改全部分析偏好 | 隐私流程、数据处理及对账 |

## ⑤ 成本与收益：缺少跟踪不能虚构成损失的转化金额

[七卡就绪报告](../reports/2026-12-22-commerce-selection/storefront-consent-contracts/index.html)保持`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有真实同意、采集或归因实验。

- `C_total = 适用平台托管 + 同意UI运行时 + 类型化用途适配 + Pixel及去向工作 + 移动交接 + 隐私审核 + 证据恢复`。
- `允许转发 = 事件符合声明用途 AND 当前适用权限 AND 去向政策`；这是建议授权谓词，不是实测采集率。
- 不可用/排除遥测与真实业务结果分开；缺一条pixel不证明没成交，功能cart事件也不是实测conversion。
- `B_net = 已验证人工或错误节省 - 增量成本 - 已验证损失`；未实测ROI、广告改进、模型延迟或同意接受率。

**官方价目表单列：** 未验证Shopify/pixel/CMP/移动端数字费率。需另取平台/应用/供应商合同。合成事件量和单价未指定，未知费用与缺失测量不为零。

## ⑥ 上线清单与官方来源

- [ ] 分类功能、偏好、分析、营销及出售/共享用途。
- [ ] 区分店面与pixel事件命名空间。
- [ ] 不将功能事件改作未经同意的行为采集。
- [ ] 准确声明app pixel必需权限并核custom pixel UI。
- [ ] 先读初始状态，再订阅对应运行时变化。
- [ ] 浏览器处理用Allowed，不只读原始选择。
- [ ] 保留yes/no/unset及不可用，不伪造访客决定。
- [ ] 仅真实交互后通过支持API记录同意。
- [ ] 尊重独立出售/共享退出及适用GPC。
- [ ] 服务端/模型转发也受用途及去向政策控制。
- [ ] 审核移动ATT/UMP映射，不全用途一律true。
- [ ] 传实际cart visitorConsent，省略保持未提供。
- [ ] 核当前checkout同意新鲜度，不假设URL自动更新。
- [ ] 授权dataSaleOptOut时知晓scope/店铺及建客户副作用。
- [ ] 检查userErrors，不用隐私mutation探测客户存在。
- [ ] 分开遥测完整性、业务结果与未测收益。

官方一手正文，访问于**2026-12-23 BJT**：

- **S1** [Shopify隐私要求](https://shopify.dev/docs/apps/launch/privacy-requirements)：店面标准事件与同意感知采集边界。
- **S2** [Pixel privacy](https://shopify.dev/docs/api/web-pixels-api/pixel-privacy)：必需用途加载、app/custom配置及sandbox初始/变化状态。
- **S3** [Customer Privacy API](https://shopify.dev/docs/api/customer-privacy)：Allowed与选择、访客交互、独立opt-out和GPC。
- **S4** [店面事件目录](https://shopify.dev/docs/api/storefront-events-and-actions/events)：功能命名空间和事件合同。
- **S5** [Web Pixel Analytics API](https://shopify.dev/docs/api/web-pixels-api/standard-api/analytics)：pixel订阅命名空间。
- **S6** [Admin dataSaleOptOut](https://shopify.dev/docs/api/admin-graphql/latest/mutations/dataSaleOptOut)：scope、错误及建客户行为，解析为API 2026-10。
- **S7** [Checkout Kit隐私合规](https://shopify.dev/docs/storefronts/mobile/checkout-kit/privacy-compliance)：cart同意交接、可选用途及开发者负责native映射。

AI辅助原创架构综合，不是法律意见。实际用途、通知、映射和数据去向由隐私/法律责任人批准。

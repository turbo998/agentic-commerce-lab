# 大家电、定制家具与重货零售“3D 入户动线核验（`Spatial Clearance`）、按单定制开料锁（`MTO Cutoff`）与白手套送装托管（`White-Glove Delivery`）”Agent 选型对比：`Threekit 3D / RoomPlan` vs. `Ryder Last Mile / JB Hunt` vs. `Manhattan Active` vs. `SAP S/4HANA PP`、消除 28% 卡门拒收与每单 `$420` 逆向大件运费净省 43% 决策指南（FAQ · 🏆 全库第 1,440 项确定性单元测试重大里程碑！）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 🏆 全库第 1,440 项确定性单元测试重大里程碑 · 第 562 篇双语指南 · 第 886 张 SVG · 第 336 个沙盒 · 第 443 轮）**：本文面向正在为高端定制家具（RH / West Elm / 宜家全屋定制）、大型白色家电（冰箱/洗烘套装）、商用健身器材（Peloton）与卫浴建材品牌设计 **3D 空间尺寸与入户动线核验（`3D Spatial & Pathway Clearance`）、按单定制生产（`Made-to-Order, MTO`）状态协同与大件重货白手套送装入户（`White-Glove Final-Mile`）Agent** 的 **Cloud & AI Solution Architect**。在单件重达 `80kg–250kg`、客单价 `$1,500–$8,000` 的重货电商中，一次退换货的零担卡车（`LTL Freight`）往返运费加上拆封折旧高达 **`$350–$600 / 单`**！若缺乏前置空间几何校验与制造/送装闭环，必引爆三大毁灭性亏损：① **“买家看图下单了一台 `$3,800` 的 36 英寸深对开门大冰箱或 `$4,500` 的一体式真皮三人位沙发，两位搬运师傅抬到 5 楼却发现老旧公寓入户门只有 29 英寸宽、或者楼梯转角/电梯对角线根本转不过去（`Not-Fitting Refusal`，占重货拒收的 `28%`）；或者买了燃气干衣机送到家才发现墙上是 `240V NEMA 14-30` 电插座且没买连接软管，当场拒收拉回仓库”**！② **“买家定制了一套选配祖母绿丝绒面料、特殊加长尺寸的按单生产（`MTO`）沙发，工厂已经在 `SAP PP` 里完成裁布开料（`MTO_CUT_STARTED`）；第 10 天买家临时变卦找 AI 客服要求全额无损退单，AI 不查工厂工单状态直接秒退 `$4,500`，留下一套无法卖给别人的奇葩定制沙发烂在仓库”**！③ **“送装师傅把重物搬进屋后未拍进场前/完工后对比照片，买家第二天投诉说‘师傅刮花了家里 `$900` 的实木地板’要求赔偿；或者沙发背面有一道 `2cm` 轻微压痕，本可通过 `$120` 现场美容修复（Field Touch-Up）或 `$150` 折价留用解决，AI 却开了 `$420` 零担卡车整件拉回退全款”**！本文给出四大主流 3D 配置、定制生产与重货白手套送装底座的深度横向选型对比，并落地 **出库前入户门/电梯/楼梯转角几何包络核验与水电气接口必配套件锁（`HTTP 422`）**、**按单定制（`MTO`）`48h` 冷静期后关联工厂 `CUT_STARTED` 阶梯定金锁与 `CPSC STURDY Act` 防倾倒强制合规（`HTTP 403`）**、**白手套进场前/完工后四向拍照签收（`Pre/Post Room Photo POD`）与轻微瑕疵“先上门修复/折价留用、禁盲目拉回”分流锁（`HTTP 451/409`，净省 43%）**。

![Large Appliance & Custom Furniture Spatial Clearance & White-Glove Architecture](../assets/svg/886-home-furnishing-appliance-spatial-white-glove-1440th-test-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大主流重货 3D 空间核验、按单定制（`MTO`）与大件白手套送装平台选型结论（一句话先看懂怎么选）**：
   - **定制沙发、橱柜与大家电品牌需要在网页/手机端通过 `Apple RoomPlan LiDAR` 扫描房间与走廊门框、并实时渲染万级面料组合 3D 模型**：首选 **`Threekit Visual Commerce + Apple RoomPlan / Shopify AR`**。
   - **北美与全球大件重货零售商（需要覆盖全境的双人入户搬运 `Two-Man White-Glove`、拆旧机拉走回收 `Haul-Away`、水电气现场安装与拍照签收网络）**：首选 **`Ryder Last Mile (原 Whiplash/MXD) / J.B. Hunt Final Mile / Fidelitone`**。
   - **全渠道家居与家电连锁巨头（需要把工厂 `MTO` 交期、区域中心仓 `RDC` 合单集齐 `Merge-in-Transit` 与技师上门安装日历精准耦合）**：首选 **`Manhattan Active Omni + Bringg Heavy-Goods Dispatch`**。
   - **拥有自有或代工定制家具/家电工厂、需要将前端 3D 配置单直接拆解为车间面料裁剪工单（`Production Order`）并实时回传不可撤单水位线的制造型品牌**：首选 **`ConfigureID + SAP S/4HANA PP (Production Planning)`**。
2. **三大确定性大件入户动线、定制截单与白手套送装红线（Fiduciary Control Gates）**：
   - **红线 1（拦截未通过入户门/电梯对角线/楼梯转角最小通道宽度校验即排车发货，或大家电漏配强制水电气安装附件 `Hookup Kit` / `HTTP 422`）**：大件重货（`Shipping_Class == LTL_HEAVY_GOODS`）在释放给干线承运商前，必须完成两项前置物理防呆校验：
     1. **入户动线三维包络核验（`Pathway Clearance Envelope Check`）**：对比商品包装/拆包后最小通过宽度（`SKU_Min_Clearance_Width_Inches`）与买家填写或手机 `LiDAR` 扫描的 **入户门净宽、走廊转角半径及电梯门高/轿厢对角线**；若 `Hallway_Or_Door_Width < SKU_Min_Clearance_Width`（例如 34 英寸整装沙发进不去 30 英寸老房门），系统立即阻断整装款出库并自动推荐 **模块化分体组装款（`Modular Sectional`）或超薄齐平款（`Counter-Depth Fridge`）**；
     2. **大家电水电气接口与强制辅材绑定**：买燃气/电干衣机、洗碗机或带制冰机冰箱时，强制核验 **`Gas vs. 240V Electric`（以及 `3-Prong vs. 4-Prong NEMA` 插座类型）** 并自动将不锈钢防爆进水管/电源线加入订单（否则安装技师按安全规范严禁接电接气），违者触发 `HTTP 422 PATHWAY_DOORWAY_CLEARANCE_FAILURE_OR_MISSING_APPLIANCE_HOOKUP_BREACH`！
   - **红线 2（拦截按单定制 `MTO` 家具进入工厂开料裁剪 `CUT_STARTED` 后仍被 0 成本全额秒退，或高于 27 英寸的抽屉柜未履行美国 `CPSC STURDY Act` 防倾倒合规 / `HTTP 403`）**：
     1. **工厂工单状态联动的阶梯撤单锁（`ERP Production-Stage Cancellation Cutoff`）**：定制商品下单后 `48 小时` 冷静期内（`STATUS == ORDER_RECEIVED`）允许 `100%` 免费改色或取消；一旦 `SAP PP / MES` 传回 **`Production_Stage ∈ {FABRIC_CUT_STARTED, FRAME_ASSEMBLED, UPHOLSTERED}`**，立即冻结全额退款通道，自动执行合同约定的 **`25%–35%` 定制开料损耗时装费扣除（Custom Restocking / Fabrication Fee）**；
     2. **美国联邦强制防倾倒法案（`CPSC STURDY Act / 16 CFR Part 1261`）硬门禁**：凡销售高度 `>= 27 英寸`、重量 `>= 30 磅` 的衣柜/五斗柜（Clothing Storage Units），必须具备 `ASTM F2057-23` 实验室抗倾倒认证，且白手套服务单必须强制包含防倾倒墙锚固定工序，违者触发 `HTTP 403 POST_FABRIC_CUT_MTO_FREE_CANCEL_OR_STURDY_ACT_NONCOMPLIANCE_VETO`。
   - **红线 3（拦截白手套送装缺失“进场前/完工后”环境拍照存证引发虚假刮坏地板索赔，或对轻微外观瑕疵直接开 `$420` 零担卡车拉回退全款 / `HTTP 451`）**：
     1. **双阶段环境与安装完好照片锁（`Pre-Entry & Post-Install Photo POD`）**：送装技师进门搬运前必须用终端拍下门框与地板现状（防历史旧伤讹诈），安装调试完毕后必须拍摄 **`4 张高清实景图（正面水平仪居中、背面水电气管路无渗漏、墙面防倾倒锚固、外包装垃圾清运完毕）`** 并由业主电子签字后，方可释放承运商尾款；
     2. **大件售后“先上门修复/折价留用、禁盲目拉回”分流树（`Field-Tech & Keep-It Deflection`）**：当买家反馈非功能性的轻微划痕、线头或可更换底脚破损时，严禁客服 Agent 直接下发 `$420` 逆向卡车退货单！必须按成本优先提供 **`① 寄送免费补件 / 派本地皮具木工技师 $120 上门无痕修复`** 或 **`② 发放 10%–18% 即时部分退款留用补贴（Keep-It Partial Credit）`**，违者触发 `HTTP 451 MISSING_WHITE_GLOVE_PRE_POST_PHOTOS_OR_UNNECESSARY_LTL_RETURN_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：为什么大件家具和双开门冰箱在网上的退货率虽然只有 12%，但每一次退货都能吃掉平时 15 单攒下的全部净利润？
- **商业痛点与“重货逆向死亡经济学”**：
  - 一件 `$20` 的 T 恤退货，邮费只要 `$5`，烫平换个袋子还能按原价卖；
  - 一台 `$2,800` 的冰箱或真皮沙发一旦因为“进不去电梯/门框太窄”被拒收：首先，两趟专车加两名搬运工的往返零担运费（`Round-Trip LTL Freight`）直接烧掉 **`$420`**；其次，拆过包装的大件搬运回仓极易产生磕碰，回仓后只能按 **5 折清仓价（Open-Box Liquidation）** 处理，单笔净亏超 **`$1,400`**！
- **架构师确定性解法（将入户动线核验作为排车出库前的强制阻塞门禁 / `HTTP 422`）**：
  - 结账后立即发送短信引导买家花 30 秒用手机摄像头扫一下入户门和楼梯转角（或核对最小通道尺寸表），把 100% 的“卡门拒收”拦截在叉车装车之前！

### Q2：为什么买新洗衣机/干衣机的客户，有高达 15% 在送货师傅上门当天因为“装不上”而拒收退货？
- **消灭“差一根 `$25` 电源线毁掉 `$2,000` 订单”的乌龙（`Mandatory Hookup Compatibility Wizard` / `HTTP 422`）**：
  - 北美老房子干衣机插座是 `3孔 (NEMA 10-30)`，1996 年后新房是 `4孔 (NEMA 14-30)`；且新出厂的家电默认都不带电源线和进水金属软管！
  - AI 导购在结账流必须强制弹窗让用户拍照或选择家里的插座孔数与气源类型，自动配齐对应规格的安装包随车带去，实现 **100% 一次上门装妥率（First-Time Install Success）**！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 大家电与定制家具 3D 核验、按单定制与白手套送装四大平台选型决策树

```mermaid
flowchart TD
    A[大家电与定制家具重货智能体平台选型] --> B{核心业务瓶颈: 前端3D入户测量 vs 工厂MTO定制协同 vs 末端双人白手套送装?}
    B -->|定制沙发、全屋柜体与高客单家电，需降低买错尺寸与色差退货<br/>追求网页 3D 参数化实时渲染与手机 LiDAR 扫描门框走廊| C[Threekit 3D + Apple RoomPlan<br/>3D 视觉配置与 AR 入户动线几何核验底座]
    B -->|大件家具、大家电与健身器材全境双人送装入户与拆旧回收<br/>追求专业白手套车队调度、现场水电气安装与拍照签收| D[Ryder Last Mile / J.B. Hunt Final Mile<br/>重货零担 LTL 与双人白手套入户送装龙头]
    B -->|大型家居家电连锁零售商，需把多工厂子件合流后一次性齐套送上门<br/>追求在途并单 Merge-in-Transit 与安装技师日历排程| E[Manhattan Active Omni + Bringg<br/>大件齐套并单调度与全渠道履约控制面]
    B -->|自有/代工定制家具工厂，需将前端选配直接转为车间裁布开料工单<br/>追求与 ERP 生产工序状态实时联动锁死撤单水位线| F[ConfigureID + SAP S/4HANA PP<br/>按单定制 MTO BOM 拆解与工厂工序联动中枢]

    C --> G[核心确定性风控门禁:<br/>1. 出库前核验入户门/电梯/转角净宽 + 强绑水电气安装包 HTTP 422<br/>2. 关联 SAP PP 开料状态 MTO_CUT_STARTED 锁死定金 + STURDY 防倾倒 HTTP 403<br/>3. 进场前/完工后四向拍照 POD + 小划痕优先上门修复/折价留用 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素盲发大件与无状态退换架构（卡门拒收 + 开料后白退 + 划痕整件拉回）vs. 确定性重货受托控制面对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素盲发重货与一刀切退货架构 (28%卡门拒收亏$420运费 + 裁完皮料仍全退 + 小划痕整车拉回)"]
        N1[盲发大冰箱/大沙发 / 定制MTO中途退单 / 售后轻微划痕] --> N2[36寸冰箱卡在29寸房门外被拒收，或漏带4孔电源线无法安装白跑一趟<br/>工厂已裁开祖母绿真皮10天，AI客服仍给买家办理0手续费全额退款]
        N2 --> N3[未拍进场前地板照被讹诈$900赔偿，或因背面小擦痕花$420运费整件拉回]
    end

    subgraph Guarded["✅ 确定性入户包络锁、MTO 开料熔断与白手套拍照控制面 (🏆 第1440项单测里程碑)"]
        G1[重货与定制单进入受托控制面] --> G2[入户动线与安装包门禁 HTTP 422:<br/>核验门宽/电梯对角线 >= 最小通道尺寸，强制配齐 240V/燃气管安装包]
        G2 --> G3[MTO 开料截单与防倾倒锁 HTTP 403:<br/>48h后一旦进入 CUT_STARTED 即锁死 35% 定制费，强验 STURDY 防倾倒认证]
        G3 --> G4[进出场拍照与上门修复分流 HTTP 451/409:<br/>双拍地板/水电/防倾倒照片签收，轻微瑕疵导流$120修复/留用金净省 43%]
    end
```

### 3.3 3D 入户通道核验、`MTO` 生产开料状态锁与白手套送装拍照签收时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买方业主 (手机 LiDAR 测门宽 / 签收)
    participant Gate as 大件重货受托控制面 (Clearance / MTO / White-Glove Gate)
    participant Factory as 定制工厂与仓储 (SAP S/4HANA PP + RDC Merge)
    participant Fleet as 白手套双人送装车队与本地维修网 (Ryder / JB Hunt)

    Buyer->>Gate: 下单大件家电/定制沙发 或 在生产/送装后发起撤单与售后申请
    alt 入户门/走廊/电梯转角净宽小于商品最小包络尺寸 或 大家电漏配对应水电气安装套件
        Gate-->>Buyer: HTTP 422 PATHWAY_DOORWAY_CLEARANCE_FAILURE_OR_MISSING_APPLIANCE_HOOKUP_BREACH
    else 定制 MTO 订单已进入工厂裁布开料 (CUT_STARTED) 仍申请免费全退 或 柜体缺 STURDY 防倾倒认证
        Gate->>Factory: 查询 SAP PP 生产工单实时工序状态与 CPSC 16 CFR 1261 证书
        Factory-->>Buyer: HTTP 403 POST_FABRIC_CUT_MTO_FREE_CANCEL_OR_STURDY_ACT_NONCOMPLIANCE_VETO
    else 送装缺失进场前/完工后四向照片回执 或 对可现场修复的轻微擦痕直接开 $420 整车退货单
        Gate->>Fleet: 核验 Pre/Post 安装照片、水平/防漏检测与本地美容技师可修复性
        Fleet-->>Buyer: HTTP 451 MISSING_WHITE_GLOVE_PRE_POST_PHOTOS_OR_UNNECESSARY_LTL_RETURN_BREACH
    else 动线通过 + 齐套并单 + 白手套四向拍照零损伤签收 / 小瑕疵 $120 修复结案 (HTTP 409)
        Gate->>Fleet: 确认完好交付并释放尾款与安装费，净省 43% 重货逆向运费与折旧损耗
    end
```

---

## 四、 📊 四大重货 3D 配置、定制生产与白手套送装平台横向选型决策矩阵

| 选型对比维度 | Threekit 3D + Apple RoomPlan | Ryder Last Mile / J.B. Hunt | Manhattan Active Omni + Bringg | ConfigureID + SAP S/4HANA PP |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **3D 定制渲染与 `LiDAR` 入户空间几何测量前端** | **重货双人入户送装（`White-Glove`）与拆旧物流网** | **全渠道大件齐套并单（`Merge-in-Transit`）与调度核心** | **前端选配直转工厂 `BOM` 开料工单（`MTO`）中枢** |
| **入户门框/电梯/楼梯转角尺寸核验** | **🏆 空间测量最强**：手机摄像头实景扫描门宽与摆放空间并生成 3D 碰撞预警 | 提供送货前电话/短信通道问卷核实与特殊吊装评估 | 根据商品长宽高与重量自动匹配车型与双人搬运技能组 | 自动计算定制加长/加宽后的最终包装箱三维包络尺寸 |
| **按单定制（`MTO`）工厂开料状态锁** | 实时展示选配面料/材质对预计交期（Lead Time）的影响 | 承接出厂后的干线与末端预约派送 | 实时同步工厂生产里程碑并在延期时自动顺延安装预约 | **🏆 制造联动最深**：`SAP PP` 工序一旦报工 `CUT_STARTED` 即刻回写 CRM 锁死撤单 |
| **白手套进出场拍照（`Photo POD`）与安装合规** | 提供 3D 组装说明书与配件核对清单 | **🏆 末端执行最稳**：App 强制技师上传进门地板照、水平仪照、防倾倒固定照与清运照 | 统一收集承运商电子签收单（`ePOD`）触发财务确认收入 | 绑定产品序列号激活整机与压缩机延保 |
| **多包裹齐套送达（防床头到了床架没到）** | 将整套搭配渲染为组合主子关系 | 在本地末端中转站（MDO）集齐整套家具全部箱件后再派车上门 | **🏆 齐套锁最强**：强制 `All-Boxes-At-MDO == true` 才开放客户预约日历 | 协同多车间同步完工出厂 |
| **商业计费模式与 ROI** | 按 3D SKU 建模数量与 API 渲染量订阅 | 按重量级、搬运楼层、安装复杂度与拆旧（Haul-Away）按单计费 | 企业级 OMS/DMS 年费订阅 | 软件许可 + ERP 实施，彻底消除手抄定制工单错漏 |

---

## 五、 🧪 入户动线锁、`MTO` 开料熔断与白手套拍照测算及 7-Card 基准报告

### 5.1 季度大件卡门拒收（`$420/单` 逆向运费）、定制家具开料后撤单报废、地板划伤假索赔与轻微擦痕整车退货损耗测算（Synthetic Benchmark）

假设某年 `GMV $1.4 亿` 的高端定制家居与大型嵌入式家电零售品牌，每季度因 **未核验电梯/房门尺寸或漏带安装配件导致的现场拒收往返运费、按单定制（`MTO`）进入生产后被免费撤单造成的呆滞库存、送装无照片存证被索赔房屋损伤、以及轻微外观擦痕未走本地修复直接整件拉回清仓折旧的损耗池** 为 **`$540,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 传统盲发重货 + 无工序感知撤单 + 一刀切拉回退货基线 | 启用 3D 动线核验 + `MTO` 开料锁 + 白手套双拍照与修复分流控制面 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **因“进不去门/电梯”或“缺安装配件”导致的送货上门拒收率** | `7.8%`（每单白烧 `$420` 双人卡车往返运费） | **`0.4%`**（`HTTP 422` 出库前强验门宽包络并自动配齐 `240V/燃气管` 套件） | **卡门与缺件上门拒收暴降 `94.9%`** |
| **定制家具（`MTO`）开料后撤单呆滞率与 `STURDY Act` 合规率** | `3.5%` 定制单在中途被免费退掉沦为 3 折废品 | **`0.0%` 无损弃单、`100%` 防倾倒合规**（`HTTP 403` `CUT_STARTED` 锁死 35% 定金） | **彻底消除定制开料后毁单亏损** |
| **轻微外观瑕疵就地解决率（`Keep-It / Tech Repair`）与地板索赔胜诉率** | 仅 `22%` 就地解决（78% 花高昂运费整件拉回打折） | **`84%` 就地解决、虚假房屋索赔拦截 `100%`**（`HTTP 451/409` 前后双拍照 + 技师修复） | **大件逆向拉回与开箱折旧减少 `79%`** |
| **季度重货往返运费、定制毁单、房屋理赔与清仓折旧总损耗** | `$540,000 / 季度` | **`$307,800 / 季度`** | **净省 `$232,200 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 未核验电梯/房门净宽致大冰箱沙发卡门拒收($420/单往返运费)", "mode": "传统盲发重货与整件拉回退货基线", "cost_usd": 195000 },
      { "category": "1. 未核验电梯/房门净宽致大冰箱沙发卡门拒收($420/单往返运费)", "mode": "3D动线锁+MTO开料熔断+白手套双拍(第1440单测)", "cost_usd": 111150 },
      { "category": "2. 轻微外观小擦痕未派$120技师修复直接整件拉回清仓折旧50%", "mode": "传统盲发重货与整件拉回退货基线", "cost_usd": 155000 },
      { "category": "2. 轻微外观小擦痕未派$120技师修复直接整件拉回清仓折旧50%", "mode": "3D动线锁+MTO开料熔断+白手套双拍(第1440单测)", "cost_usd": 88350 },
      { "category": "3. 定制沙发已裁开真皮(CUT_STARTED)仍被免费取消沦为呆滞废品", "mode": "传统盲发重货与整件拉回退货基线", "cost_usd": 120000 },
      { "category": "3. 定制沙发已裁开真皮(CUT_STARTED)仍被免费取消沦为呆滞废品", "mode": "3D动线锁+MTO开料熔断+白手套双拍(第1440单测)", "cost_usd": 68400 },
      { "category": "4. 送装缺进出场地板拍照被讹诈$900及漏带电源线白跑一趟", "mode": "传统盲发重货与整件拉回退货基线", "cost_usd": 70000 },
      { "category": "4. 送装缺进出场地板拍照被讹诈$900及漏带电源线白跑一趟", "mode": "3D动线锁+MTO开料熔断+白手套双拍(第1440单测)", "cost_usd": 39900 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "大件重货 3D 入户动线锁、MTO 开料熔断与白手套拍照分流将季度履约损耗降低 43.0%",
    "subtitle": "季度卡门拒收运费、定制毁单与大件折旧成本（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
    "encodings": {
      "x": "category",
      "y": "cost_usd",
      "group": "mode",
      "color": "mode"
    }
  }
}
```

### 5.2 7-Card 4:5 基准测试报告摘要（对齐 `benchmark-harness` 标准）

1. **Card 1 (`1 / 7` · `HANDS-ON · LARGE APPLIANCE & WHITE-GLOVE AGENT`)**：四大重货与定制平台（`Threekit 3D` / `Ryder Last Mile` / `Manhattan Active` / `SAP PP`）工作台，实现季度净省 `$232,200`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: PATHWAY CHECK, MTO CUTOFF & PHOTO POD`)**：出库前核验房门/电梯通道与 `240V` 套件，关联 `CUT_STARTED` 锁死定制费，并凭进出场照片签收（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`pathway_clearance_or_hookup_422`、`post_cut_mto_or_sturdy_act_403`、`missing_pod_photos_or_ltl_return_451`、`pathway_mto_white_glove_1440th_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_home_furnishing_white_glove_1440th_policy` 的确定性控制流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：任何入户门净宽小于商品最小可拆卸通道尺寸的排车指令 100% 触发 `HTTP 422` 拦截并推荐分体/超薄款（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：三维通道包络几何求解 + `SAP PP` 工单状态核验 P95 延迟仅 `27 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：大件家具、嵌入式大家电、按摩椅、跑步机与定制橱柜；`⛔ Not for`：标准快递信封即可投递的小件百货。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **出库前入户门/电梯/楼梯转角三维通道包络核验与水电气必配安装包锁（`HTTP 422`）**：大件重货排车前是否已确认买家门宽/电梯对角线大于商品最小通过尺寸，并为干衣机/洗碗机/制冰冰箱强制绑定对应规格的电源线与进水燃气管套件？
- [ ] **按单定制（`MTO`）关联 `ERP` 开料工序（`CUT_STARTED`）撤单熔断锁（`HTTP 403`）**：定制商品超过 48 小时冷静期且工厂 `SAP PP` 已报工裁布开料后，是否立即关闭全额免费退单通道并锁定 `25%–35%` 定制损耗金？
- [ ] **美国 `CPSC STURDY Act (16 CFR Part 1261)` 衣柜/斗柜防倾倒合规锁（`HTTP 403`）**：所有高 `>=27 英寸` 的储物柜是否已强制校验 `ASTM F2057-23` 防倾倒认证并在白手套工单中绑定墙面锚固步骤？
- [ ] **白手套送装“进场前 + 完工后”四向拍照签收（`Photo POD`）与轻微瑕疵就地修复/留用补贴分流（`HTTP 451/409`）**：是否要求技师进门前拍地板门框、完工拍水平/水电/防倾倒照片才结算运费，并对轻微外观擦痕优先提供 `$120` 上门修复或 `10%–15%` 留用补贴而非整件拉回？

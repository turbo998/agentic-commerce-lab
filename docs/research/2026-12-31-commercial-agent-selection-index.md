# 商业智能体当班选型：2026-12-31

[中文 / English](2026-12-31-commercial-agent-selection-index.en.md)

仅计本班已完成独立专题；历史库计数不混入。商业 KPI 为 `not_measured`，架构案例为 `synthetic`，不冒充模型 benchmark。

[离线七卡目录](../../reports/2026-12-31-commerce-selection/index.html)

## 1. 运费已读、配送已选与最终支付批准不能合并

Shopify多配送组与延迟carrier rates，对照D365行履约与专业代码商户适配；逐组选择、顾客确认和checkout回执分层。

[FAQ](../retail-agent-delivery-group-rate-selection-confirmation-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/delivery-group-confirmation/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/delivery-group-confirmation/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/delivery-group-confirmation/architecture.svg)

## 2. 未扣款余量不等于可用凭据预算

部分缺货拆单时，区分 Stripe issued-token 金额预留、卖家 SPT 单次 resolve、Braintree allowance 与企业卡聚合限制。

[FAQ](../retail-agent-multi-purchase-reservation-budget-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/architecture.svg)

## 3. 两个备选组合不能变成两份采购需求

SAP 同项目可属多个组合；D365 只对 Category 行开放备选且原行/备选二选一。Agent 保留报价关系，有权采购员批准具体方案。

[FAQ](../b2b-rfq-overlapping-alternative-bid-identity-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/rfq-alternative-identity/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/rfq-alternative-identity/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/rfq-alternative-identity/architecture.svg)

## 4. 统一币种不能丢掉企业协议价上下文

Travelport 任一新价格 modifier 会替换全部搜索缓存；Duffel 部分多币种税行不能算总额；Amadeus 已选服务和支付币种独立核验。

[FAQ](../business-flight-agent-price-context-tax-currency-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/flight-price-context/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/flight-price-context/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/flight-price-context/architecture.svg)

## 5. 能看见订单不等于能批准退款

Shopify 应用数据审批、顾客身份与 REQUESTED 退货分层；D365 guest lookup 最小显示；Gorgias 社交验证与动作同意分开。

[FAQ](../retail-return-agent-buyer-scope-minimal-data-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/return-buyer-data-scope/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/return-buyer-data-scope/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/return-buyer-data-scope/architecture.svg)

## 6. 从今天升级不等于只改变未来用量

Stripe 模式下的报告时价格、Chargebee 未开票整期追溯改价、Paddle beta 未来单位扣减不同；CSM Agent 先说明操作和计价窗口。

[FAQ](../saas-agent-midterm-usage-price-rating-window-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/architecture.svg)

## 7. Scope 已应用不代表所有证据都在白名单

供应商政策复核需限定 Web IQ Auto 证据类型、隔离来源管理身份，保留 Firecrawl 团队/tag 基线及提取覆盖；政策变化不自动修改合同。

[FAQ](../procurement-agent-approved-source-policy-monitoring-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/architecture.svg)

## 8. 续约事件主体不是实际工具运行身份

同一续约工作流在 Copilot 两种 harness、Foundry toolbox、Agentforce 有不同运行身份；收事件、工具批准和商业计费权分层。

[FAQ](../saas-renewal-agent-event-runtime-principal-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/architecture.svg)

## 9. 解决编辑请求不会自动移除订单商品

Shopify 2026-10 REQUESTED/手动 RESOLVED 与实际编辑分开；Salesforce OM preview/submit 有不同数量及整单退款边界；Agent 按真实状态迁移选路。

[FAQ](../retail-agent-buyer-edit-request-resolution-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/architecture.svg)

## 10. 收礼人退换权不转移购买人付款权

Loop 原生换货通知限制、ReturnGO credit-only 礼品规则、AfterShip 平台特定 resolution 与收礼人补差 checkout；Agent 保留付款人/受益人和通知边界。

[FAQ](../retail-agent-gift-recipient-return-routing-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/architecture.svg)

## 11. 提醒为空不证明没有到期通知义务

Ironclad 缺触发日期会漏提醒，Docusign 图表混合未审建议且有默认筛选；采购 Agent 先对账合同覆盖和字段来源，再提续约/通知建议。

[FAQ](../procurement-agent-contract-renewal-metadata-coverage-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/contract-renewal-metadata-coverage/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/contract-renewal-metadata-coverage/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/contract-renewal-metadata-coverage/architecture.svg)

## 12. 报告航变已接受不等于向航司执行接受

Duffel 原生 accept 与自有 IATA 外部处理报告不同；Travelport 产品/provider 范围和机票服务需验证；Amadeus 票后服务归签约 consolidator。

[FAQ](../business-travel-agent-airline-change-servicing-receipt-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/architecture.svg)

## 13. 可参与报价不代表可创建采购承诺

Oracle prospective 与 spend-authorized 分开；SAP overall Qualified 不覆盖所有品类地区且续审 eligibility 有例外；Coupa CSP 取决于买方配置。

[FAQ](../procurement-agent-supplier-sourcing-spend-eligibility-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/architecture.svg)

## 14. 报告外部退款不会执行真实资金退款

Stripe 第三方收款需真实处理商先执行，再报告 PaymentRecord/关联发票 credit note；PayPal 原生和外部记录有不同来源，Agent 不靠 paid 标签推断资金。

[FAQ](../saas-agent-external-payment-record-reconciliation-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/architecture.svg)

## 15. 心愿单基础价不等于顾客购物车价

commercetools 引用补全不自动选顾客价格；Adobe guest 本地 key、server ID 和 UI scope 不同；Agent 从保存计划转购买时需当前规格/库存/cart 核验。

[FAQ](../retail-agent-saved-shopping-list-cart-revalidation-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/architecture.svg)

## 16. 买方 PO 批准不等于卖方草稿审核

Adobe B2B 公司规则、offline PO 支付名称、最终放单不同；Shopify checkout-to-draft 是卖方审核；当前套餐与支付路径需准确核验。

[FAQ](../b2b-agent-buyer-po-seller-draft-approval-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/architecture.svg)

## 17. 同一客户与分组 key 不保证一张票

Chargebee 同日/币种/收款/支付及税地址规则可分票；Zuora ISS 与 charge family 优先，EA configurable grouping 不倒改已有票。

[FAQ](../saas-agent-subscription-invoice-grouping-eligibility-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/subscription-invoice-grouping-eligibility/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/subscription-invoice-grouping-eligibility/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/subscription-invoice-grouping-eligibility/architecture.svg)

## 18. 单订阅日期赠送不等于整客户促销

Chargebee non-metered schedule 与无日期 item-price override 分开；Stigg promotion 影响该客户所有订阅；Recurly grantor 不是同款私有日期赠送。

[FAQ](../saas-agent-scheduled-feature-concession-scope-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/architecture.svg)

## 19. 商品预测与调拨到店不是同种到货日

Shopify product benefits 与 automated date 分开；MCF 单品 offer 需整单 shipment/fee preview；D365 preview ETA 到店且只准 Employee/Application。

[FAQ](../retail-agent-delivery-date-evidence-scope-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/architecture.svg)

## 20. 部分金额退款不代表只取消一名旅客

Travelport divide 是独立动作并有 parent/child 回执和 NDC channel/carrier 限制；Duffel v2 引用请求为 order scope，CFAR 是 whole-booking。

[FAQ](../business-travel-agent-traveler-subset-cancellation-scope-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/architecture.svg)

## 21. 改 term 不自动移 ramp 日期或保存报价

Salesforce line-ramp 更新返回 context，需后续保存且 header 可部分保留；Zuora 改 term 不自动更新 ramp intervals，缺 metrics 不是零。

[FAQ](../saas-agent-ramp-term-change-persistence-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/architecture.svg)

## 22. 跨年进度归零不等于 VIP 会籍到期

Smile earned progress 非当前余额、calendar 用 UTC；LoyaltyLion qualification 与 membership term 分开；Yotpo current/legacy、store scope 和 refund 重评有别。

[FAQ](../retail-agent-loyalty-tier-progress-membership-clock-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/architecture.svg)

## 23. 月度开票不必重置年度用量阶梯

Orb cumulative limited beta 分 rating/invoice cycle；threshold 是金额触发非日历；Stripe anchor reset 会影响 tiers；already invoiced 不等于 paid。

[FAQ](../saas-agent-rating-invoicing-cadence-separation-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/rating-invoicing-cadence-separation/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/rating-invoicing-cadence-separation/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/rating-invoicing-cadence-separation/architecture.svg)

## 24. 官方认证须匹配真实可采购配置

EPEAT 1.0/2.0 并存，tier/status/country/configuration 分开；ENERGY STAR 认证 model 不等于品牌宣传；再核真实 supplier quote 与 PO 批准。

[FAQ](../procurement-agent-product-certification-evidence-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/architecture.svg)

## 25. 期中加席可能删除原续费减席计划

CSP immediate change 删除 scheduled renewal，减席窗口针对实际可减数量；Google annual 需续费选项/许可准备，assignment 与采购承诺分开。

[FAQ](../saas-agent-seat-rightsizing-renewal-plan-survival-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/seat-rightsizing-renewal-plan-survival/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/seat-rightsizing-renewal-plan-survival/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/seat-rightsizing-renewal-plan-survival/architecture.svg)

## 26. 原链接重发不等于新增下载额度

Shopify 原 resend 保留 count，share/update 新计数且 variant limit 全局；Woo regenerate 丢权限历史，Adobe delivery status/shareability 需按配置。

[FAQ](../retail-agent-digital-delivery-resend-permission-scope-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/architecture.svg)

## 27. Write-off 标 Paid 不等于新增收款

Chargebee write-off 生成 reason-coded adjustment 并令 invoice/schedule Paid；Stripe uncollectible 保持独立坏账状态；async 完成和 journals/现金另核。

[FAQ](../saas-agent-bad-debt-writeoff-cash-reconciliation-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/bad-debt-writeoff-cash-reconciliation/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/bad-debt-writeoff-cash-reconciliation/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/bad-debt-writeoff-cash-reconciliation/architecture.svg)

## 28. 地址完整不证明顾客真实配送意图

Google complete 可仍有 replaced/unconfirmed；US DPV 分缺 unit 与未证实，Smarty 不将缺单元自动无效；Loqate Find 须 Retrieve 才有完整地址。

[FAQ](../retail-agent-checkout-address-intent-validation-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/architecture.svg)

## 29. Flexible ride 邀请不是司机已等候

Uber 缺 scheduling 即 on-demand，flex 需有效 readiness dispatch 和 current trip；Amadeus offer/booking 为预安排；Lyft正文403，细节unknown。

[FAQ](../business-travel-agent-guest-ride-readiness-dispatch-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/architecture.svg)

## 30. 处理一份PDF不等于收齐完整应付票

Azure grouping默认none，composed流程有首instance边界；Textract ExpenseIndex/async分页不是invoice身份；Google预测边界非物理拆分。

[FAQ](../procurement-agent-invoice-packet-logical-document-identity-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/architecture.svg)

## 31. 相同variant不唯一标识顾客定制行

Shopify Ajax key/Checkout UI2026-10 lineID可变，properties整替换；BCv3选项用product_options/version，不能echo价格或删最后行重加。

[FAQ](../retail-agent-cart-line-intent-mutation-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/architecture.svg)

## 32. API失败不自动属于浏览器SLA

Atlassian体验/两类case，Workspace UI与reseller给付，Slack现行公开页；隔离未来生效法律页。

[FAQ](../enterprise-agent-tool-sla-covered-experience-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/architecture.svg)

## 33. 总部收票不授权子公司Checkout用卡

Chargebee三类owner与Checkout/fallback，Zuora owner-transfer surface；旧票、Xero与revenue不自动一致。

[FAQ](../saas-agent-parent-billing-payment-owner-boundary-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/architecture.svg)

## 34. 暂停交易不等于冻结在途付款

D365 preview Payment仍可post旧付款；Oracle26D site与invoice holds、accounting、release不同，不造统一hold API。

[FAQ](../procurement-agent-supplier-hold-transaction-stage-scope-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/architecture.svg)

## 35. 新归属规则不会修复已有差旅费用

Perk Draft可见性、booker/traveler/processor和line粒度；Ramp future-only policy与类型路由，expense编辑不改booking。

[FAQ](../business-travel-agent-expense-import-assignment-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/architecture.svg)

## 36. 两个审批名额不证明两个实际复核人

Ramp Multiple Beta可由共享delegate满足多个名额；Power Automate一人代表group，企业另核actual actors、角色与版本。

[FAQ](../procurement-agent-approval-quorum-actual-human-actors-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/architecture.svg)

## 37. 一小时阈值不保证fallback最多一小时

Exa refresh失败可返任意年龄cache；Firecrawl maxAge/minAge单位和cache-only不同，历史as-of不当当前quote。

[FAQ](../retail-agent-price-evidence-cache-fallback-age-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/architecture.svg)

## 38. 发布新规则不重排全部pending付款

Ramp draft/pending/approved-waiting有不同cutover；Oracle重审有状态条件，D365 activation非业务拒绝。

[FAQ](../b2b-agent-payment-release-policy-cutover-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/architecture.svg)

## 39. 税额零不证明政府验证已通过

Stripe格式/验证/Tax不同；Chargebee可配VIES、outage与三个月时效；身份、票据和资金另核。

[FAQ](../saas-agent-tax-id-verification-calculation-boundary-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/tax-id-verification-calculation-boundary/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/tax-id-verification-calculation-boundary/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/tax-id-verification-calculation-boundary/architecture.svg)

## 40. 税费明细不能相加当对账总额

Duffel税项可不完整/跨币种/null且随订单变价替换；Travelport JSON/UAPI不同，Perk expense又是投影。

[FAQ](../business-travel-agent-airfare-tax-breakdown-evidence-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/architecture.svg)

## 41. 数据平台key不等于可登录客户CRM

Alexandria不登录用户apps；Direct Apollo公司scope与Exa discovery不同，terms/逐项结果和内部写入分别核。

[FAQ](../b2b-agent-company-enrichment-provider-access-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/architecture.svg)

## 42. 已存方式能展示，不代表本次扣款获准

Stripe Checkout Sessions/Elements展示同意与Adyen shopper/merchant token范围对比；顾客选择、本次批准和支付回执分开。

[FAQ](../retail-agent-saved-method-redisplay-charge-consent-selection-faq.md) · [7-Card](../../reports/2026-12-31-commerce-selection/saved-method-display/index.html)

[交互学习页](../../reports/2026-12-31-commerce-selection/saved-method-display/study.html) · [SVG](../../reports/2026-12-31-commerce-selection/saved-method-display/architecture.svg)

AI-assisted architectural synthesis. Official evidence is linked in each FAQ.

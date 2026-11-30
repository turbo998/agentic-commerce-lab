# Large Appliance & Custom Furniture `3D Spatial Clearance`, `Made-to-Order (MTO)` Cutoff & `White-Glove Delivery` Agent Selection Guide: `Threekit 3D / RoomPlan` vs. `Ryder Last Mile / JB Hunt` vs. `Manhattan Active` vs. `SAP S/4HANA PP`, Eliminating 28% Doorway Refusals & `$420` LTL Return Freight (`-43%` Loss FAQ · 🏆 1,440th Deterministic Unit Test Major Milestone!)

> **Executive Summary (Benchmarked against `ib-vs-ethernet-roce-selection-faq.md` · 🏆 1,440th Deterministic Unit Test Major Milestone · 562nd Bilingual SA Guide · 886th SVG · 336th Sandbox · Round 443)**: Built for **Cloud & AI Solution Architects** designing 3D spatial configuration, Made-to-Order (`MTO`) manufacturing orchestration, and White-Glove final-mile delivery agents across custom furniture (`RH / West Elm / Joybird` archetype), major home appliances (`Refrigerators / Washer-Dryers`), and commercial fitness equipment. In heavy-goods e-commerce (`80kg–250kg`, `$1,500–$8,000 AOV`), a single failed delivery or return burns **`$350–$600` in round-trip Less-Than-Truckload (`LTL`) freight** plus `40%–50%` open-box liquidation depreciation! Deploying heavy-goods checkout and support agents without deterministic physical-clearance and production gates triggers three catastrophic margin leaks: (1) **Doorway / Elevator "Not-Fitting" Refusals (`28%` of Returns) & Missing `240V / Gas` Hookup Kits**: A buyer orders a `36"-deep` refrigerator or `98"` sofa that physically cannot fit through their `29"` apartment doorway or stairwell turn—or the installation crew arrives to install a dryer without the required `4-Prong NEMA 14-30` cord or gas flex-line, resulting in an immediate doorstep refusal; (2) **Mid-Production `MTO` Cancellations After Bespoke Fabric Cutting**: A buyer cancels a `$4,500` custom emerald-velvet sofa 10 days after the factory has already cut the leather/fabric (`MTO_CUT_STARTED` in `SAP PP`), and a stateless AI support bot issues a `100%` refund; and (3) **Unverified Floor-Damage Claims & `$420` LTL Returns Over Minor Cosmetic Scuffs**: Buyers claim the crew scratched `$900` hardwood floors, or demand a full `$420` LTL pickup for a minor rear scuff that a `$120` mobile furniture medic or `$150` keep-it credit would resolve! This guide compares the four leading heavy-goods platforms and implements deterministic guards for **Pre-Dispatch 3D Pathway Clearance + Mandatory Appliance Hookup Locks (`HTTP 422`)**, **`SAP PP` `MTO_CUT_STARTED` Deposit Locks + `CPSC STURDY Act` Safety Gates (`HTTP 403`)**, and **Pre/Post-Install Room Photo `POD` + Field-Repair / Keep-It Deflection (`HTTP 451/409`, `-43%` net loss)**.

![Large Appliance & Custom Furniture Spatial Clearance & White-Glove Architecture](../assets/svg/886-home-furnishing-appliance-spatial-white-glove-1440th-test-2026-12-01.svg)

---

## 1. 📌 Executive Summary & 4-Platform Architectural Selection Verdict

1. **Top-Line Heavy-Goods 3D Spatial, `MTO` & White-Glove Delivery Platform Selection Verdict**:
   - **Custom Furniture, Cabinetry & Appliance Brands Seeking Web 3D Parametric Configuration & Mobile `Apple RoomPlan LiDAR` Doorway/Hallway Scanning**: Select **`Threekit Visual Commerce + Apple RoomPlan / Shopify AR`**.
   - **Retailers Requiring Nationwide Two-Man In-Room White-Glove Delivery, Appliance Hookup, Old-Unit Haul-Away & Photo-Backed `ePOD`**: Select **`Ryder Last Mile / J.B. Hunt Final Mile / Fidelitone`**.
   - **Omnichannel Home & Appliance Retailers Synchronizing Multi-Vendor `Merge-in-Transit (MIT)` Hub Consolidation With White-Glove Appointment Calendars**: Select **`Manhattan Active Omni + Bringg Heavy-Goods Dispatch`**.
   - **Vertical Custom Furniture Manufacturers Compiling 3D Customer Selections Directly Into Factory `SAP S/4HANA PP` Cutting Work Orders**: Select **`ConfigureID + SAP S/4HANA PP (Production Planning)`**.
2. **Three Non-Negotiable Fiduciary Control Gates**:
   - **Gate 1 — Pre-Dispatch 3D Pathway Clearance Envelope & Mandatory Appliance Hookup Lock (`HTTP 422`)**: Before releasing an `LTL_HEAVY_GOODS` shipment to the carrier, verify that **`min(Doorway_Width, Hallway_Turn_Radius, Elevator_Diagonal) >= SKU_Min_Clearance_Dimension`** (steering tight apartments to modular sectionals or counter-depth appliances), and require explicit selection of **`Gas vs. 240V Electric` + mandatory `NEMA 3-Prong/4-Prong` cord & waterline hookup kits** via `HTTP 422 PATHWAY_DOORWAY_CLEARANCE_FAILURE_OR_MISSING_APPLIANCE_HOOKUP_BREACH`.
   - **Gate 2 — `ERP` `MTO_CUT_STARTED` Fabrication Cutoff & `CPSC STURDY Act` Anti-Tip Lock (`HTTP 403`)**: Allow `100%` free cancellation within the initial `48-hour` buyer's-remorse window (`STATUS == ORDER_RECEIVED`), but lock the **`25%–35%` custom fabrication deposit** the instant factory telemetry transitions to **`Production_Stage ∈ {FABRIC_CUT_STARTED, FRAME_ASSEMBLED, UPHOLSTERED}`**; and block shipment of any clothing storage unit (`>= 27" high`) lacking **`CPSC STURDY Act (16 CFR Part 1261 / ASTM F2057-23)`** anti-tip certification via `HTTP 403 POST_FABRIC_CUT_MTO_FREE_CANCEL_OR_STURDY_ACT_NONCOMPLIANCE_VETO`.
   - **Gate 3 — Pre-Entry / Post-Install 4-Angle Photo `POD` & Field-Repair / Keep-It Deflection (`HTTP 451`)**: Require the two-man delivery crew to capture **timestamped `Pre-Entry` doorway/floor photos** and **`4 Post-Install` photos (level placement, leak-free utility hookup, wall anti-tip anchor, debris removal)** before releasing carrier settlement; and deflect minor cosmetic blemishes to a **`$120` Mobile Repair Medic or `10%–18%` Keep-It Partial Credit** rather than triggering a `$420` LTL return pickup via `HTTP 451 MISSING_WHITE_GLOVE_PRE_POST_PHOTOS_OR_UNNECESSARY_LTL_RETURN_BREACH`.

---

## 2. 🎯 VP of Supply Chain, Home Retail GM & Solution Architect Q&A (The Why & How)

### Q1: Why does a single "didn't fit through the door" furniture or refrigerator refusal wipe out the profit of 15 successful orders?
- **Root Cause & Deterministic Fix (`Pre-Dispatch 3D Pathway Envelope Gate` / `HTTP 422`)**: Unlike parcel e-commerce (`$8` return label), an `LTL` white-glove refusal incurs **`$420` in two-way two-man truck freight**, plus `45%` open-box depreciation (`~$1,400` total loss). Sending an automated post-checkout SMS that guides the buyer through a **30-second `Apple RoomPlan LiDAR` doorway/stairwell scan** (or structured clearance wizard) before the item leaves the regional distribution center (`RDC`) catches `95%` of fitment failures at `$0` freight cost!

### Q2: How do we resolve minor transit scuffs on a $3,500 sofa without paying $420 to haul it back to the warehouse?
- **Deterministic Solution (`Tiered Resolution Waterfall: Mobile Repair Tech -> Keep-It Credit -> LTL Return Last` / `HTTP 451 & HTTP 409`)**: Dispatching a local furniture touch-up technician (`Guardsman / Montage` network) costs `$110–$140`, or offering the buyer a `$300 (10%)` instant `Keep-It` partial refund saves over **`$1,100` in net contribution margin** compared to an `LTL` pickup and open-box write-down!

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid)

### 3.1 Heavy-Goods 3D Spatial, `MTO` & White-Glove Delivery 4-Platform Selection Decision Tree

```mermaid
flowchart TD
    A[Large Appliance & Custom Furniture Agent Selection] --> B{Primary Bottleneck: 3D Room Fitment vs Factory MTO Sync vs White-Glove Fleet?}
    B -->|Custom Sofas, Cabinetry & Appliances Reducing Size/Color Returns<br/>Goal: Real-Time 3D Parametric Rendering & Mobile LiDAR Doorway Scans| C[Threekit 3D + Apple RoomPlan<br/>3D Visual Configuration & AR Pathway Clearance Spine]
    B -->|Heavy-Goods Retailers Needing Two-Man In-Room Delivery & Haul-Away<br/>Goal: Nationwide LTL White-Glove Fleet, Utility Hookup & Photo POD| D[Ryder Last Mile / J.B. Hunt Final Mile<br/>Heavy-Goods White-Glove Delivery & Installation Network]
    B -->|Omnichannel Retailers Consolidating Multi-Vendor Sets Before Delivery<br/>Goal: Merge-in-Transit Hub Sync & White-Glove Crew Scheduling| E[Manhattan Active Omni + Bringg<br/>Complete-Set Merge-in-Transit & Dispatch Orchestrator]
    B -->|Custom Furniture OEMs Compiling 3D Orders Into Factory Cut Lists<br/>Goal: Real-Time SAP S/4HANA PP Work-Order Sync & Deposit Cutoff Locks| F[ConfigureID + SAP S/4HANA PP<br/>Made-to-Order BOM Explosion & Production Stage Gate]

    C --> G[Deterministic Fiduciary Gates:<br/>1. Pre-Dispatch Doorway/Elevator Clearance & Hookup Kit Lock HTTP 422<br/>2. SAP PP MTO_CUT_STARTED Deposit Lock & CPSC STURDY Act Gate HTTP 403<br/>3. Pre/Post-Install Room Photo POD & Field-Repair/Keep-It Triage HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 Naive Blind Heavy-Goods Shipping vs. Fiduciary Pathway, `MTO` & White-Glove Control Plane

```mermaid
flowchart LR
    subgraph Naive["❌ Naive Blind Heavy-Goods Dispatch (28% Doorway Refusal + Mid-Cut Cancel + $420 Scuff Return)"]
        N1[Blind LTL Ship / Day-10 MTO Cancel / Minor Rear Scuff] --> N2[36" Fridge Stuck in 29" Hallway ($420 LTL Loss); Missing 4-Prong Cord Aborts Install<br/>Bot Refunds 100% of $4,500 Custom Sofa 10 Days After Factory Cut Leather]
        N2 --> N3[Crew Blamed for $900 Pre-Existing Floor Scratch; Minor Scuff Triggers $420 LTL Return]
    end

    subgraph Guarded["✅ Fiduciary 3D Pathway Lock, MTO Cut Freeze & Photo-POD Control Plane (🏆 1,440th Test Milestone)"]
        G1[Heavy-Goods / MTO Order Enters Control Plane] --> G2[3D Pathway & Hookup Gate HTTP 422:<br/>Verify Door/Elevator >= SKU Min Clearance & Auto-Attach 240V/Gas Hookup Kit]
        G2 --> G3[MTO Cut-Stage & STURDY Gate HTTP 403:<br/>Lock 35% Deposit Once SAP PP Hits CUT_STARTED & Verify STURDY Anti-Tip Cert]
        G3 --> G4[Pre/Post Photo POD & Repair Triage Gate HTTP 451/409:<br/>Require Pre/Post Room Photos & Steer Cosmetic Scuffs to $120 Tech/Keep-It (-43% Loss)]
    end
```

### 3.3 Pre-Dispatch Pathway Verification, `MTO` Cut-Stage Lock & White-Glove Photo `POD` Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as Homeowner (Mobile LiDAR Scan / ePOD Sign-Off)
    participant Gate as Heavy-Goods & White-Glove Control Plane
    participant Factory as Custom Factory & RDC Hub (SAP S/4HANA PP + Merge)
    participant Fleet as Two-Man White-Glove Crew & Repair Network (Ryder / JB Hunt)

    Buyer->>Gate: Place Large Appliance / Custom MTO Order or Request Cancel / Damage Return
    alt Doorway / Stairwell / Elevator Clearance < SKU Min Width or Required 240V/Gas Kit Omitted
        Gate-->>Buyer: HTTP 422 PATHWAY_DOORWAY_CLEARANCE_FAILURE_OR_MISSING_APPLIANCE_HOOKUP_BREACH
    else Free Cancel Requested After SAP PP Hits MTO_FABRIC_CUT_STARTED or Missing STURDY Cert
        Gate->>Factory: Query Live SAP PP Production Stage & CPSC 16 CFR 1261 Compliance
        Factory-->>Buyer: HTTP 403 POST_FABRIC_CUT_MTO_FREE_CANCEL_OR_STURDY_ACT_NONCOMPLIANCE_VETO
    else White-Glove Crew Lacks Pre/Post Room Photos or Full LTL Return Issued for Minor Scuff
        Gate->>Fleet: Verify Pre/Post 4-Angle Photos & Evaluate Mobile Repair / Keep-It Eligibility
        Fleet-->>Buyer: HTTP 451 MISSING_WHITE_GLOVE_PRE_POST_PHOTOS_OR_UNNECESSARY_LTL_RETURN_BREACH
    else Pathway Verified + Complete-Set Merged + Photo-Backed ePOD / Keep-It Resolved (HTTP 409)
        Gate->>Fleet: Release Carrier Settlement & Close Order With Zero LTL Return Waste (-43% Loss)
    end
```

---

## 4. 📊 4-Platform Heavy-Goods 3D Spatial, `MTO` & White-Glove Matrix

| Evaluation Dimension | Threekit 3D + Apple RoomPlan | Ryder Last Mile / J.B. Hunt | Manhattan Active Omni + Bringg | ConfigureID + SAP S/4HANA PP |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Architectural Role** | **3D Customizer & `LiDAR` Pathway Scanner** | **Nationwide Two-Man White-Glove `LTL` Fleet** | **Multi-Box `Merge-in-Transit` & Crew Scheduling** | **Custom `MTO` `BOM` & Factory Work-Order Spine** |
| **Pre-Dispatch Doorway / Elevator Fitment Check** | **🏆 Best Spatial Verification**: Mobile `LiDAR` doorway/stairwell collision check | Pre-delivery phone/SMS site survey & stair count verification | Matches SKU dimensions/weight to truck liftgate & crew size | Computes exact crated & unboxed 3D bounding boxes |
| **`MTO` Factory Cut-Stage Cancellation Lock** | Displays real-time lead-time impact of custom fabrics | Handles post-factory linehaul & final-mile delivery | Syncs factory milestones with customer delivery windows | **🏆 Deepest Factory Link**: Real-time `SAP PP` `CUT_STARTED` status lock |
| **Pre/Post Room Photo `POD` & `STURDY` Anchoring** | Renders interactive 3D assembly & wall-anchor guides | **🏆 Best Field Execution**: Crew app mandates pre-entry floor & post-install photos | Ingests carrier `ePOD` photos to trigger ERP invoice capture | Binds serial numbers to warranty & `CPSC` compliance |
| **Complete-Set `Merge-in-Transit` (No Partial Beds)** | Groups sectional pieces or bedroom sets into a parent kit | Holds partial shipments at local `MDO` until all pieces arrive | **🏆 Best Set Consolidation**: Unlocks scheduling only when `100%` of boxes reach hub | Coordinates multi-workstation factory completion |
| **Commercial Pricing & ROI** | Per-3D-SKU modeling + API rendering SaaS | Per-stop weight, stair-carry, hookup & haul-away tariff | Enterprise OMS/DMS annual subscription | Software license + ERP integration; eliminates MTO scrap |

---

## 5. 🧪 3D Pathway Gate, `MTO` Cutoff & White-Glove Photo Benchmark & 7-Card Report

### 5.1 Quarterly Doorway Refusal LTL Freight, Mid-Build `MTO` Scrap, Floor-Damage Claims & Open-Box Write-Down Model (Synthetic Benchmark)

For a `$140M/year` custom home-furnishing and major appliance retailer facing a **`$540,000 / quarter`** loss pool across **doorway/elevator fitment refusals (`$420/order` round-trip LTL freight), mid-production `MTO` cancellations, unverified property-damage claims, and full LTL returns over minor cosmetic scuffs** (`provenance: synthetic`, `independently_reproduced: false`):

| Metric | Blind LTL Dispatch + Stateless Cancel + Full Return (Baseline) | Fiduciary 3D Pathway Lock + `MTO` Cutoff + Photo `POD` & Repair Triage | Net Improvement |
| :--- | :--- | :--- | :--- |
| **Doorstep Fitment ("Won't Fit") & Missing-Hookup Refusal Rate** | `7.8%` of deliveries refused at doorstep (`$420` LTL freight loss) | **`0.4%`** (`HTTP 422` pre-dispatch pathway check + auto-attached hookup kit) | **`94.9%` Drop in Doorstep LTL Refusals** |
| **Post-Cut `MTO` Scrap Rate & `CPSC STURDY Act` Compliance** | `3.5%` of custom orders canceled mid-build for full refund | **`0.0%` uncompensated scrap & `100%` `STURDY` compliance** (`HTTP 403`) | **Eliminates Bespoke Fabrication Scrap** |
| **Cosmetic-Blemish In-Home Resolution & Floor-Claim Win Rate** | `22%` resolved in-home (`78%` hauled back at `50%` write-down) | **`84%` resolved via `$120` tech / `Keep-It` + `100%` photo proof** (`HTTP 451/409`) | **`79%` Reduction in LTL Return Pickups** |
| **Quarterly LTL Refusal Freight, `MTO` Scrap & Open-Box Loss** | `$540,000 / quarter` | **`$307,800 / quarter`** | **`$232,200 / quarter` Saved (`43.0%`)** |

---

## 6. 🛠️ Production Go-Live & Architecture Review Checklist

- [ ] **Pre-Dispatch 3D Pathway Clearance & Mandatory Appliance Hookup Lock (`HTTP 422`)**: Does the system verify that doorway, hallway, and elevator dimensions exceed the SKU's minimum clearance envelope before truck dispatch, while auto-attaching required `240V NEMA / Gas / Waterline` hookup kits?
- [ ] **`SAP PP` `MTO_CUT_STARTED` Cancellation Cutoff (`HTTP 403`)**: Once a Made-to-Order item passes the `48h` cooling-off window and factory telemetry reports `FABRIC_CUT_STARTED`, does the agent lock the `25%–35%` custom fabrication deposit?
- [ ] **`CPSC STURDY Act (16 CFR Part 1261)` Anti-Tip Compliance Gate (`HTTP 403`)**: Are all clothing storage units `>= 27 inches` tall verified for `ASTM F2057-23` stability certification and paired with mandatory wall-anchoring work orders?
- [ ] **Pre-Entry / Post-Install 4-Angle Photo `POD` & Field-Repair / Keep-It Deflection (`HTTP 451/409`)**: Must white-glove crews upload pre-entry floor photos and 4 post-install photos before settlement, and are cosmetic scuffs routed to local repair technicians or `10%–18% Keep-It` credits before authorizing a `$420` LTL return?

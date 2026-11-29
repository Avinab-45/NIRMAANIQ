# Nirmaan IQ — End-to-End Progress Monitoring & BOQ Integration Architecture

## 1. Executive Philosophy & Progress Paradigm

A fundamental flaw of naive computer vision applications in construction is attempting to calculate completed physical volume (e.g. cubic meters of concrete or metric tons of steel) directly from 2D pixel areas. In real job sites, camera perspective, lens distortion, variable standoff distances, and occlusions make uncalibrated pixel-to-volume math mathematically undefensible and financially dangerous.

Nirmaan IQ implements a rigorous **Multi-Modal Progress Integration Methodology**:

$$\mathbf{Progress} = \mathbf{Image\ Comparison\ (Visual\ Delta)} + \mathbf{Project\ Plans\ (Schedule\ Milestones)} + \mathbf{BOQ\ Quantities\ (Measured\ Quantities)}$$

```mermaid
graph TD
    subgraph Multi-Modal Inputs
        Photos[Site Photos / Drone Imagery]
        BOQ[Bill of Quantities - BOQ Line Items & Units]
        Schedule[Project Schedule & Baseline Milestones]
        FieldMeas[Field Measurement Logs - Total Station / BIM / Manual]
    end

    subgraph AI Vision & Alignment Engine
        YOLO[YOLO11s-seg Instance Segmentation]
        Align[OpenCV Homography & Change Mask]
        VisualEv[Visual Evidence Matrix & Confidence Scores]
        Photos --> YOLO & Align
        YOLO & Align --> VisualEv
    end

    subgraph Progress Correlation & Audit Engine
        Match[Semantic Class-to-Activity Correlator]
        Audit[Multi-State Progress & Overrun Validator]
        WeightCalc[Weighted Progress Aggregator]
        VisualEv & BOQ & FieldMeas --> Match
        Schedule --> Match
        Match --> Audit --> WeightCalc
    end

    subgraph Human Verification & Governance
        HitL[Human-in-the-Loop Review Dashboard]
        Approved[(PostgreSQL Verified Progress Tables)]
        Audit -->|Flagged Overruns / Discrepancies| HitL
        HitL -->|Project Manager Sign-Off| Approved
        WeightCalc -->|Validated Records| Approved
    end
```

---

## 2. Multi-State Progress & Verification Rules

Every line item in the project BOQ transitions through deterministic audit states:

| Status Code | Condition Description | System Action & Governance |
| :--- | :--- | :--- |
| `NOT_STARTED` | Planned $>0$, Verified $=0$, Visual Evidence $=0$. | Normal scheduled state. |
| `VISUAL_CHANGE_DETECTED_AWAITING_FIELD_MEASUREMENT` | Visual evidence of permanent work detected by YOLO11, but field engineer has not logged physical measurement. | **Triggers Inspection Alert**: Prompts site engineer to conduct physical measurement. |
| `VERIFIED_WITH_VISUAL_EVIDENCE` | Field measurement logged ($>0$) AND YOLO11 detects corresponding structural components. | **Green Audit Pass**: Progress accepted and credited to total. |
| `WARNING_UNVERIFIED_MEASUREMENT_NO_VISUAL_MATCH`| Field measurement logged ($>0$) but YOLO11 detects NO visual components in zone photos. | **Yellow Warning**: Possible occlusion or erroneous billing entry. Requires supervisor review. |
| `FLAGGED_QUANTITY_OVERRUN_REQUIRES_AUDIT`| Verified quantity exceeds planned BOQ quantity ($\text{Qty}_{\text{actual}} > \text{Qty}_{\text{planned}}$). | **Red Gate Lock**: Blocks automatic contractor payment approval until variation order is signed. |

---

## 3. Mathematical Progress Calculation Formulas

### 3.1 Individual Activity Progress
For each BOQ item $i$ with planned quantity $Q_{\text{planned}, i}$ and verified field measurement $Q_{\text{actual}, i}$:
$$\text{Progress}_i = \min\left(100.0, \; \frac{Q_{\text{actual}, i}}{Q_{\text{planned}, i}} \times 100.0\right) \quad (\text{if } Q_{\text{planned}, i} > 0)$$

### 3.2 Overall Project Weighted Completion
Each BOQ activity is assigned a financial or engineering weight $W_i$ based on contract value or schedule criticality:
$$\mathbf{P}_{\text{overall}} = \frac{\sum_{i=1}^{M} W_i \cdot \text{Progress}_i}{\sum_{i=1}^{M} W_i}$$

Where:
- $M$: Total number of active BOQ line items in the project or zone.
- $W_i$: Contractual weight of item $i$ ($\sum W_i = 100$ or Total Contract Value).

---

## 4. PostgreSQL Relational Schema Design

To persist visual evidence, bounding boxes, segmentation masks, and verified measurements, Nirmaan IQ establishes the following relational architecture:

```mermaid
erDiagram
    PROJECTS ||--o{ ZONES : contains
    ZONES ||--o{ SITE_PHOTOS : captures
    SITE_PHOTOS ||--o{ VISION_DETECTIONS : identifies
    PROJECTS ||--o{ BOQ_ITEMS : specifies
    BOQ_ITEMS ||--o{ PROGRESS_MEASUREMENTS : tracks
    PROGRESS_MEASUREMENTS ||--o{ VISUAL_AUDIT_LOGS : verifies

    PROJECTS {
        uuid id PK
        string project_name
        string contractor_name
        timestamp created_at
    }
    BOQ_ITEMS {
        uuid id PK
        uuid project_id FK
        string item_code
        string description
        string unit
        numeric planned_quantity
        numeric unit_rate
        numeric weight
    }
    SITE_PHOTOS {
        uuid id PK
        uuid zone_id FK
        string photo_url
        timestamp capture_time
        numeric camera_heading
    }
    VISION_DETECTIONS {
        uuid id PK
        uuid photo_id FK
        string class_name
        numeric confidence
        jsonb box_xyxy
        jsonb polygon_mask
    }
    PROGRESS_MEASUREMENTS {
        uuid id PK
        uuid boq_item_id FK
        numeric measured_quantity
        numeric progress_percent
        string audit_status
        timestamp measurement_date
        uuid verified_by_user_id
    }
    VISUAL_AUDIT_LOGS {
        uuid id PK
        uuid measurement_id FK
        uuid photo_id FK
        numeric alignment_confidence
        boolean human_approved
        timestamp approval_time
    }
```

---

## 5. Human-in-the-Loop Governance Protocol

1. **AI As Auditor, Not Signatory**:
   The AI model generates observations, change masks, and audit flags. It never executes binding financial approvals autonomously.
2. **Discrepancy Escalation**:
   When `WARNING_UNVERIFIED_MEASUREMENT_NO_VISUAL_MATCH` or `FLAGGED_QUANTITY_OVERRUN_REQUIRES_AUDIT` occurs, the Java Spring Boot backend queues a review ticket to the Senior Project Manager's dashboard.
3. **Immutable Audit Trail**:
   Every approval action records the user UUID, timestamp, previous vs current verified quantities, and linked site photos, ensuring full compliance with ISO 9001 and construction dispute resolution standards.

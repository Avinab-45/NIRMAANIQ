# Nirmaan IQ — Unified Construction Ontology & Class Mapping Specification

## 1. Domain Taxonomy & Ontology Design

Construction environments exhibit extreme visual complexity, containing permanent structural components, temporary works, heavy equipment, and active personnel. To support accurate **progress monitoring**, **safety compliance**, and **BOQ quantity verification**, Nirmaan IQ establishes a unified 10-class ontology categorized into four functional construction domains:

```mermaid
graph TD
    Taxonomy[Nirmaan IQ Construction Domain Ontology]
    
    Taxonomy --> PW[Permanent Structural Works]
    Taxonomy --> TW[Temporary Works & Safety]
    Taxonomy --> EQ[Heavy Machinery & Plant]
    Taxonomy --> PPE[Site Personnel & PPE]

    PW --> C1[structural_column - ID 4]
    PW --> C2[structural_beam - ID 5]
    PW --> C3[structural_slab - ID 6]
    PW --> C4[rebar_bundle - ID 7]

    TW --> C5[scaffolding - ID 8]
    TW --> C6[barrier - ID 9]

    EQ --> C7[machinery - ID 3]

    PPE --> C8[worker - ID 0]
    PPE --> C9[hardhat - ID 1]
    PPE --> C10[safety_vest - ID 2]
```

---

## 2. Master 10-Class Target Specification

| Class ID | Target Class Name | Domain Category | Physical Construction Definition & BOQ Relevance |
| :---: | :--- | :--- | :--- |
| **0** | `worker` | Personnel | Human beings on active job site. Used for site activity verification, labor productivity tracking, and safety compliance. |
| **1** | `hardhat` | Safety PPE | Rigid safety helmet worn on head. Verifies OSHA/ISO safety protocol compliance. |
| **2** | `safety_vest` | Safety PPE | High-visibility fluorescent reflective torso vest. Verifies safety compliance and worker visibility. |
| **3** | `machinery` | Plant & Equipment | Mobile and stationary civil equipment (Excavators, Cranes, Concrete Transit Mixers, Bulldozers, Dump Trucks). |
| **4** | `structural_column` | Permanent Works | Vertical load-bearing reinforced concrete or steel structural columns. Directly correlates to BOQ RCC Column casting. |
| **5** | `structural_beam` | Permanent Works | Horizontal load-bearing reinforced concrete or steel framing elements. Correlates to BOQ RCC Beam activities. |
| **6** | `structural_slab` | Permanent Works | Horizontal floor/roof slabs (formwork, fresh pour, or cured concrete deck). Correlates to BOQ Slab Casting (m³ / m²). |
| **7** | `rebar_bundle` | Permanent Works | Reinforcement steel bar bundles, laid reinforcement mats, or stirrups prior to concrete pour. Correlates to Rebar Tonnage. |
| **8** | `scaffolding` | Temporary Works | Modular steel staging, scaffolding towers, and formwork falsework. Correlates to Staging/Shoring enablements. |
| **9** | `barrier` | Temporary Works | Perimeter safety fencing, trench guardrails, orange safety cones, and barricades. Correlates to Site Security & Safety. |

---

## 3. Cross-Dataset Semantic Mapping Table

The following matrix maps source classes from the 7 surveyed datasets into the unified Nirmaan IQ schema:

| Source Dataset | Source Class Name | Nirmaan IQ Target Class | Action / Mapping Justification |
| :--- | :--- | :--- | :--- |
| **Roboflow (ntuce)** | `person`, `human`, `labor` | `worker` | Standardized to unified personnel entity. |
| **Roboflow (ntuce)** | `helmet`, `hard_hat`, `safety_hat`| `hardhat` | Normalized nomenclature. |
| **Roboflow (ntuce)** | `vest`, `hi-vis`, `reflective_jacket`| `safety_vest` | Normalized nomenclature. |
| **Roboflow (ntuce)** | `excavator`, `crane`, `truck`, `loader`| `machinery` | Consolidated: Progress monitoring requires equipment presence verification rather than sub-model distinction. |
| **Roboflow / Civil** | `column`, `pillar`, `vertical_pier`| `structural_column` | Mapped to vertical structural element. |
| **Roboflow / Civil** | `beam`, `girder`, `lintel` | `structural_beam` | Mapped to horizontal framing element. |
| **Roboflow / Civil** | `slab`, `concrete_floor`, `deck` | `structural_slab` | Mapped to planar structural deck. |
| **Roboflow / Civil** | `rebar`, `steel_mesh`, `reinforcement`| `rebar_bundle` | Mapped to reinforcement materials. |
| **Roboflow / Civil** | `scaffold`, `staging`, `shoring` | `scaffolding` | Grouped under temporary structural staging. |
| **Roboflow / Civil** | `fence`, `guardrail`, `barricade`, `cone`| `barrier` | Grouped under site safety containment. |
| **Mendeley Time-Series**| Unlabeled progression frames | *Feature Alignment* | Mapped via ORB feature descriptors; no class mutation. |
| **MACO (Quarantined)** | `concrete_pump`, `backhoe`, `roller` | `machinery` (Design Ref) | Conceptual validation for heavy plant ontology. |
| **Kaggle PPE Dataset** | `NO-Hardhat`, `NO-Safety Vest` | *Excluded* | Background negative samples; not mapped to positive classes to avoid negative annotation ambiguity. |
| **E-verse / BIM** | `Structural Column`, `Structural Framing` | `structural_column`, `structural_beam` | Aligns directly with IFC4 BIM classes `IfcColumn` and `IfcBeam`. |

---

## 4. Ambiguity Resolution & Boundary Rules

### 4.1 Formwork vs. Cured Concrete (`structural_slab` vs `scaffolding`)
- **Challenge**: Slab soffit formwork (shuttering) is physically supported by scaffolding towers.
- **Rule**: Vertical and diagonal steel tubular members are annotated as `scaffolding`. Horizontal timber/plywood decking or freshly poured concrete tops are annotated as `structural_slab`. In the progress calculation engine, the detection of `scaffolding` without cured concrete signals *Staging in Progress*, whereas visual evidence of finished planar surfaces signals *Slab Completed*.

### 4.2 Rebar Mats vs. Raw Steel Storage (`rebar_bundle`)
- **Challenge**: Uncut raw rebar laying in yards vs placed rebar awaiting concrete pour.
- **Rule**: Any bundle of parallel steel reinforcement or tied rebar cage is tagged as `rebar_bundle`. In spatial progress estimation, a `rebar_bundle` situated within an active column/slab boundary is flagged as *Rebar Tying Active*, while stacks in peripheral zones are flagged as *Material Staged*.

### 4.3 Mobile Plant vs Stationary Equipment (`machinery`)
- **Challenge**: Tower cranes, concrete pump trucks, and handheld vibrating tampers.
- **Rule**: Motorized industrial plant exceeding 500 kg operating weight is classified as `machinery`. Handheld power tools are excluded to prevent false positives with worker accessories.

---

## 5. Construction Domain Validity Assessment

The 10-class schema was assessed against international civil engineering practice (BS 5975, ACI 318, IS 456):
1. **Critical Path Alignment**: Columns, beams, slabs, and rebar represent the structural critical path in RCC frame buildings. Tracking these four entities captures $>75\%$ of structural milestones.
2. **Safety Compliance**: Hardhats and vests provide immediate real-time safety indices for project health audits.
3. **Productivity Index**: Worker and machinery density per zone enables dynamic labor-to-output productivity calculations when correlated with weekly progress logs.

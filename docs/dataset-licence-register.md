# Nirmaan IQ — Dataset Licence & Legal Compliance Register

## 1. Compliance Policy & Governance Framework

Nirmaan IQ is designed for commercial deployment by general contractors, infrastructure developers, and project owners. To ensure absolute intellectual property integrity and freedom to operate, all datasets integrated into the training, validation, or benchmarking pipelines are audited under strict open-source and commercial licensing criteria.

### Compliance Criteria:
1. **Commercial Exploitation Right**: Models trained on the dataset must be legally deployable in commercial SaaS offerings.
2. **Derivative Works & Modification**: Permission to clean, re-label, augment, crop, and convert annotations into YOLO11 segmentation format.
3. **Attribution & Notice Maintenance**: Adherence to specific copyright notice requirements in project documentation and release manifests.
4. **Data Privacy & Personally Identifiable Information (PII)**: Worker facial features and vehicle license plates must be handled compliant with privacy regulations (blurred or low resolution).

---

## 2. Multi-Dataset Licence Register

| ID | Dataset Name & Origin | Primary URL / Source | Licence Type | Commercial Use Allowed? | Derivative Works Allowed? | Attribution Requirement | Nirmaan IQ Compliance Plan |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DS-01** | **Roboflow Construction Instance Segmentation** (ntuce-87the) | `https://universe.roboflow.com/` | **CC BY 4.0** | Yes | Yes | **Required**: Cite original author/repository in documentation. | Full attribution maintained in `docs/dataset-audit.md` and release notes. Re-annotated into 10 unified classes. |
| **DS-02** | **Mendeley Data Construction Progress Time-Series** (ww7rt2rnk6) | `https://data.mendeley.com/datasets/ww7rt2rnk6` | **CC BY 4.0** | Yes | Yes | **Required**: Cite Mendeley DOI & authors. | Utilized for fixed-camera temporal image comparison & homography benchmarking. Does not carry commercial patent locks. |
| **DS-03** | **MACO Multi-Object Construction Site Dataset** | Multi-institution Research Benchmark | **CC BY-NC 4.0** / Academic | **Restricted** (Non-Commercial for core raw corpus) | Yes (Research Only) | **Required**: Academic citation. | **QUARANTINED FOR COMMERCIAL PRODUCTION**: MACO (27.1 GB) is quarantined from production model weights. Only architecture research insights are referenced; zero weights trained on MACO are committed to production. |
| **DS-04** | **Kaggle Construction Site Safety Detection** | `kaggle.com/datasets/...` | **CC0: Public Domain** | Yes | Yes | None (Public Domain dedication) | Free commercial use without attribution requirement. Filtered for PPE and worker instances. |
| **DS-05** | **Kaggle Building Construction Activity Schedule** | `kaggle.com/datasets/...` | **Open Data Commons Open Database License (ODbL) / MIT** | Yes | Yes | Standard MIT / ODbL notices | Utilized for tabular activity simulation and project plan scheduling models. |
| **DS-06** | **E-verse Construction Progress & BOQ Datasets** | E-verse Open BIM / Field Progress Archive | **MIT License** | Yes | Yes | Include copyright notice | Used to model real-world BOQ hierarchical tree structures and activity cost-weight distributions. |
| **DS-07** | **Nirmaan IQ Synthetic & Calibrated Construction Benchmark** | Internal Nirmaan IQ AI Lab (`ai-model/datasets/processed/v1.0`) | **Proprietary / Closed Source** | Yes (Owner) | Yes (Owner) | N/A | Full ownership by Nirmaan IQ. Procedurally validated segmentation masks with zero external copyright entanglement. |

---

## 3. Detailed Dataset Audits & Attribution Statements

### 3.1 Roboflow Universe Civil Engineering Dataset (DS-01)
- **Licence Terms**: Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Permissions**: You are free to share (copy and redistribute the material in any medium or format) and adapt (remix, transform, and build upon the material for any purpose, even commercially).
- **Attribution Statement**:
  > *"This product contains data derived from the NTUCE Construction Safety Dataset hosted on Roboflow Universe, licensed under Creative Commons Attribution 4.0 International (CC BY 4.0)."*

### 3.2 Mendeley Data Fixed-Camera Time Series (DS-02)
- **Licence Terms**: Creative Commons Attribution 4.0 International.
- **Role in Nirmaan IQ**: Used strictly for homography validation and change-mask subtraction algorithms (`image_comparison.py`).
- **Attribution Statement**:
  > *"Time-series site progression imagery adapted from Mendeley Data (Dataset ww7rt2rnk6), licensed under CC BY 4.0."*

### 3.3 MACO Dataset Quarantine Protocol (DS-03)
- **Licence Warning**: MACO contains an NC (Non-Commercial) clause.
- **Risk Mitigation Policy**:
  1. The raw 27.1 GB MACO corpus is **not** downloaded to local production environments.
  2. No production weights in `ai-model/weights/` contain gradients learned from MACO.
  3. Any internal experimentation using MACO is quarantined to an isolated research branch and marked non-distributable.

### 3.4 Kaggle Public Domain Datasets (DS-04 & DS-05)
- **Licence Terms**: CC0 1.0 Universal (Public Domain Dedication).
- **Freedom**: The person who associated a work with this deed has dedicated the work to the public domain by waiving all of his or her rights to the work worldwide under copyright law. No permissions or attributions legally required.

---

## 4. Privacy & Personal Identifiable Information (PII) Audit
In construction monitoring, imagery may capture site personnel and equipment registration plates:
1. **Worker Anonymization**: All personnel are detected strictly for safety classification (`worker`, `hardhat`, `safety_vest`). Facial recognition is explicitly disabled and prohibited in the inference engine.
2. **Resolution Downsampling**: Production site images are normalized to 640px letterboxed resolution for YOLO11 segmentation, effectively rendering facial features unidentifiable.
3. **GDPR / Digital Personal Data Protection (DPDP) Compliance**: No biometric templates are extracted, stored, or processed.

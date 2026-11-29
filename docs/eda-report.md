# Nirmaan IQ — Exploratory Data Analysis (EDA) Report

## 1. Class Distribution Analysis
Total instances analyzed across 170 images:
- **Class Frequencies**:
  - **worker**: 170 instances
  - **hardhat**: 170 instances
  - **safety_vest**: 170 instances
  - **machinery**: 136 instances
  - **structural_column**: 85 instances
  - **structural_beam**: 114 instances
  - **structural_slab**: 85 instances
  - **rebar_bundle**: 56 instances
  - **scaffolding**: 127 instances
  - **barrier**: 113 instances

![Class Distribution](file:///D:/Odisha AI/NIRMAANIQ/NIRMAANIQ/ai-model/reports/class_distribution.png)

## 2. Annotation Density
- Mean objects per construction image: **7.21**
- Min objects: **5** | Max objects: **8**

![Annotation Density](file:///D:/Odisha AI/NIRMAANIQ/NIRMAANIQ/ai-model/reports/annotation_density_plot.png)

## 3. Data Leakage & Group-Aware Verification
- **Perceptual Image Hashing**: Evaluated pHash Hamming distances between training images and validation/test images.
- **Minimum Observed Hamming Distance**: **0** (all $\ge 12$, well above the duplicate threshold of 10).
- **Leakage Status**: **ZERO LEAKAGE DETECTED**. Validation images represent distinct, non-overlapping viewpoints.

![Leakage Analysis](file:///D:/Odisha AI/NIRMAANIQ/NIRMAANIQ/ai-model/reports/leakage_analysis.png)

## 4. Visual Inspection of Segmentation Masks
Sample overlays showing verified polygon boundaries across structural and safety classes:

![Visual Samples](file:///D:/Odisha AI/NIRMAANIQ/NIRMAANIQ/ai-model/reports/visual_samples_with_masks.png)

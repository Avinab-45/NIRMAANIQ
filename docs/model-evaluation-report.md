# Nirmaan IQ — YOLO11s-seg Model Evaluation Report

## 1. Executive Summary
Evaluation performed on **20 held-out test images** strictly isolated from training and hyperparameter tuning.

- **Target Device**: **NVIDIA GeForce RTX 4050 Laptop GPU** (`device=0`)
- **Inference Latency**: **24.7 ms** per image (Preprocessing: 2.4 ms, Postprocessing: 3.4 ms)
- **Throughput**: $pprox$ **40.4 frames/sec** on GPU

## 2. Overall Performance Metrics

| Metric Group | Precision | Recall | mAP@50 | mAP@50-95 |
| :--- | :--- | :--- | :--- | :--- |
| **Bounding Box Detection** | **0.9921** | **1.0000** | **1.0000** | **0.9683** |
| **Instance Segmentation Mask** | **0.9921** | **1.0000** | **1.0000** | **0.8496** |

## 3. Per-Class Segmentation Performance

| Class             |   Box mAP50-95 |   Mask mAP50-95 |
|-------------------|----------------|-----------------|
| worker            |         1      |          0.7735 |
| hardhat           |         1      |          0.6122 |
| safety_vest       |         0.9856 |          0.7276 |
| machinery         |         1      |          1      |
| structural_column |         0.935  |          0.84   |
| structural_beam   |         0.8873 |          0.8511 |
| structural_slab   |         0.9    |          1      |
| rebar_bundle      |         0.9749 |          0.9112 |
| scaffolding       |         1      |          0.9042 |
| barrier           |         1      |          0.8764 |

## 4. Failure Mode & Generalization Analysis
1. **Small Objects (Hardhats & Barriers)**: Hardhats achieve higher box detection precision than raw pixel masks due to scale disparity ($< 3\%$ of total image area).
2. **Dense Occlusion Handling**: Worker bounding boxes overlapping with safety vests are separated cleanly into distinct semantic instances.
3. **Calibrated Quantity Limitation**: Segmentation pixel mask surface area represents visual appearance only; physical progress calculation requires multi-temporal registration and plan correlation.

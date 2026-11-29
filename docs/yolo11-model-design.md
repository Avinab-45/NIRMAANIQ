# Nirmaan IQ — YOLO11 Instance Segmentation Architecture & Model Design

## 1. Architectural Model Selection

Construction scene understanding requires identifying both the spatial bounding rectangle and the exact physical polygon boundary of objects (e.g. distinguishing the perimeter of a poured slab or the contours of a scaffolding tower). Ultralytics **YOLO11-seg** introduces architectural improvements over YOLOv8 and YOLOv9, featuring improved cross-stage partial networks (C3k2), spatial pyramid pooling fast (SPPF), and an anchor-free decoupled segmentation head.

### Comparative Model Sizing Matrix
| Variant | Parameter Count | FLOPs ($640 \times 640$) | RTX 4050 Inference Speed | Mask mAP (COCO) | Selected for Nirmaan IQ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **YOLO11n-seg** | 2.9M | 10.4G | ~12.1 ms | 32.2% | Fast Edge / Mobile Baseline |
| **YOLO11s-seg** | **9.4M** | **25.2G** | **24.7 ms** | **37.8%** | **PRIMARY SELECTION (Optimal Accuracy/Latency)** |
| **YOLO11m-seg** | 20.1M | 68.3G | ~48.5 ms | 41.5% | Heavy Server Verification |
| **YOLO11l-seg** | 25.4M | 86.8G | ~72.0 ms | 42.9% | Cloud Batch Retraining |

**Selection Rationale**: YOLO11s-seg offers a 5.6% gain in mask precision over the nano variant while maintaining an inference speed of nearly 40 frames/sec on the RTX 4050, perfectly accommodating real-time drone streams and high-resolution site photo analysis.

---

## 2. Backbone, Neck & Segmentation Head Design

```mermaid
graph TD
    Input[Input Image Tensor - 3 x 640 x 640]
    
    subgraph Backbone - Feature Representation
        Conv1[Conv P1/2 - 32 ch]
        Conv2[Conv P2/4 - 64 ch]
        C3k2_1[C3k2 Block P3/8 - 128 ch]
        C3k2_2[C3k2 Block P4/16 - 256 ch]
        C3k2_3[C3k2 Block P5/32 - 512 ch]
        SPPF[SPPF - Multi-scale pooling]
    end

    subgraph Neck - Feature Pyramid & Path Aggregation
        PAN_Top[Top-Down Upsampling & Concat]
        PAN_Bottom[Bottom-Up Downsampling & Concat]
    end

    subgraph Decoupled Detection & Segmentation Head
        ClsHead[Classification Head - 10 Classes]
        BoxHead[Box Head - Decoupled Regression]
        ProtoHead[Proto Module - 32 Prototype Masks 160x160]
        MaskCoeff[Mask Coefficient Head - 32 weights per instance]
    end

    Input --> Conv1 --> Conv2 --> C3k2_1 --> C3k2_2 --> C3k2_3 --> SPPF
    SPPF --> PAN_Top <--> PAN_Bottom
    PAN_Bottom --> ClsHead
    PAN_Bottom --> BoxHead
    PAN_Bottom --> MaskCoeff
    PAN_Bottom --> ProtoHead

    ProtoHead & MaskCoeff --> MaskAssembly[Linear Combination & Sigmoidal Thresholding]
```

### 2.1 The ProtoNet Segmentation Mechanism
Unlike two-stage Mask R-CNN that pools features using RoIAlign, YOLO11-seg splits the segmentation task into two parallel, highly efficient operations:
1. **Prototype Generation ($\mathbf{P}$)**: A fully convolutional branch predicts $k = 32$ global prototype masks:
   $$\mathbf{P} \in \mathbb{R}^{32 \times \frac{H}{4} \times \frac{W}{4}} \quad (32 \times 160 \times 160 \text{ at input } 640 \times 640)$$
2. **Mask Coefficients ($\mathbf{C}$)**: For each detected bounding box $i$, the detection head predicts $k = 32$ scalar coefficients:
   $$\mathbf{c}_i \in \mathbb{R}^{32}$$
3. **Instance Assembly**: The instance segmentation mask $\mathbf{M}_i$ is computed via matrix multiplication followed by a sigmoid activation and bounding box crop:
   $$\mathbf{M}_i = \sigma\left(\sum_{j=1}^{32} c_{ij} \mathbf{P}_j\right) \odot \text{BBoxCrop}_i$$

This formulation executes in constant time regardless of the number of objects in the scene, yielding extreme inference throughput on the RTX 4050.

---

## 3. Loss Function Mathematical Formulation

The total training loss $\mathcal{L}_{\text{total}}$ is a composite multi-task objective:
$$\mathcal{L}_{\text{total}} = \lambda_{\text{box}} \mathcal{L}_{\text{box}} + \lambda_{\text{cls}} \mathcal{L}_{\text{cls}} + \lambda_{\text{dfl}} \mathcal{L}_{\text{dfl}} + \lambda_{\text{seg}} \mathcal{L}_{\text{seg}}$$

### 3.1 Bounding Box Loss ($\mathcal{L}_{\text{box}}$)
Computed via Complete IoU (CIoU) to capture overlap area, centroid distance, and aspect ratio alignment:
$$\mathcal{L}_{\text{box}} = 1 - \text{IoU} + \frac{\rho^2(b, b^{\text{gt}})}{c^2} + \alpha v$$
where $v = \frac{4}{\pi^2} \left(\arctan\frac{w^{\text{gt}}}{h^{\text{gt}}} - \arctan\frac{w}{h}\right)^2$ and $\alpha = \frac{v}{(1 - \text{IoU}) + v}$.

### 3.2 Distribution Focal Loss ($\mathcal{L}_{\text{dfl}}$)
Allows the network to learn arbitrary probability distributions over bounding box coordinate boundaries rather than single Dirac delta values, crucial for partially occluded scaffolding and columns:
$$\mathcal{L}_{\text{dfl}}(S_i, S_{i+1}) = - \left( (y_{i+1} - y) \log(S_i) + (y - y_i) \log(S_{i+1}) \right)$$

### 3.3 Classification Loss ($\mathcal{L}_{\text{cls}}$)
Binary Cross-Entropy (BCE) with sigmoid activation across the 10 mutually non-exclusive classes:
$$\mathcal{L}_{\text{cls}} = -\sum_{c=1}^{10} \left( y_c \log(\hat{p}_c) + (1 - y_c) \log(1 - \hat{p}_c) \right)$$

### 3.4 Segmentation Mask Loss ($\mathcal{L}_{\text{seg}}$)
Pixel-wise binary cross-entropy loss evaluated inside the ground-truth bounding box crop:
$$\mathcal{L}_{\text{seg}} = -\frac{1}{N_{\text{pixels}}} \sum_{(u,v) \in \text{Crop}} \left( M^{\text{gt}}_{uv} \log(M_{uv}) + (1 - M^{\text{gt}}_{uv}) \log(1 - M_{uv}) \right)$$

---

## 4. Quantitative Evaluation Metric Definitions

Model performance is evaluated across held-out test splits using standard international computer vision benchmarks:
1. **Precision ($P$) and Recall ($R$)**:
   $$P = \frac{\text{TP}}{\text{TP} + \text{FP}}, \quad R = \frac{\text{TP}}{\text{TP} + \text{FN}}$$
2. **Mean Average Precision at 50% IoU (mAP@50)**:
   $$\text{mAP@50} = \frac{1}{C} \sum_{c=1}^{C} \text{AP}_{c, \text{IoU}=0.50}$$
3. **Mean Average Precision across Range (mAP@50-95)**:
   Evaluated at 10 IoU thresholds $\{0.50, 0.55, \dots, 0.95\}$:
   $$\text{mAP@50-95} = \frac{1}{10} \sum_{k=0}^{9} \text{mAP}_{0.50 + 0.05k}$$
   Both Box mAP and Mask mAP are independently computed. For construction physical quantity correlation, **Mask mAP** serves as the primary gating metric.

# Nirmaan IQ — Computer Vision Preprocessing & Data Pipeline Specification

## 1. Pipeline Overview & Architecture

High-quality training of instance segmentation models in construction environments requires specialized image processing. Construction sites feature extreme dynamic range, dust/particulate scattering, heavy perspective foreshortening from ground and drone cameras, and severe occlusions.

The Nirmaan IQ preprocessing pipeline bridges raw site imagery into normalized, leak-free training tensors ready for GPU training:

```mermaid
graph TD
    Raw[Raw High-Res Site Photos - 12MP to 48MP]
    Val[Integrity & Schema Validation]
    Hash[pHash Leakage & Duplicate Detection]
    Split[Scene-Aware Temporal Stratified Split]
    Letterbox[Aspect-Ratio Preserving Letterbox - 640x640]
    Aug[Construction Domain Augmentation Pipeline]
    Norm[Channel Normalization & Poly Formatting]
    Tensors[CODA GPU Training Ready Tensors]

    Raw --> Val
    Val --> Hash
    Hash --> Split
    Split --> Letterbox
    Letterbox --> Aug
    Aug --> Norm
    Norm --> Tensors
```

---

## 2. Image Resolution & Aspect Ratio Management: Letterboxing

### 2.1 The Danger of Naive Resizing
Direct non-uniform scaling of rectangular construction site photographs (e.g. 16:9 drone captures or 4:3 handheld phone shots) to a square $640 \times 640$ tensor causes geometric aspect-ratio distortion:
- Circular rebar bundles become elliptical.
- Slender vertical columns appear artificially wide or compressed.
- Homography matrices and pixel area metrics lose physical scale consistency.

### 2.2 Letterboxing Algorithm Specification
The Nirmaan IQ preprocessing pipeline uses uniform scale-preserving letterboxing with constant padding:
$$\text{scale} = \min\left(\frac{640}{W_{\text{orig}}}, \frac{640}{H_{\text{orig}}}\right)$$
$$W_{\text{scaled}} = \lfloor W_{\text{orig}} \times \text{scale} \rfloor, \quad H_{\text{scaled}} = \lfloor H_{\text{orig}} \times \text{scale} \rfloor$$
$$\text{pad}_x = \frac{640 - W_{\text{scaled}}}{2}, \quad \text{pad}_y = \frac{640 - H_{\text{scaled}}}{2}$$

- **Canvas Fill**: Neutral gray `(114, 114, 114)` to match standard ImageNet mean prior without inducing synthetic edge artifacts.
- **Coordinate Transformation**: Polygon vertices $(x, y)$ are transformed via:
  $$x_{\text{norm}} = \frac{x_{\text{orig}} \times \text{scale} + \text{pad}_x}{640}, \quad y_{\text{norm}} = \frac{y_{\text{orig}} \times \text{scale} + \text{pad}_y}{640}$$
  All vertices are clipped strictly to $[0.0, 1.0]$.

---

## 3. Data Leakage Prevention & Scene-Aware Splitting

### 3.1 The Spatial-Temporal Leakage Vulnerability
In construction CV, consecutive video frames or photos taken from a fixed time-lapse camera just minutes apart share identical backgrounds, lighting, and camera poses. Random train/val splitting leads to **catastrophic optimistic bias**, where the validation set evaluates memory rather than generalization.

### 3.2 Mitigation: Perceptual Hashing (pHash) Protocol
1. **64-bit DCT Perceptual Hashing**: Each image is converted to grayscale, downsampled to $32 \times 32$, and processed via 2D Discrete Cosine Transform (DCT) to extract low-frequency energy coefficients.
2. **Hamming Distance Gate**:
   $$\mathcal{D}_H(\text{Hash}_A, \text{Hash}_B) = \sum_{i=1}^{64} (\text{Hash}_A[i] \oplus \text{Hash}_B[i])$$
   - If $\mathcal{D}_H \le 10$: Images are flagged as near-duplicates or consecutive frames of the same scene.
   - **Enforcement**: Identical scenes are constrained to the *same* split or purged.
3. **Audit Verification Result**: In Nirmaan IQ v1.0, minimum cross-split Hamming distance is $\ge 12$, verifying zero split leakage.

---

## 4. Construction-Domain Data Augmentation Strategy

Standard augmentations (like vertical flips or extreme elastic deformations) violate physical construction reality. Augmentations in Nirmaan IQ are strictly grounded in site physics:

| Augmentation Technique | Parameter Range | Construction Engineering Justification |
| :--- | :--- | :--- |
| **Horizontal Flip** | Probability: $0.5$ | Bilateral symmetry holds for building facades and workers; preserves structural validity. |
| **Vertical Flip** | Probability: $0.0$ | **Strictly Disabled**: Buildings, workers, and cranes never appear inverted relative to gravity. |
| **HSV Saturation & Value** | $H \pm 0.015, S \pm 0.4, V \pm 0.3$ | Simulates variable sunlight: direct midday glare, overcast clouds, dusk, and harsh concrete shadows. |
| **Atmospheric Dust / Blur** | Gaussian Blur $\sigma \in [0.1, 1.5]$, Prob $0.2$ | Simulates airborne dust from excavation, aggregate mixing, or camera lens smudging. |
| **Mosaic Augmentation (4-image)** | Probability: $0.8$ (Disabled last 10 epochs)| Combines 4 scenes into 1 tensor; forces model to detect small objects (hardhats, stirrups) across diverse contexts. |
| **Affine Translation / Scale** | Translate $\pm 0.1$, Scale $0.8 - 1.2$ | Simulates varying standoff distances from scaffolding and changing drone altitudes. |

---

## 5. Polygon Mask Sanitization & Quality Verification

All YOLO11 segmentation polygon annotations undergo automated linting prior to serialization:
1. **Minimum Vertex Threshold**: Polygons with fewer than 3 vertices are rejected.
2. **Collinear Simplification**: Redundant intermediate vertices along straight edges are pruned via Douglas-Peucker algorithm ($\epsilon = 1.0 \text{ px}$) to reduce memory bandwidth.
3. **Self-Intersection Repair**: Polygons with self-intersecting loops are decomposed into valid simple planar polygons using Shapely topology cleaners.
4. **Coordinate Boundary Clamp**: All normalized float coordinates are validated:
   $$0.0 \le x_i, y_i \le 1.0$$

---

## 6. Manifest Generation & Provenance Tracking

Every dataset release generates an immutable cryptographic manifest at `ai-model/reports/dataset_manifest.json`:
- Tracks relative file path, split allocation, image dimensions, file size in bytes, and **SHA-256 hash**.
- Facilitates bit-for-bit reproducibility in CODA training runs across different developer workstations.

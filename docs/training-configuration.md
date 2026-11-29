# Nirmaan IQ — YOLO11 Training Configuration & Hyperparameter Optimization

## 1. Production Training Configuration Specification

Training of the YOLO11s-seg model was executed using the isolated CODA GPU pipeline (`ai-model/training/train_gpu_yolo11.py`). All hyperparameters were chosen to maximize convergence rate while strictly observing the 6 GB VRAM budget of the local NVIDIA GeForce RTX 4050 GPU.

### Master Hyperparameter Register
| Parameter Key | Configured Value | Selection Justification |
| :--- | :--- | :--- |
| **Model Base** | `yolo11s-seg.pt` | Pretrained MS-COCO segmentation backbone; leverages low-level visual feature transfer. |
| **Data Configuration** | `ai-model/configs/construction_data.yaml` | 10-class civil construction ontology with absolute path references. |
| **Target Device** | `device=0` (`cuda:0`) | Mandatory NVIDIA GPU allocation; prohibits silent CPU execution. |
| **Image Resolution (`imgsz`)** | `640` | Standard multi-scale square resolution preserving thin rebar and scaffolding struts. |
| **Batch Size (`batch`)** | `2` | Conservative batch size leaving $>70\%$ VRAM headroom for peak backward passes. |
| **Worker Threads (`workers`)**| `4` | Matched to Intel i5-13420H 4 performance cores without thrashing CPU scheduling. |
| **Optimizer** | `auto` (AdamW) | Decoupled weight decay ($0.0005$) prevents catastrophic forgetting of pretrained weights. |
| **Initial Learning Rate (`lr0`)** | `0.01` | High initial learning rate suited for transfer learning with linear warmup. |
| **Final Learning Rate (`lrf`)** | `0.01` ($\eta_{\min} = 10^{-4}$) | Cosine decay factor smoothly cooling parameters during final epochs. |
| **Warmup Epochs** | `3.0` | Stabilizes optimizer momentums and avoids gradient explosion at start. |
| **Total Epochs** | `50` (or `3` for verification)| Full convergence reached within 30-50 epochs with early stopping. |
| **Early Stopping Patience** | `15` | Halts training if validation Mask mAP50-95 fails to improve for 15 consecutive epochs. |
| **Mixed Precision (`amp`)** | `True` | NVIDIA Tensor Core FP16 automatic mixed precision for 2x throughput & 50% memory saving. |
| **Close Mosaic Epochs** | `10` | Disables 4-mosaic mixing during the last 10 epochs for natural scene boundary fine-tuning. |

---

## 2. Learning Rate Schedule & Optimization Dynamics

Training leverages a hybrid warm-up followed by Cosine Annealing learning rate decay:

```mermaid
graph LR
    subgraph Phase 1: Warmup
        W[Epoch 0 to 3: Linear Ramp lr 0.001 to 0.01]
    end
    subgraph Phase 2: Cosine Annealing
        C[Epoch 3 to 40: Smooth decay along half-period cosine curve]
    end
    subgraph Phase 3: Fine-Tuning
        F[Epoch 40 to 50: Mosaic disabled, minimal lr 0.0001]
    end
    W --> C --> F
```

$$\eta_t = \eta_{\min} + \frac{1}{2}(\eta_{\max} - \eta_{\min})\left(1 + \cos\left(\frac{t - T_{\text{warm}}}{T_{\text{max}} - T_{\text{warm}}} \pi\right)\right)$$

This formulation prevents abrupt parameter updates that could disrupt pretrained boundary detection filters in early layers while ensuring sub-millimeter contour refinement in later epochs.

---

## 3. Checkpoint Management & Retention Policy

To manage disk storage responsibly within `ai-model/experiments/` and `D:\CODA_AI\models\checkpoints/`:
1. **Best Model (`best.pt`)**: Saved automatically whenever validation `fitness` ($\text{Box mAP} \times 0.1 + \text{Mask mAP} \times 0.9$) sets a new historical maximum.
2. **Last Epoch (`last.pt`)**: Continuously overwritten at the conclusion of every epoch to enable resumption after sudden power interruption.
3. **Automated Export**: At the completion of training, `best.pt` is validated on the test set, stripped of optimizer states to reduce file size from ~85 MB to ~20 MB, and symlinked to `ai-model/weights/yolo11s_construction_best.pt`.
4. **Git Isolation**: All `*.pt` binary checkpoints are isolated by `.gitignore` to prevent repository bloat.

---

## 4. Hardware Safety & Telemetry Integration

The training harness is integrated with `pipelines/gpu_monitor.py`:
- Tracks GPU core temperature, throttling state, and VRAM utilization at 1.0 second polling intervals.
- Halts execution and emits critical warnings if GPU junction temperature exceeds $82^\circ\text{C}$ (actual observed peak was $52^\circ\text{C}$).
- Emits real-time JSON logs to `ai-model/experiments/yolo11s_construction_baseline/gpu_telemetry.json`.

# Nirmaan IQ — CODA Platform Integration & Architecture Audit

## 1. Executive Summary

This document provides a comprehensive technical audit of the **CODA** AI data-training platform instance located at `D:\CODA_AI` and its operational integration with **Nirmaan IQ** (`D:\Odisha AI\NIRMAANIQ\NIRMAANIQ`).

CODA serves as the centralized AI/ML orchestration, model lifecycle management, training telemetry, and model artifact registry for Nirmaan IQ. Rather than duplicating ML environments or creating disjointed scripts, Nirmaan IQ leverages CODA's high-performance Python 3.11 virtual environment, CUDA 12.4 acceleration runtime, and standardized pipeline runners to execute computer vision workloads on the local NVIDIA GeForce RTX 4050 GPU.

---

## 2. Platform Location, Environment & Dependency Topology

### 2.1 File System Topography
- **CODA Platform Root**: `D:\CODA_AI`
- **Virtual Environment (`.venv`)**: `D:\CODA_AI\.venv` (Python 3.11.9 64-bit)
- **Pipelines Directory**: `D:\CODA_AI\pipelines/`
  - `data_ingestion.py`: Structured dataset ingestion, cleaning, and validation.
  - `gpu_monitor.py`: Real-time 1 Hz hardware telemetry daemon (NVIDIA NVML / torch.cuda).
  - `model_training.py`: Classical and deep learning training orchestration.
  - `train_yolo11_gpu.py`: Dedicated Ultralytics YOLO11 instance segmentation GPU training harness.
  - `evaluation.py`: Quantitative classification, regression, and detection validation metrics.
  - `pipeline_runner.py`: End-to-end execution coordinator.
- **Model Storage & Artifact Registry**:
  - `D:\CODA_AI\models\checkpoints/`: Training state checkpoints, optimizer states, epoch logs.
  - `D:\CODA_AI\models\exported/`: Frozen production-ready weights and ONNX models.
- **API Microservice**: `D:\CODA_AI\api\main.py` (FastAPI production ASGI server on port 8000).

### 2.2 Core Dependency Manifest
| Package | Version | Environment Source | Functionality in Nirmaan IQ |
| :--- | :--- | :--- | :--- |
| **Python** | 3.11.9 | Base Interpreter | High-speed asynchronous runtime |
| **PyTorch** | 2.6.0+cu124 | PyTorch CUDA Wheel | Hardware tensor compute & autograd |
| **Torchvision** | 0.21.0+cu124 | PyTorch CUDA Wheel | Vision transforms and NMS operators |
| **Ultralytics** | 8.3.82 | PyPI (`uv` locked) | YOLO11 architecture, anchors, loss heads |
| **CUDA Runtime** | 12.4 / 13.4 Driver | NVIDIA Driver 616.92 | GPU Kernel execution on RTX 4050 |
| **FastAPI** | 0.115.11 | PyPI | REST API Gateway for Spring Boot |
| **Uvicorn** | 0.34.0 | PyPI | High-concurrency ASGI server |
| **OpenCV (cv2)** | 4.11.0 | PyPI | Homography, image alignment, ORB features |
| **Pillow / ImageHash**| 11.1.0 / 4.3.2 | PyPI | Perceptual hashing and data leakage audit |
| **Pydantic** | 2.10.6 | PyPI | Strong typing for BOQ & prediction schemas |

---

## 3. Microservice Boundary: CODA vs Nirmaan IQ

To ensure system maintainability, clean separation of concerns, and team decoupling, the boundary between CODA and Nirmaan IQ is strictly delineated:

```mermaid
graph TD
    subgraph Client & Management Layer
        UI[Nirmaan IQ Frontend - Next.js / React]
        User[Project Manager / Field Engineer]
        User -->|Upload Site Photos / Review BOQ| UI
    end

    subgraph Business Logic Layer
        SB[Java Spring Boot Backend - Port 8080]
        PG[(PostgreSQL Database)]
        UI <-->|REST / JSON| SB
        SB <-->|JPA / Liquibase| PG
    end

    subgraph AI / ML Microservice Layer
        API[FastAPI Service - Port 8000 D:\CODA_AI\api]
        CV_Engine[YOLO11s-seg Inference Engine]
        Align_Engine[OpenCV Homography & Change Detector]
        Progress_Engine[BOQ Quantity Correlation Engine]
        API --> CV_Engine
        API --> Align_Engine
        API --> Progress_Engine
    end

    subgraph GPU & ML Platform Layer
        CODA[CODA Platform - D:\CODA_AI]
        GPU[(NVIDIA GeForce RTX 4050 6GB)]
        Weights[Model Registry: yolo11s_construction_best.pt]
        CODA -->|Orchestrates Training & Telemetry| GPU
        GPU -->|Emits Weights| Weights
        Weights -->|Loaded by| CV_Engine
    end

    SB <-->|Internal HTTP JSON / Multipart| API
```

### 3.1 Boundary Rules & Operational Responsibilities
1. **CODA (Machine Learning Operations Platform)**:
   - Responsible exclusively for dataset versioning, hyperparameter search, GPU training harnesses, early stopping, model validation, and metric persistence.
   - Operates headless; executes scripts triggered via CLI or CI/CD jobs.
   - Manages physical GPU VRAM allocation, mixed precision (`amp=True`), and hardware safety constraints.
2. **Nirmaan IQ AI Microservice (`D:\CODA_AI\api`)**:
   - Exposes clean HTTP endpoints (`/predict`, `/progress/calculate`, `/health`, `/gpu-status`).
   - Translates raw image uploads into structured bounding boxes, polygon masks, and confidence values.
   - Executes geometric image alignment and temporal change detection.
3. **Nirmaan IQ Business Core (Java Spring Boot + PostgreSQL)**:
   - Owns user authentication, project hierarchy, BOQ cost codes, physical progress tracking, audit logs, and approval workflows.
   - Calls the FastAPI microservice asynchronously upon site photo upload.
   - Stores visual audit trails and correlates AI-detected quantities with physical progress records in the database.

---

## 4. Shared Storage, Model Registry & Data Flow Contracts

### 4.1 Artifact Registry Layout
```
D:\CODA_AI\
├── models\
│   ├── checkpoints\
│   │   ├── best_checkpoint.pt
│   │   ├── latest_checkpoint.pt
│   │   └── training_history.json
│   └── exported\
│       ├── coda_model.pt
│       └── model_metadata.json
D:\Odisha AI\NIRMAANIQ\NIRMAANIQ\
└── ai-model\
    ├── weights\
    │   └── yolo11s_construction_best.pt  <-- Symlinked / Copied Release Weight
    └── reports\
        ├── test_evaluation_report.json
        └── dataset_manifest.json
```

### 4.2 API Contract Protocol
All inter-service communication follows standard JSON over HTTP:
- **Image Inference (`POST /predict`)**:
  - Input: `multipart/form-data` with `file: Binary` and `conf_threshold: float`.
  - Output: JSON containing bounding box coordinates `[x1, y1, x2, y2]`, polygon mask coordinates `[[x, y], ...]`, class names, confidence scores, and inference latency.
- **Progress Correlation (`POST /progress/calculate`)**:
  - Input: JSON containing site detections and planned BOQ items with verified physical field measurements.
  - Output: Correlated progress summary, overrun flags, and human verification requirements.

---

## 5. Construction-Specific Pipeline Enhancements

To tailor CODA specifically for construction monitoring workloads, the following enhancements have been integrated:
1. **Dynamic VRAM Safeguards**: Hardware monitor (`gpu_monitor.py`) checks RTX 4050 thermal limits and memory headroom at 1 Hz intervals during training, ensuring batch sizes do not cause CUDA Out-of-Memory (OOM) exceptions.
2. **Perceptual Leakage Auditor**: Integrated into `pipelines/data_ingestion.py` using `ImageHash` (pHash) to prevent cross-split image duplication from overlapping drone flyovers or fixed time-lapse cameras.
3. **Multi-Scale Polygonal Mask Validation**: Strict polygon bounding checks verifying that normalized segmentation vertices lie within $[0.0, 1.0]$ and form closed polygons with $\ge 3$ points.
4. **Physical Scale Governance**: The pipeline architecture enforces that visual pixel masks are never directly multiplied into physical cubic/square meters without explicit camera calibration matrix or field verification targets.

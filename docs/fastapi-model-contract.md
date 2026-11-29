# Nirmaan IQ — FastAPI Service Contract & Spring Boot Integration Guide

## 1. Microservice Interface Overview

The Nirmaan IQ AI Engine operates as a high-performance Python ASGI microservice powered by **FastAPI** (`D:\CODA_AI\api\main.py`). The microservice listens on `http://127.0.0.1:8000` and serves inference requests from the **Java Spring Boot** application.

```mermaid
sequenceDiagram
    autonumber
    actor FieldUser as Field Engineer
    participant Frontend as Next.js Web App
    participant SpringBoot as Spring Boot (Port 8080)
    participant PostgreSQL as PostgreSQL DB
    participant FastAPI as FastAPI AI Service (Port 8000)
    participant GPU as NVIDIA RTX 4050 GPU

    FieldUser->>Frontend: Upload Site Photograph
    Frontend->>SpringBoot: POST /api/v1/photos/upload
    SpringBoot->>PostgreSQL: Persist SitePhoto record
    SpringBoot->>FastAPI: POST /predict (multipart/form-data)
    FastAPI->>GPU: Forward Tensor to YOLO11s-seg
    GPU-->>FastAPI: Return Boxes & Segmentation Masks (24.7ms)
    FastAPI-->>SpringBoot: Return Detection JSON
    SpringBoot->>PostgreSQL: Persist VisionDetections (JSONB)
    SpringBoot->>FastAPI: POST /progress/calculate (Detections + BOQ)
    FastAPI-->>SpringBoot: Return Correlated Progress & Audit Flags
    SpringBoot->>PostgreSQL: Update ProgressMeasurements
    SpringBoot-->>Frontend: Return Analyzed Progress & Review Alerts
```

---

## 2. API Endpoint Specifications

### 2.1 Health & Hardware Telemetry
#### `GET /health`
- **Description**: Returns microservice availability and CUDA enablement status.
- **Response**:
```json
{
  "status": "healthy",
  "cuda_available": true,
  "device": "cuda:0"
}
```

#### `GET /gpu-status`
- **Description**: Real-time VRAM allocation and device diagnostics.
- **Response**:
```json
{
  "cuda_available": true,
  "gpu_name": "NVIDIA GeForce RTX 4050 Laptop GPU",
  "total_vram_mb": 6141.0,
  "allocated_vram_mb": 1248.5,
  "reserved_vram_mb": 1621.59,
  "free_vram_mb": 4892.5
}
```

---

### 2.2 Site Image Segmentation
#### `POST /predict`
- **Content-Type**: `multipart/form-data`
- **Query Parameters**:
  - `conf_threshold` (*float*, optional, default: `0.25`): Minimum detection confidence.
- **Form Data**:
  - `file`: Binary image data (`image/jpeg`, `image/png`).

#### Response Body (`200 OK`):
```json
{
  "status": "success",
  "image_size": {
    "width": 1920,
    "height": 1080
  },
  "inference_latency_ms": 24.7,
  "device_used": "cuda:0",
  "detections_count": 3,
  "detections": [
    {
      "class_id": 4,
      "class_name": "structural_column",
      "confidence": 0.9421,
      "box_xyxy": [412.5, 120.0, 580.2, 940.8],
      "polygon_mask": [
        [415.0, 122.0],
        [578.0, 125.0],
        [580.0, 938.0],
        [412.0, 939.0]
      ]
    },
    {
      "class_id": 0,
      "class_name": "worker",
      "confidence": 0.8954,
      "box_xyxy": [210.0, 450.0, 290.0, 720.0],
      "polygon_mask": [
        [220.0, 452.0],
        [285.0, 460.0],
        [288.0, 715.0],
        [212.0, 718.0]
      ]
    },
    {
      "class_id": 1,
      "class_name": "hardhat",
      "confidence": 0.9120,
      "box_xyxy": [235.0, 450.0, 265.0, 480.0],
      "polygon_mask": [
        [236.0, 451.0],
        [264.0, 452.0],
        [263.0, 479.0],
        [237.0, 478.0]
      ]
    }
  ]
}
```

---

### 2.3 Progress & BOQ Correlation
#### `POST /progress/calculate`
- **Content-Type**: `application/json`
- **Request Body**:
```json
{
  "project_id": "proj-blr-metro-01",
  "area_id": "pier-zone-c",
  "detections": [
    {
      "class_name": "structural_column",
      "confidence": 0.94
    }
  ],
  "planned_boq": [
    {
      "activity_id": "act-101",
      "activity_name": "RCC Column Casting & Formwork",
      "unit": "m3",
      "planned_quantity": 50.0,
      "verified_quantity": 25.0,
      "weight": 1.5
    },
    {
      "activity_id": "act-102",
      "activity_name": "Floor Slab Concrete Pouring",
      "unit": "m2",
      "planned_quantity": 200.0,
      "verified_quantity": 0.0,
      "weight": 2.0
    }
  ]
}
```

#### Response Body (`200 OK`):
```json
{
  "project_id": "proj-blr-metro-01",
  "area_id": "pier-zone-c",
  "summary": {
    "overall_progress_percent": 21.43,
    "total_activities": 2,
    "pending_approvals_count": 0,
    "audit_status": "APPROVED",
    "activities_summary": [
      {
        "activity_id": "act-101",
        "activity_name": "RCC Column Casting & Formwork",
        "unit": "m3",
        "planned_quantity": 50.0,
        "verified_quantity": 25.0,
        "weight": 1.5,
        "visual_evidence_present": true,
        "matched_vision_classes": ["structural_column"],
        "activity_progress_percent": 50.0,
        "status": "VERIFIED_WITH_VISUAL_EVIDENCE",
        "requires_human_approval": false
      },
      {
        "activity_id": "act-102",
        "activity_name": "Floor Slab Concrete Pouring",
        "unit": "m2",
        "planned_quantity": 200.0,
        "verified_quantity": 0.0,
        "weight": 2.0,
        "visual_evidence_present": false,
        "matched_vision_classes": [],
        "activity_progress_percent": 0.0,
        "status": "NOT_STARTED",
        "requires_human_approval": false
      }
    ]
  }
}
```

---

## 3. Java Spring Boot Integration Guide

Spring Boot interacts with FastAPI using standard `RestClient` or `WebClient`:

### 3.1 Java DTO Definitions
```java
package com.nirmaaniq.ai.dto;

import java.util.List;

public record DetectionResponse(
    String status,
    ImageDimensions imageSize,
    double inferenceLatencyMs,
    String deviceUsed,
    int detectionsCount,
    List<DetectionItem> detections
) {}

public record DetectionItem(
    int classId,
    String className,
    double confidence,
    List<Double> boxXyxy,
    List<List<Double>> polygonMask
) {}

public record ImageDimensions(int width, int height) {}
```

### 3.2 Spring Boot Service Client
```java
package com.nirmaaniq.ai.service;

import com.nirmaaniq.ai.dto.DetectionResponse;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestClient;

@Service
public class AiInferenceService {

    private final RestClient restClient;

    public AiInferenceService() {
        this.restClient = RestClient.builder()
            .baseUrl("http://127.0.0.1:8000")
            .build();
    }

    public DetectionResponse detectSiteObjects(byte[] imageBytes, String filename, double confThreshold) {
        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        body.add("file", new ByteArrayResource(imageBytes) {
            @Override
            public String getFilename() {
                return filename;
            }
        });

        return restClient.post()
            .uri(uriBuilder -> uriBuilder
                .path("/predict")
                .queryParam("conf_threshold", confThreshold)
                .build())
            .contentType(MediaType.MULTIPART_FORM_DATA)
            .body(body)
            .retrieve()
            .body(DetectionResponse.class);
    }
}
```

---

## 4. Performance Service Level Agreements (SLAs)

| Operational Metric | Target Threshold | Measured Performance on RTX 4050 |
| :--- | :--- | :--- |
| **Inference Latency ($640 \times 640$)**| $< 50 \text{ ms}$ | **24.7 ms** |
| **End-to-End API Roundtrip** | $< 120 \text{ ms}$ | **~38 ms** (Local Loopback) |
| **GPU Inference Throughput** | $> 25 \text{ FPS}$ | **40.4 FPS** |
| **Maximum Image Size Allowed** | 50 MB | Fully supported via streaming `UploadFile` |
| **HTTP Error Codes** | 400 (Bad Image), 503 (Model Unloaded) | Structured JSON error payloads |

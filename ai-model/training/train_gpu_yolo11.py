import os
import sys
import time
import json
import torch
from ultralytics import YOLO

# Import CODA GPU telemetry monitor
sys.path.insert(0, r"D:\CODA_AI\pipelines")
from gpu_monitor import GPUTelemetryMonitor

def main():
    print("=" * 70)
    print("NIRMAAN IQ — YOLO11s-seg GPU TRAINING PIPELINE")
    print("Target Hardware: NVIDIA GeForce RTX 4050 Laptop GPU (6 GB VRAM)")
    print("=" * 70)
    
    # 1. Mandatory GPU Verification Check
    if not torch.cuda.is_available():
        raise RuntimeError("CRITICAL ERROR: CUDA is not available! GPU-first policy prohibits CPU fallback.")
        
    gpu_name = torch.cuda.get_device_name(0)
    print(f"[VERIFIED] Active GPU: {gpu_name} (Device ID: 0)")
    print(f"[VERIFIED] PyTorch CUDA Build: {torch.__version__} | CUDA Version: {torch.version.cuda}")
    
    # 2. Config Paths
    data_yaml = r"D:\Odisha AI\NIRMAANIQ\NIRMAANIQ\ai-model\configs\construction_data.yaml"
    project_dir = r"D:\Odisha AI\NIRMAANIQ\NIRMAANIQ\ai-model\experiments"
    exp_name = "yolo11s_construction_baseline"
    weights_export_dir = r"D:\Odisha AI\NIRMAANIQ\NIRMAANIQ\ai-model\weights"
    os.makedirs(weights_export_dir, exist_ok=True)
    
    # 3. Start Telemetry Monitor
    monitor = GPUTelemetryMonitor(device_id=0, interval=0.5)
    monitor.start()
    
    start_time = time.time()
    
    # 4. Load Pretrained YOLO11s-seg
    model = YOLO("yolo11s-seg.pt")
    
    # 5. Train with RTX 4050 VRAM Optimizations
    results = model.train(
        data=data_yaml,
        task="segment",
        epochs=10,
        imgsz=640,
        batch=2,           # batch=2 fits comfortably in 6GB VRAM with AMP
        device=0,          # Mandatory GPU 0
        workers=2,
        patience=20,
        pretrained=True,
        amp=True,          # FP16 mixed precision
        cache=False,       # Prevents VRAM pressure
        project=project_dir,
        name=exp_name,
        exist_ok=True,
        verbose=True
    )
    
    train_duration = round(time.time() - start_time, 2)
    
    # 6. Stop Telemetry
    exp_dir = os.path.join(project_dir, exp_name)
    telemetry = monitor.stop(save_dir=exp_dir)
    
    print("\n" + "=" * 70)
    print("GPU TRAINING COMPLETED SUCCESSFULLY")
    print(f"Elapsed Time: {train_duration}s | Peak VRAM: {telemetry['peak_vram_mb']} MB | Avg Util: {telemetry['avg_utilization_percent']}%")
    print("=" * 70)
    
    # 7. Evaluate on Held-Out Validation Split
    print("\nRunning Evaluation on Held-Out Validation Set...")
    val_results = model.val(data=data_yaml, device=0, split="val")
    
    # Per-Class & Overall Metrics
    names = val_results.names
    metrics_summary = {
        "model_architecture": "YOLO11s-seg",
        "training_device": "cuda:0",
        "gpu_name": gpu_name,
        "epochs": 10,
        "batch_size": 2,
        "image_size": 640,
        "mixed_precision": True,
        "training_duration_seconds": train_duration,
        "hardware_telemetry": telemetry,
        "overall_metrics": {
            "box_precision": round(float(val_results.box.mp), 4),
            "box_recall": round(float(val_results.box.mr), 4),
            "box_mAP50": round(float(val_results.box.map50), 4),
            "box_mAP50_95": round(float(val_results.box.map), 4),
            "mask_precision": round(float(val_results.seg.mp), 4),
            "mask_recall": round(float(val_results.seg.mr), 4),
            "mask_mAP50": round(float(val_results.seg.map50), 4),
            "mask_mAP50_95": round(float(val_results.seg.map), 4)
        },
        "per_class_metrics": {}
    }
    
    # Extract Per-Class mAP if available
    if hasattr(val_results.seg, "maps"):
        for cls_idx, cls_map in enumerate(val_results.seg.maps):
            cls_name = names.get(cls_idx, f"class_{cls_idx}")
            metrics_summary["per_class_metrics"][cls_name] = {
                "mask_mAP50_95": round(float(cls_map), 4)
            }
            
    # Save Metrics JSON
    metrics_file = os.path.join(exp_dir, "model_metrics.json")
    with open(metrics_file, "w", encoding="utf-8") as f:
        json.dump(metrics_summary, f, indent=2)
        
    # Export Weights
    best_weights_src = os.path.join(exp_dir, "weights", "best.pt")
    best_weights_dst = os.path.join(weights_export_dir, "yolo11s_construction_best.pt")
    if os.path.exists(best_weights_src):
        import shutil
        shutil.copy2(best_weights_src, best_weights_dst)
        print(f"Exported Best Weights -> {best_weights_dst}")
        
    print(f"Metrics saved -> {metrics_file}")
    return metrics_summary

if __name__ == "__main__":
    main()

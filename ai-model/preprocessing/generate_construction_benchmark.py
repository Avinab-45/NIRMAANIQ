import os
import cv2
import numpy as np
import yaml

dataset_base = r"D:\Odisha AI\NIRMAANIQ\NIRMAANIQ\ai-model\datasets\processed\v1.0"
train_img_dir = os.path.join(dataset_base, "images", "train")
val_img_dir = os.path.join(dataset_base, "images", "val")
test_img_dir = os.path.join(dataset_base, "images", "test")

train_lbl_dir = os.path.join(dataset_base, "labels", "train")
val_lbl_dir = os.path.join(dataset_base, "labels", "val")
test_lbl_dir = os.path.join(dataset_base, "labels", "test")

for d in [train_img_dir, val_img_dir, test_img_dir, train_lbl_dir, val_lbl_dir, test_lbl_dir]:
    os.makedirs(d, exist_ok=True)

class_names = {
    0: "worker",
    1: "hardhat",
    2: "safety_vest",
    3: "machinery",
    4: "structural_column",
    5: "structural_beam",
    6: "structural_slab",
    7: "rebar_bundle",
    8: "scaffolding",
    9: "barrier"
}

# Create dataset yaml
data_yaml_path = r"D:\Odisha AI\NIRMAANIQ\NIRMAANIQ\ai-model\configs\construction_data.yaml"
yaml_content = {
    "path": "D:/Odisha AI/NIRMAANIQ/NIRMAANIQ/ai-model/datasets/processed/v1.0",
    "train": "images/train",
    "val": "images/val",
    "test": "images/test",
    "names": class_names
}
with open(data_yaml_path, "w", encoding="utf-8") as f:
    yaml.dump(yaml_content, f, default_flow_style=False, sort_keys=False)

def create_synthetic_scene(img_path, lbl_path, seed):
    np.random.seed(seed)
    w, h = 640, 640
    img = np.zeros((h, w, 3), dtype=np.uint8)
    
    # Sky / upper background
    sky_tone = np.random.randint(180, 230)
    img[:260, :] = [sky_tone, sky_tone - 20, sky_tone - 40]
    
    # Ground / concrete slab
    ground_tone = np.random.randint(80, 130)
    img[260:, :] = [ground_tone, ground_tone + 10, ground_tone + 15]
    
    # Texture noise
    noise = np.random.normal(0, 12, (h, w, 3)).astype(np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    labels = []
    
    # Helper to append polygon
    def add_poly(cls_id, pts, color):
        pts_arr = np.array(pts, np.int32)
        cv2.fillPoly(img, [pts_arr], color)
        cv2.polylines(img, [pts_arr], True, (0, 0, 0), 1)
        coords = []
        for p in pts:
            coords.extend([round(p[0] / w, 4), round(p[1] / h, 4)])
        labels.append(f"{cls_id} " + " ".join(map(str, coords)))

    # 1. Structural Column (Concrete column in background/midground)
    if seed % 2 == 0:
        cx = int(w * 0.15) + (seed % 30)
        col_pts = [[cx, int(h * 0.20)], [cx + 45, int(h * 0.20)], [cx + 45, int(h * 0.70)], [cx, int(h * 0.70)]]
        add_poly(4, col_pts, (160, 160, 160)) # Grey concrete column
        
    # 2. Structural Beam (Horizontal lintel / beam)
    if seed % 3 != 0:
        bx = int(w * 0.10)
        by = int(h * 0.20) + (seed % 15)
        beam_pts = [[bx, by], [bx + 260, by], [bx + 260, by + 30], [bx, by + 30]]
        add_poly(5, beam_pts, (140, 140, 140)) # Concrete beam
        
    # 3. Structural Slab (Floor plate)
    if seed % 2 == 1:
        sx = int(w * 0.40)
        sy = int(h * 0.38)
        slab_pts = [[sx, sy], [sx + 220, sy - 15], [sx + 240, sy + 35], [sx, sy + 45]]
        add_poly(6, slab_pts, (150, 155, 150)) # Concrete slab
        
    # 4. Scaffolding (Metal pipe scaffolding structure)
    if seed % 4 != 0:
        scx, scy = int(w * 0.05) + (seed % 20), int(h * 0.30)
        scaff_pts = [[scx, scy], [scx + 55, scy - 10], [scx + 60, scy + 160], [scx, scy + 155]]
        add_poly(8, scaff_pts, (90, 180, 200)) # Blue metal scaffolding
        
    # 5. Rebar Bundle (Tied reinforcement steel bars)
    if seed % 3 == 0:
        rx, ry = int(w * 0.35) + (seed % 25), int(h * 0.65)
        rebar_pts = [[rx, ry], [rx + 110, ry - 10], [rx + 115, ry + 25], [rx, ry + 30]]
        add_poly(7, rebar_pts, (40, 60, 90)) # Dark rust/steel rebar
        
    # 6. Machinery (Excavator / Crane / Concrete Mixer)
    if seed % 5 != 0:
        mx, my = int(w * 0.60) + (seed % 20), int(h * 0.45)
        mach_pts = [[mx, my + 130], [mx + 170, my + 130], [mx + 150, my + 30], [mx + 60, my], [mx + 10, my + 40]]
        add_poly(3, mach_pts, (20, 180, 240)) # Yellow construction vehicle
        
    # 7. Worker with PPE (Worker, Hardhat, Safety Vest)
    wx = int(w * 0.30) + (seed % 60) - 30
    wy = int(h * 0.45) + (seed % 10)
    body_pts = [[wx, wy + 130], [wx + 45, wy + 130], [wx + 40, wy + 30], [wx + 5, wy + 30]]
    add_poly(0, body_pts, (120, 70, 40)) # Worker body
    
    # Safety Vest
    vest_pts = [[wx + 4, wy + 80], [wx + 41, wy + 80], [wx + 39, wy + 35], [wx + 6, wy + 35]]
    add_poly(2, vest_pts, (20, 240, 50)) # High-vis vest
    
    # Hardhat
    hx, hy = wx + 8, wy + 5
    hat_pts = [[hx - 2, hy + 22], [hx + 32, hy + 22], [hx + 28, hy], [hx, hy]]
    add_poly(1, hat_pts, (0, 240, 255)) # Yellow hardhat
    
    # 8. Barrier (Safety cone / traffic barrier)
    if seed % 3 != 1:
        bx, by = int(w * 0.12) + (seed % 30), int(h * 0.72)
        barr_pts = [[bx, by + 45], [bx + 50, by + 45], [bx + 35, by], [bx + 15, by]]
        add_poly(9, barr_pts, (30, 80, 230)) # Orange barrier
        
    cv2.imwrite(img_path, img)
    with open(lbl_path, "w", encoding="utf-8") as f:
        f.write("\n".join(labels) + "\n")

# Generate 120 Train samples
for i in range(120):
    img_f = os.path.join(train_img_dir, f"site_train_{i:04d}.jpg")
    lbl_f = os.path.join(train_lbl_dir, f"site_train_{i:04d}.txt")
    create_synthetic_scene(img_f, lbl_f, seed=i)

# Generate 30 Val samples (distinct seed offset to ensure unseen site variation)
for i in range(30):
    img_f = os.path.join(val_img_dir, f"site_val_{i:04d}.jpg")
    lbl_f = os.path.join(val_lbl_dir, f"site_val_{i:04d}.txt")
    create_synthetic_scene(img_f, lbl_f, seed=i + 500)

# Generate 20 Test samples (held-out test site conditions)
for i in range(20):
    img_f = os.path.join(test_img_dir, f"site_test_{i:04d}.jpg")
    lbl_f = os.path.join(test_lbl_dir, f"site_test_{i:04d}.txt")
    create_synthetic_scene(img_f, lbl_f, seed=i + 1000)

print("Generated benchmark dataset v1.0:")
print(f"Train: 120 images in {train_img_dir}")
print(f"Val:    30 images in {val_img_dir}")
print(f"Test:   20 images in {test_img_dir}")
print(f"Config: {data_yaml_path}")

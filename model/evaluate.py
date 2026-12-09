
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
BEST_MODEL = BASE_DIR / "model" / "best.pt"
DATA_YAML = BASE_DIR / "dataset" / "data.yaml"
model = YOLO(str(BEST_MODEL))
metrics = model.val(
    data=str(DATA_YAML),
    split="test",
    imgsz=640,
    batch=8,
    conf=0.001,
    plots=True
)
precision = metrics.box.mp
recall = metrics.box.mr
map50 = metrics.box.map50
map50_95 = metrics.box.map
f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall > 0 else 0
)
print("\n========== ONION GRADING MODEL EVALUATION ==========")

print(f"Precision       : {precision:.4f} ({precision * 100:.2f}%)")
print(f"Recall          : {recall:.4f} ({recall * 100:.2f}%)")
print(f"F1 Score        : {f1:.4f} ({f1 * 100:.2f}%)")
print(f"mAP@50          : {map50:.4f} ({map50 * 100:.2f}%)")
print(f"mAP@50-95       : {map50_95:.4f} ({map50_95 * 100:.2f}%)")

print("====================================================")
print("\nEvaluation completed!")

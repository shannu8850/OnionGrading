
from pathlib import Path
from ultralytics import YOLO
import shutil
# Project directories
MODEL_DIR = Path(__file__).resolve().parent
BASE_DIR = MODEL_DIR.parent

DATA_YAML = BASE_DIR / "dataset" / "data.yaml"
BEST_MODEL = MODEL_DIR / "best.pt"

model = YOLO(str(BEST_MODEL))

model.train(
    data=str(DATA_YAML),

    epochs=150,
    imgsz=640,
    batch=16,
    device=0,

    optimizer="AdamW",
    lr0=0.0005,
    lrf=0.01,
    weight_decay=0.0005,
    patience=30,

    # Geometric augmentation
    degrees=5,
    translate=0.05,
    scale=0.2,
    fliplr=0.5,
    flipud=0.0,

    # Colour augmentation
    hsv_h=0.015,
    hsv_s=0.3,
    hsv_v=0.2,

    # Image augmentation
    mosaic=0.3,
    mixup=0.0,
    close_mosaic=10,

    # Save separately
    project=str(MODEL_DIR / "runs"/"testing"),
    name="onion_finetune",
    exist_ok=False,

    plots=True,
)


NEW_MODEL = (
    MODEL_DIR / "runs" /
    "onion_finetune" / "weights" / "best.pt"
)

TESTING_MODEL = MODEL_DIR / "testing.pt"

shutil.copy2(NEW_MODEL, TESTING_MODEL)

print(f"New model saved: {TESTING_MODEL}")
print("\nFine-tuning completed!")
print(
    "New model:",
    MODEL_DIR / "runs" / "onion_finetune" / "weights" / "best.pt"
)


from pathlib import Path
import yaml
import numpy as np
from ultralytics import YOLO

# --------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

MODEL_PATH = BASE_DIR / "best.pt"
DATA_YAML = PROJECT_DIR / "dataset" / "data.yaml"

IMAGE_SIZE = 640
BATCH_SIZE = 8
CONFIDENCE = 0.001

# --------------------------------
# 2. LOAD DATASET CONFIGURATION
# --------------------------------

with open(DATA_YAML, "r") as file:
    data = yaml.safe_load(file)

dataset_root_value = data.get("path")

if dataset_root_value:
    dataset_root = Path(dataset_root_value)
    if not dataset_root.is_absolute():
        dataset_root = (DATA_YAML.parent / dataset_root).resolve()
else:
    dataset_root = DATA_YAML.parent.resolve()

if not dataset_root.is_absolute():
    dataset_root = DATA_YAML.parent / dataset_root

test_path = Path(data["test"])

if not test_path.is_absolute():
    test_path = dataset_root / test_path

test_images = test_path.resolve()

# YOLO dataset convention:
# test/images/image.jpg
# test/labels/image.txt

test_labels = test_images.parent / "labels"

if not test_images.exists():
    raise FileNotFoundError(f"Test images not found: {test_images}")

if not test_labels.exists():
    raise FileNotFoundError(f"Test labels not found: {test_labels}")

# Class names
names = data["names"]

if isinstance(names, dict):
    class_names = [names[i] for i in sorted(names)]
else:
    class_names = names

num_classes = len(class_names)

# --------------------------------
# 3. LOAD TRAINED MODEL
# --------------------------------

print("Loading trained YOLO model...")

model = YOLO(str(MODEL_PATH))

print("Model loaded successfully!")

# --------------------------------
# 4. GET TEST IMAGES
# --------------------------------

extensions = ["*.jpg", "*.jpeg", "*.png", "*.bmp", "*.webp"]

image_paths = []

for ext in extensions:
    image_paths.extend(test_images.glob(ext))

image_paths = sorted(image_paths)

if not image_paths:
    raise ValueError("No test images found!")

print(f"\nTotal test images: {len(image_paths)}")

# --------------------------------
# 5. RUN GPU PREDICTIONS
# --------------------------------

actual = []
predicted = []

correct = 0
no_detection = 0

confusion_matrix = np.zeros(
    (num_classes, num_classes + 1),
    dtype=int
)

print("\nRunning image-level classification evaluation...\n")

results = model.predict(
    source=str(test_images),
    imgsz=IMAGE_SIZE,
    conf=CONFIDENCE,
    batch=BATCH_SIZE,
    device=0,
    stream=True,
    verbose=False
)

for result in results:

    image_path = Path(result.path)

    label_path = test_labels / (image_path.stem + ".txt")

    if not label_path.exists():
        raise FileNotFoundError(
            f"Missing ground-truth label: {label_path}"
        )

    # Read actual class labels
    gt_classes = []

    with open(label_path, "r") as file:
        for line in file:
            values = line.strip().split()

            if values:
                gt_classes.append(int(float(values[0])))

    if not gt_classes:
        raise ValueError(
            f"No ground-truth object in {image_path.name}"
        )

    # This evaluation expects one grade per image.
    unique_gt = set(gt_classes)

    if len(unique_gt) != 1:
        raise ValueError(
            f"{image_path.name} has multiple ground-truth "
            "classes. Define an image-level grading rule first."
        )

    gt = gt_classes[0]

    # Choose highest-confidence predicted detection
    if result.boxes is not None and len(result.boxes) > 0:

        best_index = int(result.boxes.conf.argmax())

        pred = int(
            result.boxes.cls[best_index].item()
        )

    else:
        # No detection counts as an incorrect prediction
        pred = num_classes
        no_detection += 1

    actual.append(gt)
    predicted.append(pred)

    confusion_matrix[gt, pred] += 1

    if pred == gt:
        correct += 1

    print(
        f"{image_path.name}: "
        f"Actual={class_names[gt]}, "
        f"Predicted="
        f"{class_names[pred] if pred < num_classes else 'No Detection'}"
    )

# --------------------------------
# 6. CALCULATE ACCURACY
# --------------------------------

total = len(actual)

accuracy = (correct / total) * 100

# Per-class accuracy
class_accuracies = []

for i in range(num_classes):

    class_total = confusion_matrix[i].sum()

    class_correct = confusion_matrix[i, i]

    class_accuracy = (
        class_correct / class_total * 100
        if class_total > 0 else 0
    )

    class_accuracies.append(class_accuracy)

balanced_accuracy = np.mean(class_accuracies)

# --------------------------------
# 7. DISPLAY RESULTS
# --------------------------------

print("\n========================================")
print(" ONION GRADING CLASSIFICATION ACCURACY")
print("========================================")

print(f"Total test images     : {total}")
print(f"Correct predictions  : {correct}")
print(f"Incorrect predictions: {total - correct}")
print(f"Missed detections     : {no_detection}")

print("----------------------------------------")

print(f"OVERALL ACCURACY      : {accuracy:.2f}%")
print(f"BALANCED ACCURACY     : {balanced_accuracy:.2f}%")

print("----------------------------------------")

for i, name in enumerate(class_names):
    print(
        f"{name} Accuracy: "
        f"{class_accuracies[i]:.2f}%"
    )

print("\nCONFUSION MATRIX")
print("Rows = Actual | Columns = Predicted")

print("Predicted:", class_names + ["No Detection"])

print(confusion_matrix)

print("\n========================================")
print("Evaluation completed successfully!")
print("========================================")

# --------------------------------
# 8. SAVE RESULTS
# --------------------------------

output_dir = BASE_DIR / "evaluation"
output_dir.mkdir(exist_ok=True)

np.savetxt(
    output_dir / "classification_confusion_matrix.csv",
    confusion_matrix,
    delimiter=",",
    fmt="%d"
)

with open(output_dir / "classification_accuracy.txt", "w") as file:

    file.write(f"Total images: {total}\n")
    file.write(f"Correct predictions: {correct}\n")
    file.write(f"Overall accuracy: {accuracy:.2f}%\n")
    file.write(f"Balanced accuracy: {balanced_accuracy:.2f}%\n")

    for i, name in enumerate(class_names):
        file.write(
            f"{name} accuracy: {class_accuracies[i]:.2f}%\n"
        )

print(f"\nResults saved in: {output_dir}")


from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
LABEL_DIRS = [
    ROOT / "dataset" / "train" / "labels",
    ROOT / "dataset" / "valid" / "labels",
    ROOT / "dataset" / "test" / "labels"
]

class_names = ["A", "B", "C", "D"]

for label_dir in LABEL_DIRS:
    counts = Counter()

    for file in label_dir.glob("*.txt"):
        with open(file) as f:
            for line in f:
                values = line.strip().split()

                if values:
                    class_id = int(float(values[0]))
                    counts[class_id] += 1

    print(f"\n{label_dir.parent.name.upper()} DISTRIBUTION")

    for i, name in enumerate(class_names):
        print(f"{name}: {counts[i]}")

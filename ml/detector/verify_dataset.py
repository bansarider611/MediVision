Loading original chest X-ray manifests...
test: 618 chest X-rays
val: 1035 chest X-rays
train: 4171 chest X-rays

Collecting negative images...
Exact duplicates removed: 5
Invalid images removed: 0

Splitting negative images...
documents/charts: train=70, val=15, test=15
documents/documents: train=70, val=15, test=15
documents/posters: train=70, val=15, test=15
documents/screenshots: train=70, val=15, test=15
documents/tables: train=70, val=15, test=15
medical/bone_xrays/ElbowLat: train=280, val=60, test=60
medical/bone_xrays/FootBones: train=244, val=52, test=54
medical/bone_xrays/HandBones: train=65, val=13, test=15
medical/bone_xrays/HipRay: train=70, val=15, test=16
medical/bone_xrays/LowerLimbs: train=39, val=8, test=9
medical/breastmnist: train=280, val=60, test=60
medical/organamnist: train=270, val=58, test=59
medical/organcmnist: train=280, val=60, test=60
medical/organsmnist: train=280, val=60, test=60
medical/retinamnist: train=280, val=60, test=60
photos/cifar10: train=1400, val=300, test=300
photos/pets: train=700, val=150, test=150
synthetic/gradient: train=70, val=15, test=15
synthetic/noise: train=70, val=15, test=15
synthetic/pattern: train=70, val=15, test=15
synthetic/shapes: train=70, val=15, test=15
synthetic/solid: train=66, val=14, test=15

Checking split overlap...
train - val: 0 duplicates
train - test: 0 duplicates
val - test: 0 duplicates

Final dataset summary
============================================================

TRAIN
Chest X-rays : 4171
Invalid      : 4884
Total        : 9055

VAL
Chest X-rays : 1035
Invalid      : 1045
Total        : 2080

TEST
Chest X-rays : 618
Invalid      : 1053
Total        : 1671

============================================================
Total detector images: 12806
Dataset preparation completed!
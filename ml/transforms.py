from torchvision import transforms


IMAGE_SIZE = (224, 224)

MEAN = [0.485, 0.456, 0.406]

STD = [0.229, 0.224, 0.225]


# Training transformations
train_transform = transforms.Compose([

    transforms.Resize(IMAGE_SIZE),

    transforms.RandomAffine(
        degrees=5,
        translate=(0.03, 0.03)
    ),

    transforms.ColorJitter(
        brightness=0.1,
        contrast=0.1
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=MEAN,
        std=STD
    )
])


# Validation and testing transformations
eval_transform = transforms.Compose([

    transforms.Resize(IMAGE_SIZE),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=MEAN,
        std=STD
    )
])
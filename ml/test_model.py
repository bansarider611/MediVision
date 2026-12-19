import torch

from model import create_model, CLASS_NAMES
from dataloader import create_dataloaders
from loss import create_loss_function


def test_forward_pass():

    # 1. Select device
    device = torch.device(
        "cuda" if torch.cuda.is_available()
        else "cpu"
    )

    print("Device:", device)

    # 2. Create DataLoaders
    train_loader, _, _ = create_dataloaders(
        batch_size=4
    )

    # 3. Load model
    model = create_model()
    model = model.to(device)

    # 4. Create weighted loss function
    criterion = create_loss_function(device)

    # 5. Get one batch
    images, labels = next(iter(train_loader))

    images = images.to(device)
    labels = labels.to(device)

    print("\nINPUT DETAILS")
    print("-" * 40)

    print("Image shape:", images.shape)
    print("Label shape:", labels.shape)
    print("Actual labels:", labels)

    # 6. Set evaluation mode
    model.eval()

    # 7. Perform forward pass
    with torch.no_grad():

        logits = model(images)

        loss = criterion(logits, labels)

        probabilities = torch.softmax(
            logits, dim=1
        )

        confidence, predictions = torch.max(
            probabilities, dim=1
        )

    # 8. Display model output
    print("\nMODEL OUTPUT")
    print("-" * 40)

    print("Logits shape:", logits.shape)
    print("Logits:\n", logits)

    print("\nProbabilities:\n", probabilities)

    print("\nLoss:", loss.item())

    # 9. Display individual results
    print("\nSAMPLE OUTPUTS (UNTRAINED CLASSIFIER)")
    print("-" * 40)

    for i in range(len(labels)):

        actual = CLASS_NAMES[labels[i].item()]

        predicted = CLASS_NAMES[
            predictions[i].item()
        ]

        score = confidence[i].item() * 100

        print(f"\nImage {i + 1}")
        print("Actual:", actual)
        print("Predicted:", predicted)
        print(f"Softmax score: {score:.2f}%")

    # 10. Verify output
    assert logits.shape == (len(labels), 2)

    assert torch.isfinite(logits).all().item()

    assert torch.isfinite(loss).item()

    assert torch.allclose(
        probabilities.sum(dim=1),
        torch.ones(len(labels), device=device),
        atol=1e-6
    )

    assert not logits.requires_grad

    print("\nAll forward pass checks passed!")
    print("Model integration successful!")


if __name__ == "__main__":
    test_forward_pass()
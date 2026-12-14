
import os
import json
import torch
import timm

from PIL import Image
from torchvision import transforms


from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = APP_ROOT / "models"

CHECKPOINT = str(MODEL_DIR / "deit_seed0.pt")
CLASS_FILE = str(MODEL_DIR / "pv_classes_recovered.json")

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def load_class_names():
    with open(CLASS_FILE, "r") as file:
        data = json.load(file)

    class_data = data["index_to_class"]

    if isinstance(class_data, list):
        return class_data

    if isinstance(class_data, dict):
        return [
            class_data[str(i)] if str(i) in class_data else class_data[i]
            for i in range(len(class_data))
        ]

    raise ValueError("Unsupported class mapping format.")


def load_prediction_model():

    if not os.path.exists(CHECKPOINT):
        raise FileNotFoundError(f"Checkpoint not found: {CHECKPOINT}")

    if not os.path.exists(CLASS_FILE):
        raise FileNotFoundError(f"Class mapping not found: {CLASS_FILE}")

    class_names = load_class_names()

    model = timm.create_model(
        "deit_small_patch16_224",
        pretrained=False,
        num_classes=38
    )

    checkpoint = torch.load(
        CHECKPOINT,
        map_location=DEVICE,
        weights_only=True
    )

    if isinstance(checkpoint, dict):
        if "state_dict" in checkpoint:
            checkpoint = checkpoint["state_dict"]
        elif "model_state_dict" in checkpoint:
            checkpoint = checkpoint["model_state_dict"]
        elif "model" in checkpoint:
            checkpoint = checkpoint["model"]

    model.load_state_dict(checkpoint)
    model.to(DEVICE)
    model.eval()

    return model, class_names


transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


def predict_image(image, model, class_names):

    if isinstance(image, str):
        image = Image.open(image).convert("RGB")
    else:
        image = image.convert("RGB")

    input_tensor = transform(image).unsqueeze(0).to(DEVICE)

    with torch.inference_mode():
        logits = model(input_tensor)
        probabilities = torch.softmax(logits, dim=1)[0]

    top_values, top_indices = torch.topk(
        probabilities,
        k=3
    )

    predictions = []

    for rank, (score, index) in enumerate(
        zip(top_values, top_indices), start=1
    ):
        predictions.append({
            "rank": rank,
            "class_name": class_names[index.item()],
            "confidence": round(score.item() * 100, 2)
        })

    return {
        "predictions": predictions,
        "probabilities": probabilities.detach().cpu().numpy()
    }

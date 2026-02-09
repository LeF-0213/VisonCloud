import torch, os
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
from typing import List, Dict, Any
from torchvision.models._meta import _IMAGENET_CATEGORIES

IMAGENET_CLASSES = _IMAGENET_CATEGORIES
SUPPORTED_MODELS = {
    "resnet18": models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1),
    "resnet50": models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V1),
    "mobilenet_v3": models.mobilenet_v3_small(weights=models.MobileNet_V3_Small_Weights.IMAGENET1K_V1),
    "efficientnet_b0": models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1),
}
_MODEL_CACHE = {}

def _get_transform():
    return transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

def get_model(model_name: str):
    if model_name not in SUPPORTED_MODELS:
        raise ValueError(f"Model {model_name} not supported")
    model = SUPPORTED_MODELS[model_name]
    model.eval()
    return model

def run_inference(image_path: str, model_name: str, top_k: int = 3) -> List[Dict[str, Any]]:
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image file {image_path} not found")
    img = Image.open(image_path).convert("RGB")
    transform = _get_transform()
    x = transform(img).unsqueeze(0)
    model = get_model(model_name)
    with torch.no_grad():
        logits = model(x)
    probs = torch.softmax(logits, dim=1).squeeze(0)
    k = min(top_k, probs.size(0))
    top_probs, top_indices = torch.topk(probs, k)
    result = []
    for idx, prob in zip(top_indices.tolist(), top_probs.tolist()):
        label = IMAGENET_CLASSES[idx] if idx < len(IMAGENET_CLASSES) else f"class_{idx}"
        result.append({"label": label, "score": round(float(prob), 4)})

    return result
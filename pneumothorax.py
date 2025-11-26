import segmentation_models_pytorch as smp
import cv2
import numpy as np
import torch
from PIL import Image
import pydicom


# DEFINE MODEL AND LOAD WEIGHTS

ENCODER = 'efficientnet-b4'
ENCODER_WEIGHTS = 'imagenet'
CLASSES = ['pneumothorax']
ACTIVATION = 'sigmoid'

pneumothorax_model = smp.Unet(
    encoder_name=ENCODER,
    classes=len(CLASSES),
    activation=ACTIVATION
).to("cpu")

state_dict = torch.load("neural_networks_weights/pneumothorax_078_clahe.pth", map_location=torch.device('cpu'), weights_only=True)
pneumothorax_model.load_state_dict(state_dict)


def dcm_to_png(dcm_path, png_path):
    dicom = pydicom.dcmread(dcm_path)
    image = dicom.pixel_array
    image = cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX)
    image = image.astype(np.uint8)
    Image.fromarray(image).save(png_path)
    return png_path


def predict_pneumothorax(model, image_path):
    # Check if the file is a .dcm file
    if image_path.endswith('.dcm'):
        # Convert .dcm to .png
        png_path = image_path.replace('.dcm', '.png')
        image_path = dcm_to_png(image_path, png_path)

    # Load and convert image
    image = cv2.imread(image_path, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Image could not be loaded. Check the file path and format.")

    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # Resize image to 512x512
    image_resized = cv2.resize(image, (512, 512))

    # Normalize image
    image_normalized = image_resized / 255.0

    # Convert to tensor
    image_tensor = np.transpose(image_normalized, (2, 0, 1))  # HWC to CHW
    image_tensor = torch.from_numpy(image_tensor).float().unsqueeze(0)  # Add batch dimension
    image_tensor = image_tensor.to("cpu")

    # Predict mask
    model.eval()
    with torch.no_grad():
        output = model(image_tensor)

    output = output.sigmoid().cpu().numpy().squeeze(0)  # Remove batch dimension
    mask = (output > 0.5).astype(np.float32)

    # Create overlay image with predicted mask
    overlay_pred = image_resized.copy()
    overlay_pred[mask[0] > 0.5] = [0, 255, 255]  # Blue color for mask

    # Convert images to PIL format
    original_image_pil = Image.fromarray(image_resized.astype(np.uint8))
    mask_image_pil = Image.fromarray(overlay_pred.astype(np.uint8))

    return original_image_pil, mask_image_pil

import torch
import torchvision.models as models
import torch.nn as nn
from torchvision import transforms
import pydicom
import numpy as np
import io
from src.pdf_drawer.pdf_drawing import Image, Text, Drawer
from PIL import Image as PILImage

import matplotlib
matplotlib.use('Agg')


device = torch.device('cpu')

size = (500, 500)
std_bone_age = 41.18202
mean_bone_age = 127.32075


class HandAge(nn.Module):
    def __init__(self):
        super(HandAge, self).__init__()
        self.cnn = models.densenet169(weights="DenseNet169_Weights.DEFAULT")
        # num_ftrs = self.cnn.classifier.in_features
        self.cnn.classifier = nn.Identity()

        self.fc_gender = nn.Linear(2, 32)  # Linear layer for gender info

        self.fc = nn.Sequential(
            nn.Linear(1664 + 32, 512),
            nn.ReLU(inplace=True),
            nn.Linear(512, 256),
            nn.ReLU(inplace=True),
            nn.Linear(256, 1)
        )

    def forward(self, x, gender):
        cnn_features = self.cnn(x)
        gender_features = self.fc_gender(gender)
        combined_features = torch.cat((cnn_features, gender_features), dim=1)
        output = self.fc(combined_features)
        return output


def predict(model, img, gender):
    with torch.inference_mode():
        img = eval_transforms(img).unsqueeze(0).to(device)
        gender_onehot = torch.eye(2)[torch.tensor(gender, dtype=torch.float).long()].unsqueeze(0).to(device)
        prediction = ((model(img, gender_onehot) * std_bone_age) + mean_bone_age).item()
        img, gender = img.to('cpu'), gender_onehot.to('cpu')
        return prediction


eval_transforms = transforms.Compose([
    transforms.Resize(size),
    transforms.ToTensor()
])

bone_age_model = HandAge()
bone_age_model = bone_age_model.to(device)
bone_age_model.load_state_dict(torch.load("neural_networks_weights/densenet169_gender.pth", map_location=torch.device('cpu'), weights_only=True))
bone_age_model.eval()


def format_age(months):
    years = int(months // 12)
    remaining_months = int(months % 12)
    if years == 0:
        return f"{remaining_months} months"
    elif years == 1:
        return f"{years} year {remaining_months} months"
    else:
        return f"{years} years {remaining_months} months"


def convert_years_to_years_months(age_in_years: float) -> str:
    years = int(age_in_years)
    months = int((age_in_years - years) * 12)
    return f"{years} years {months} months"


def convert_to_years(duration: str) -> float:
    parts = duration.split()
    years = 0
    months = 0

    for i in range(0, len(parts), 2):
        if parts[i + 1].startswith("year"):
            years += int(parts[i])
        elif parts[i + 1].startswith("month"):
            months += int(parts[i])

    total_years = years + (months / 12)
    return round(total_years, 2)


def read_dicom(file):
    try:
        ds = pydicom.dcmread(file)
        patient_name = ds.get('PatientName', 'Unknown')
        patient_birth_date = ds.get('PatientBirthDate', 'Unknown')
        study_date = ds.get('StudyDate', 'Unknown')
        image = ds.pixel_array
        return image, patient_name, patient_birth_date, study_date
    except Exception as e:
        raise ValueError(f"Error processing DICOM file: {str(e)}")


def save_dicom_image(image, path):
    plt.imsave(path, image, cmap='gray')


def plot_normal_distributions(real_age, predicted_age, real_std_dev, predicted_std_dev):
    fig, ax = plt.subplots()
    x = np.linspace(real_age - 5, predicted_age + 5, 1000)
    real_age = round(real_age, 2)
    real_dist = np.exp(-(x - real_age) ** 2 / (2 * real_std_dev ** 2))
    predicted_dist = np.exp(-(x - predicted_age) ** 2 / (2 * predicted_std_dev ** 2))
    ax.fill_between(x, real_dist, color='blue', alpha=0.5,
                    label=f'Real age of patient ({real_age} years, σ={real_std_dev})')
    ax.fill_between(x, predicted_dist, color='red', alpha=0.5,
                    label=f'Predicted age by model ({predicted_age} years, σ={predicted_std_dev})')
    ax.set_title('Comparison of Normal Distributions of Real and Predicted Age')
    ax.set_xlabel('Age (years)')
    ax.set_ylabel('Probability Density')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=1)
    return fig


import matplotlib.pyplot as plt


def plot_age_comparison(real_age, std, predicted_age):
    fig, ax = plt.subplots(figsize=(15, 3))

    # Automatic scaling of the x-axis
    min_x = min(real_age - 2 * std, predicted_age - 2 * std)
    max_x = max(real_age + 2 * std, predicted_age + 2 * std)

    # Coloring the entire area outside the green zone in red
    ax.axvspan(min_x, real_age - std, color='#FF0000', alpha=0.5)
    ax.axvspan(real_age + std, max_x, color='#FF0000', alpha=0.5)

    # Main lines and zones
    ax.axvline(real_age, color='blue', linestyle='--', label='Real Age')
    ax.axvspan(real_age - std, real_age + std, color='#00FF00', alpha=0.5, label=f'±{std} years from real age')
    ax.axvline(predicted_age, color='black', linestyle='-', label='Predicted Age')

    # X-axis range
    ax.set_xlim(min_x, max_x)
    ax.set_ylim(0, 1)
    ax.set_xlabel('Age (years)')
    ax.set_yticks([])
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=1)

    return fig


def image_size_transform(reals: tuple, max_w: float, max_h: float):
    """
    Transforms image sizes based on maximum width and height while maintaining aspect ratio.

    Args:
        reals: Tuple consisting of tuples of (width, height).
            Example: ((img1.width, img1.height), (img2.width, img2.height))

        max_w: Maximal width of the images.

        max_h: Maximal height of the images.

    Returns:
        Tuple of transformed image sizes.
    """
    transformed_sizes = []

    for width, height in reals:
        aspect_ratio = width / height

        # Initialize new dimensions to the original dimensions
        new_width, new_height = width, height

        # Check if the height exceeds the maximum height
        if height > max_h:
            new_height = max_h
            new_width = max_h * aspect_ratio

        # Check if the new width exceeds the maximum width after height adjustment
        if new_width > max_w:
            new_width = max_w
            new_height = max_w / aspect_ratio

        # Ensure that neither dimension exceeds the maximum limits
        new_width = min(new_width, max_w)
        new_height = min(new_height, max_h)

        transformed_sizes.append((new_width, new_height))

    return tuple(transformed_sizes)


def generate_pdf(real_age, predicted_bone_age, hand_xray_path, pdf_path,
                 real_std_dev=0.75, predicted_std_dev=0.75, header_path='static/img/header.png'):
    fpdf = Drawer(save_path=pdf_path)
    fpdf.add_page()
    a4 = fpdf.file.w, fpdf.file.h

    header_image = Image(0, 0, w=a4[0], image=header_path)
    fpdf.add(header_image)

    # Date text
    x, y = 15, 35
    from datetime import datetime, timezone
    date_generated = datetime.now(timezone.utc).strftime("%d.%m.%Y")
    date_desc_text = Text(x, y, "Date:", style='B')
    date_text = Text(x + 70, y, date_generated)
    fpdf.add(date_desc_text)
    fpdf.add(date_text)

    # Time text
    y += 8
    time_generated = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
    real_age_text = Text(x, y, "Time:", style='B')
    real_age_num = Text(x + 70, y, time_generated)
    fpdf.add(real_age_text)
    fpdf.add(real_age_num)

    # Real age text
    y += 8
    real_age_text = Text(x, y, "Patient real bone age:", style='B')
    real_age_num = Text(x + 70, y, f"{round(real_age, 2)} years")
    fpdf.add(real_age_text)
    fpdf.add(real_age_num)

    # Predicted age text
    y += 8
    predicted_age_text = Text(x, y, "Patient predicted bone age:", style='B')
    predicted_age_num = Text(x + 70, y, f"{predicted_bone_age} years")
    fpdf.add(predicted_age_text)
    fpdf.add(predicted_age_num)

    # Hand X-ray and graph
    hand_xray_image = PILImage.open(hand_xray_path)
    #   uncomment to get info
    #   print(hand_xray_image.width, hand_xray_image.height)

    real_normal_distribution_fig = plot_normal_distributions(real_age, predicted_bone_age, real_std_dev,
                                                             predicted_std_dev)
    buf1 = io.BytesIO()
    real_normal_distribution_fig.savefig(buf1, format='png', bbox_inches='tight')
    buf1.seek(0)
    real_graph_image = PILImage.open(buf1)
    #   uncomment to get info
    #   print(real_graph_image.width, real_graph_image.height)

    y += 12
    img_width = (a4[0] - 30) / 2
    img_height_max = a4[1] / 3
    resized = image_size_transform(
        ((hand_xray_image.width, hand_xray_image.height), (real_graph_image.width, real_graph_image.height)),
        max_w=img_width, max_h=img_height_max)

    max_height = max(resized[0][1], resized[1][1])
    xray_offset_x = (img_width - resized[0][0]) / 2
    real_offset_x = (img_width - resized[1][0]) / 2
    xray_offset_y = (max_height - resized[0][1]) / 2
    real_offset_y = (max_height - resized[1][1]) / 2

    xray_image = Image(x + xray_offset_x, y + xray_offset_y,
                       w=resized[0][0], image=hand_xray_image)
    real_image = Image(x + real_offset_x + img_width, y + real_offset_y,
                       w=resized[1][0], image=real_graph_image)
    fpdf.add(xray_image)
    fpdf.add(real_image)

    # Comparison of real and predicted bone age graph
    y += max_height + 12
    comparison_fig = plot_age_comparison(real_age, predicted_age=predicted_bone_age, std=real_std_dev)
    buf2 = io.BytesIO()
    comparison_fig.savefig(buf2, format='png', bbox_inches='tight')
    buf2.seek(0)
    comparison_graph_image = PILImage.open(buf2)

    img_width = a4[0] - 30
    img_height_max = a4[1] / 6
    resized = image_size_transform(
        ((comparison_graph_image.width, comparison_graph_image.height), (1, 1)),
        max_w=img_width, max_h=img_height_max)
    comparison_offset_x = (img_width - resized[0][0]) / 2

    comparison_image = Image(x + comparison_offset_x, y,
                             w=resized[0][0], image=comparison_graph_image)
    fpdf.add(comparison_image)

    fpdf.save()

from PIL import Image
import cairosvg
import os

# Пути к изображениям
image_paths = [
    "I:/RadToolsAI/static/img/service-1.jpg",
    "I:/RadToolsAI/static/img/service-2.jpg",
    "I:/RadToolsAI/static/img/service-3.jpg",
    "I:/RadToolsAI/static/img/hand.jpg",
    "I:/RadToolsAI/static/img/carousel-1.svg",
    "I:/RadToolsAI/static/img/carousel-2.svg",
    "I:/RadToolsAI/static/img/banner.svg",
]

# Конвертация изображений в формат WebP
for image_path in image_paths:
    if os.path.exists(image_path):
        if image_path.lower().endswith('.svg'):
            # Конвертируем SVG в PNG
            png_path = image_path.rsplit('.', 1)[0] + ".png"
            cairosvg.svg2png(url=image_path, write_to=png_path)
            image_path = png_path

        with Image.open(image_path) as img:
            webp_path = image_path.rsplit('.', 1)[0] + ".webp"
            img.save(webp_path, "webp")
            print(f"Конвертировано: {webp_path}")

            # Удаляем временный PNG файл, если он был создан
            if image_path.lower().endswith('.png'):
                os.remove(image_path)
    else:
        print(f"Файл не найден: {image_path}")

import numpy as np
from PIL import Image

def embed_image(image_path) -> np.ndarray:
    # генерирует векторное представление для изображения
    # использует простые статистические признаки вместо нейросети
    try:
        if isinstance(image_path, str):
            img = Image.open(image_path).convert("RGB")
        else:
            img = image_path.convert("RGB")
        
        # уменьшаем изображение для быстрой обработки
        img_small = img.resize((32, 32))
        
        # конвертируем в numpy массив
        img_array = np.array(img_small).astype(np.float32) / 255.0
        
        # вычисляем простые статистики
        mean_color = img_array.mean(axis=(0, 1))
        std_color = img_array.std(axis=(0, 1))
        
        # вычисляем гистограммы для каждого канала
        hist_r = np.histogram(img_array[:,:,0].flatten(), bins=32, range=(0, 1))[0]
        hist_g = np.histogram(img_array[:,:,1].flatten(), bins=32, range=(0, 1))[0]
        hist_b = np.histogram(img_array[:,:,2].flatten(), bins=32, range=(0, 1))[0]
        
        # собираем все признаки в один вектор
        features = np.concatenate([
            mean_color,
            std_color,
            hist_r, hist_g, hist_b
        ])
        
        # дополняем до 1280 размерности
        if len(features) < 1280:
            repeat_times = 1280 // len(features) + 1
            features = np.tile(features, repeat_times)[:1280]
        elif len(features) > 1280:
            features = features[:1280]
        
        # нормализуем
        features = features / (np.linalg.norm(features) + 1e-10)
        
        return features.astype(np.float32)
        
    except Exception as e:
        print(f"ошибка в embed_image: {e}")
        # возвращаем случайный вектор в случае ошибки
        return np.random.randn(1280).astype(np.float32)
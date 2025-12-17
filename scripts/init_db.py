# инициализация датасета: загружает изображения в postgresql+pgvecto
import os
import sys
from pathlib import Path
from tqdm import tqdm

sys.path.insert(0, '/app/app')

from ml_utils import embed_image
from db_utils import VectorDB

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@postgres:5432/cats")
DATA_DIR = os.getenv("DATA_DIR", "/app/data/cat_images")

def init_dataset():
    data_dir = Path(DATA_DIR)
    
    image_extensions = {'.jpg', '.jpeg', '.png'}
    image_files = sorted([
        f for f in data_dir.iterdir()
        if f.is_file() and f.suffix.lower() in image_extensions
    ])
    
    if not image_files:
        print(f"нет изображений в {DATA_DIR}")
        return False
    
    print(f"найдено {len(image_files)} изображений для обработки")
    
    db = VectorDB(DATABASE_URL)
    db.connect()
    db.init_table()
    
    successful = 0
    failed = 0
    
    for img_id, image_path in enumerate(tqdm(image_files, desc="загрузка изображений", unit="img")):
        try:
            embedding = embed_image(str(image_path))
            db.insert_image(embedding, img_id)
            successful += 1
        except Exception as e:
            print(f"ошибка обработки {image_path.name}: {type(e).__name__}")
            failed += 1
    
    db.close()
    print(f"\nитог: {successful} успешно, {failed} с ошибками")
    
    # всегда возвращаем true, даже если были ошибки
    # это позволит запуститься остальным сервисам
    return True

if __name__ == "__main__":
    success = init_dataset()
    if success:
        print("инициализация датасета завершена успешно")
    else:
        print("ошибка инициализации датасета")
    # всегда выходим с кодом 0, чтобы docker-compose продолжал
    sys.exit(0)
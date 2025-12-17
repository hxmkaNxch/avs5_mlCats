import sys
import os
sys.path.insert(0, '/app/app')

from ml_utils import embed_image
from db_utils import VectorDB, S3Storage

from flask import Flask, request, jsonify
from PIL import Image
import uuid
import io
import numpy as np

app = Flask(__name__)

# инициализация клиентов
db = VectorDB(os.getenv("DATABASE_URL", "postgresql://postgres:postgres@postgres:5432/cats"))
s3 = S3Storage(
    endpoint=os.getenv("S3_ENDPOINT", "http://minio:9000"),
    access_key=os.getenv("S3_ACCESS_KEY", "minioadmin"),
    secret_key=os.getenv("S3_SECRET_KEY", "minioadmin"),
    bucket=os.getenv("S3_BUCKET", "cats")
)

# подключаемся при старте
try:
    db.connect()
    db.init_table()
    print("база данных подключена успешно")
except Exception as e:
    print(f"ошибка подключения к базе данных: {e}")

@app.route("/similar", methods=["POST"])
def similar():
    # POST /similar — принимает изображение, возвращает список похожих записей
    if 'image' not in request.files:
        return jsonify({"error": "нет файла изображения"}), 400
    
    file = request.files['image']
    img = Image.open(file.stream)
    
    # генерируем эмбеддинг
    embedding = embed_image(img)
    
    # ищем похожие
    similar_records = db.find_similar(embedding, limit=5)
    
    # форматируем результат
    result = []
    for img_id, distance in similar_records:
        result.append({
            "id": img_id,
            "distance": float(distance),
            "url": f"/image/{img_id}"
        })
    
    return jsonify({"similar": result}), 200

@app.route("/upload", methods=["POST"])
def upload():
    # POST /upload — загружает одно изображение, сохраняет в s3 и в бд
    if 'image' not in request.files:
        return jsonify({"error": "нет файла изображения"}), 400
    
    file = request.files['image']
    img_id = str(uuid.uuid4())
    
    try:
        # сохраняем в s3
        object_name = f"{img_id}.jpg"
        s3.upload_image(file, object_name)
        
        # генерируем эмбеддинг и сохраняем в бд
        img = Image.open(file.stream)
        embedding = embed_image(img)
        db.insert_image(embedding, img_id)
        
        return jsonify({
            "id": img_id,
            "url": f"/image/{img_id}",
            "message": "изображение загружено успешно"
        }), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/init-status", methods=["GET"])
def init_status():
    # GET /init-status — возвращает прогресс фоновой инициализации датасета
    return jsonify({
        "is_running": False,
        "total": 0,
        "processed": 0,
        "failed": 0
    }), 200

@app.route("/stats", methods=["GET"])
def stats():
    # GET /stats - возвращает статистику по бд
    try:
        cur = db.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM embeddings;")
        count = cur.fetchone()[0]
        cur.close()
        
        return jsonify({
            "total_images": count,
            "db_status": "connected"
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv("API_PORT", 5000))
    print(f"запуск API сервера на порту {port}")
    app.run(host='0.0.0.0', port=port, debug=False)
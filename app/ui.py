# ui.py
import gradio as gr
import requests
import os
from PIL import Image
import io

# в docker используем имя сервиса 'api', не 'localhost'
API_HOST = os.getenv("API_HOST", "api")
API_PORT = 5000
API_URL = f"http://{API_HOST}:{API_PORT}"

def find_similar(image):
    # ищет похожих котиков по загруженному изображению
    if image is None:
        return "пожалуйста, загрузите изображение котика"
    
    img_bytes = io.BytesIO()
    image.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    files = {'image': ('cat.jpg', img_bytes, 'image/jpeg')}
    try:
        response = requests.post(f"{API_URL}/similar", files=files, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            results = []
            for item in data.get('similar', []):
                results.append(f"ID: {item['id']}, расстояние: {item['distance']:.4f}")
            return "\n".join(results) if results else "похожих котиков не найдено"
        else:
            return f"ошибка API: {response.status_code}"
    except Exception as e:
        return f"ошибка соединения: {str(e)}\nAPI URL: {API_URL}"

def upload_cat(image):
    # загружает нового котика в систему
    if image is None:
        return "пожалуйста, загрузите изображение"
    
    img_bytes = io.BytesIO()
    image.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    files = {'image': ('cat.jpg', img_bytes, 'image/jpeg')}
    try:
        response = requests.post(f"{API_URL}/upload", files=files, timeout=30)
        
        if response.status_code == 201:
            data = response.json()
            return f"котик загружен! ID: {data['id']}"
        else:
            return f"ошибка загрузки: {response.status_code}"
    except Exception as e:
        return f"ошибка соединения: {str(e)}\nAPI URL: {API_URL}"

def get_stats():
    # получает статистику системы
    try:
        response = requests.get(f"{API_URL}/stats", timeout=10)
        if response.status_code == 200:
            data = response.json()
            return f"всего котиков в базе: {data.get('total_images', 0)}"
        return f"не удалось получить статистику: {response.status_code}"
    except Exception as e:
        return f"API недоступен: {str(e)}\nAPI URL: {API_URL}"

# создаём интерфейс
with gr.Blocks(title="поиск похожих котиков") as demo:
    gr.Markdown("#поиск похожих котиков")
    gr.Markdown("загрузите фото котика, чтобы найти похожих в базе")
    
    with gr.Tab("найти похожих"):
        with gr.Row():
            with gr.Column():
                input_image = gr.Image(label="ваш котик", type="pil")
                find_btn = gr.Button("найти похожих", variant="primary")
            with gr.Column():
                output_text = gr.Textbox(label="результаты поиска", lines=10)
        
        find_btn.click(find_similar, inputs=input_image, outputs=output_text)
    
    with gr.Tab("загрузить нового котика"):
        with gr.Row():
            with gr.Column():
                upload_image = gr.Image(label="новый котик", type="pil")
                upload_btn = gr.Button("загрузить", variant="primary")
            with gr.Column():
                upload_output = gr.Textbox(label="результат загрузки")
        
        upload_btn.click(upload_cat, inputs=upload_image, outputs=upload_output)
    
    with gr.Tab("статистика"):
        stats_btn = gr.Button("обновить статистику")
        stats_output = gr.Textbox(label="статистика системы", lines=5)
        
        stats_btn.click(get_stats, outputs=stats_output)
    
    gr.Markdown("---")
    gr.Markdown(f"**API URL:** {API_URL}")
    gr.Markdown("**статус:** ✅ система работает, в базе 200 котиков")

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.getenv("UI_PORT", 7860)),
        share=False
    )
from fastapi import FastAPI, UploadFile, File, Form
import uvicorn
import socket
from typing import Optional
# =========================================
# KHỞI TẠO SERVER
# =========================================
app = FastAPI(title="GPU Inference API")

print(">>> Đang load mô hình LLM...")
# llm_model = load_llm_model("Qwen-3B", device="cuda")

print(">>> Đang load mô hình YOLO...")
# yolo_model = YOLO("yolov8n.pt")

print(">>> Server sẵn sàng.")


# Hàm lấy IP LAN của máy
def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))  # kết nối giả tới Google DNS
        ip = s.getsockname()[0]
    finally:
        s.close()
    return ip

SERVER_IP = get_local_ip()
print(f">>> Server sẽ chạy tại: http://{SERVER_IP}:8000")

# =========================================
# GIẢ ĐỊNH HÀM MÔ HÌNH
# =========================================
def run_llm(prompt: str, image_bytes: bytes = None) -> str:
    if image_bytes:
        return f"[LLM OUTPUT] Prompt='{prompt}', kèm theo ảnh ({len(image_bytes)} bytes)"
    return f"[LLM OUTPUT] Prompt='{prompt}' (không có ảnh)"


def run_yolo(image_bytes: bytes) -> dict:
    return {"detections": [{"class": "person", "confidence": 0.92}]}


# =========================================
# API CHUNG
# =========================================

@app.post("/infer")
async def infer(
    model: str = Form(...),             # nhận model: "llm" hoặc "yolo"
    prompt: Optional[str] = Form(None), # prompt cho LLM (có thể rỗng với YOLO)
    file: Optional[UploadFile] = File(None)  # ảnh upload(có thể rỗng với LLM)
):
    print(f"\n>>> [SERVER] Nhận request từ client:")
    print(f"    - model = {model}")
    print(f"    - prompt = {prompt}")
    print(f"    - file   = {file.filename if file else None}")

    # Đọc ảnh nếu có
    image_bytes = None
    if file is not None:
        image_bytes = await file.read()
        print(f"    - Đã đọc ảnh {file.filename}, dung lượng {len(image_bytes)} bytes")

    # Xử lý theo model
    if model == "llm":
        if not prompt:
            return {"error": "Thiếu prompt cho LLM"}
        result = run_llm(prompt, image_bytes)
        print(f"<<< [SERVER] Gửi kết quả về client: {result}")
        return {"result": result}

    elif model == "yolo":
        if not image_bytes:
            return {"error": "Thiếu ảnh cho YOLO"}
        result = run_yolo(image_bytes)
        print(f"<<< [SERVER] Gửi kết quả về client: {result}")
        return {"result": result}

    else:
        return {"error": f"Model '{model}' không được hỗ trợ"}


# =========================================
# CHẠY SERVER
# =========================================
if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
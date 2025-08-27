import requests
import os
import yaml
import socket

with open("conf.yml", "r") as f:
    config = yaml.safe_load(f)

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    finally:
        s.close()
    return ip

LOCAL_IP = get_local_ip()
SUBNET = ".".join(LOCAL_IP.split(".")[:-1])  # vd 192.168.1
SERVER_URL = None

# Quét dải 192.168.1.1 → 192.168.1.255 để tìm server
print(">>> Đang dò tìm server trong mạng LAN...")
for i in range(1, 255):
    ip = f"http://{SUBNET}.{i}:8000"
    try:
        resp = requests.get(ip + "/docs", timeout=0.5)
        if resp.status_code == 200:
            SERVER_URL = f"{ip}/infer"
            print(f">>> Tìm thấy server: {SERVER_URL}")
            break
    except:
        pass

if not SERVER_URL:
    raise RuntimeError("Không tìm thấy server trong mạng LAN")


# ===============================
# HÀM GỌI API
# ===============================

def send_llm(prompt: str, image_path: str = None):
    payload = {"model": "llm", "prompt": prompt}

    if image_path and os.path.exists(image_path):
        files = {"file": open(image_path, "rb")}
        print(f">>> GỬI PROMPT + ẢNH LÊN SERVER: {payload}, file={image_path}")
        response = requests.post(SERVER_URL, data=payload, files=files)
    else:
        print(f">>> GỬI PROMPT LÊN SERVER: {payload}")
        response = requests.post(SERVER_URL, data=payload)

    print(">>> KẾT QUẢ NHẬN VỀ:", response.json())


def send_yolo(image_path: str):
    payload = {"model": "yolo"}
    files = {"file": open(image_path, "rb")}

    print(f">>> GỬI ẢNH LÊN SERVER: {image_path}")
    response = requests.post(SERVER_URL, data=payload, files=files)
    print(">>> KẾT QUẢ NHẬN VỀ:", response.json())


if __name__ == "__main__":
    model = input("Chọn model (llm/yolo): ").strip()

    if model == "llm":
        prompt = input("Nhập prompt cho LLM: ")
        img_path = input("Nhập đường dẫn ảnh (nhấn Enter nếu không có): ").strip()
        img_path = img_path if img_path else None
        send_llm(prompt, img_path)

    elif model == "yolo":
        img_path = input("Nhập đường dẫn ảnh cho YOLO: ")
        send_yolo(img_path)

    else:
        print("Model không hợp lệ! Chỉ hỗ trợ: llm, yolo")

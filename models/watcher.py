#!/usr/bin/env python3
# ========================================
# watcher.py — Telegram + Node-RED Model Watcher
# ========================================

import os
import time
import json
import torch
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
from flask import Flask, request, jsonify
import requests
from datetime import datetime
from leaf_model import LeafDiseaseModel

# -------------------------------
# CONFIGURATION
# -------------------------------
WATCH_FOLDER = "/home/hannahjoatheron/telegram_images"
MODEL_PATH = "/home/hannahjoatheron/model.pth"
NODE_RED_URL = "http://127.0.0.1:1880/telegram_reply"

# -------------------------------
# LOAD MODEL
# -------------------------------
print("🧠 Loading model...")
model = LeafDiseaseModel()
state = torch.load(MODEL_PATH, map_location="cpu")
model.load_state_dict(state)   # strict=True now that keys match

model.eval()
print("🚀 Model watcher ready!")

# -------------------------------
# IMAGE PREPROCESSING
# -------------------------------
preprocess = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])

# NOTE: ensure this matches your training labels
class_names = ["Diseased", "Healthy", "Other"]


# -------------------------------
# FLASK SERVER FOR /notify
# -------------------------------
app = Flask(__name__)

@app.route("/notify", methods=["POST"])
def notify():
    """Receives new image metadata from Node-RED."""
    data = request.get_json(force=True)
    filename = data.get("filename")
    meta = data.get("meta", {})
    chat_id = meta.get("chatId")
    timestamp = meta.get("timestamp", time.time())

    print(f"📥 Received new file: {filename}")

    try:
        # --- 1️⃣ Load image
        img = Image.open(filename).convert("RGB")
        img = preprocess(img).unsqueeze(0)

        # --- 2️⃣ Run inference
        with torch.no_grad():
            outputs = model(img)
            probs = F.softmax(outputs, dim=1)
            conf, preds = torch.max(probs, 1)

        pred_class = class_names[preds.item()]
        confidence = conf.item()

        # --- 3️⃣ Build result JSON
        result = {
            "filename": filename,
            "prediction": pred_class,
            "confidence": round(confidence, 4),
            "chatId": chat_id,
            "timestamp": timestamp,
            "status": "ok"
        }

        print(f"✅ Prediction: {pred_class} ({confidence:.3f})")

        # --- 4️⃣ Send to Node-RED
        try:
            r = requests.post(NODE_RED_URL, json=result, timeout=5)
            print(f"📤 Sent result to Node-RED: {r.status_code}")
        except Exception as e:
            print(f"⚠️ Could not send to Node-RED: {e}")

        return jsonify(result), 200

    except Exception as e:
        print(f"⚠️ Error on {filename}: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
    app.run(port=5001)
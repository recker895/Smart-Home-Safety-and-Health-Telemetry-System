# Smart Home Safety & Health Telemetry System

A production-ready, contactless health and safety monitoring system using **WiFi Channel State Information (CSI)**. The system is designed to run entirely locally without cameras or wearable devices to protect user privacy.

📡 **Key Features:**
- Contactless human respiration rate estimation (breaths per minute).
- Passive room occupancy/presence detection.
- Fast fall detection with emergency OS, Email, and Webhook alerts.
- High-fidelity live telemetry visualization using responsive SVG components.
- Auto-training ML pipeline operating out-of-the-box in **Simulation Mode** or with hardware.

---

## 🏗️ 5-Layer System Architecture

```mermaid
graph TD
    subgraph Layer 1: Transmitter
        TX[Laptop WiFi Transmitter] -->|UDP / Ping| AP[RF Wave Propagation]
    end
    subgraph Layer 2: Receiver
        AP -->|WiFi Signals| ESP[ESP32-S3 Promiscuous RX]
        ESP -->|921600 Baud UART| SR[Python Serial Reader]
    end
    subgraph Layer 3: Digital Signal Processing
        SR --> HE[Hampel Outlier Filter]
        HE --> PC[Phase Calibration]
        PC --> BW[Butterworth Bandpass]
        BW --> SG[Savitzky-Golay Smoothing]
    end
    subgraph Layer 4: AI & Backend Analytics
        SG --> ML[Inference Engine]
        ML --> DB[(SQLite Database)]
        ML --> WS[WebSocket Server]
    end
    subgraph Layer 5: Visual Dashboard
        WS --> R[Vite + React Dashboard]
        DB --> R
    end
```

---

## 📂 Project Directory Structure

```
├── firmware/         # ESP-IDF C codebase for the ESP32-S3 receiver node
├── backend/          # FastAPI Python server, pipeline & database layers
├── ml/               # Scikit-learn AI models, training & inference code
├── frontend/         # Vite + React + TypeScript + Tailwind CSS dashboard
├── scripts/          # WiFi packet transmitter beacon script
├── docker/           # Production Dockerfiles
├── tests/            # Pytest test suite (DSP, ML, APIs)
├── docker-compose.yml
└── README.md
```

---

## 🚀 Quick Start Guide (Simulation Mode)

To run the entire system out-of-the-box without hardware:

### Method A: Docker Compose (Recommended)
1. Ensure Docker & Docker Compose are installed.
2. From the project root directory, run:
   ```bash
   docker-compose up --build
   ```
3. Open your browser and navigate to:
   - Dashboard: [http://localhost](http://localhost)
   - Swagger API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### Method B: Manual Local Setup

#### 1. Start FastAPI Backend
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment, then install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -r ../ml/requirements.txt
   ```
3. Run the server:
   ```bash
   python app/main.py
   ```
   *(Note: The server will detect that machine learning models are missing, automatically trigger training on synthetic data, and boot up on port `8000`.)*

#### 2. Start React Dashboard
1. Navigate to the frontend directory:
   ```bash
   cd ../frontend
   ```
2. Install Node packages:
   ```bash
   npm install
   ```
3. Run the Vite development server:
   ```bash
   npm run dev
   ```
4. Open [http://localhost:3000](http://localhost:3000) in your browser.
5. Log in using default credentials:
   - **Username:** `admin`
   - **Password:** `admin123`

---

## 🔌 Hardware Setup (ESP32-S3)

If you connect an ESP32-S3 receiver:

1. **Flash Firmware:**
   - Navigate to the `firmware/` directory.
   - Configure ESP-IDF tools, select target ESP32-S3, and compile:
     ```bash
     idf.py set-target esp32s3
     idf.py build
     idf.py -p COM3 flash monitor
     ```
2. **Setup Laptop Transmitter:**
   - Install dependencies for the transmitter:
     ```bash
     pip install scapy
     ```
   - Connect the laptop to the same Wi-Fi channel or the Access Point hosted by the receiver, then run:
     ```bash
     python scripts/transmitter.py --ip <ESP_IP_ADDRESS> --rate 10.0
     ```
3. **Configure Settings:**
   - In the dashboard, navigate to **Device Settings**.
   - Turn off **Simulation Mode**.
   - Input the target **Serial Port** (e.g. `COM3` or `/dev/ttyUSB0`) and set the baud rate to `921600`.
   - Click **Save Parameters**. The background worker will automatically reconnect.

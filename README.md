# Fridge-Tracker: YOLOv8 Inventory Monitor

A proof-of-concept computer vision application running on a Raspberry Pi 4. It utilizes a USB webcam and the YOLOv8 nano model to track food items being put into or taken out of a refrigerator.

The capture sequence is hardware-triggered by a simulated magnetic door sensor, capturing "Before" and "After" states to determine inventory changes.

## Hardware Requirements

- **Raspberry Pi 4 Model B** (Running Raspberry Pi OS 64-bit)
- **USB Webcam** (Set to capture at 6fps)
- **Jumper wire or magnetic reed switch** (To simulate the door sensor)

## Hardware Setup (Door Sensor)

This project uses the `gpiozero` library to detect state changes.

[Image of Raspberry Pi 4 GPIO pinout]

1. Identify **GPIO 14** and any **Ground (GND)** pin on the Raspberry Pi.
2. **Door Closed:** Connect GPIO 14 to GND.
3. **Door Opened:** Disconnect the wire.

## Installation

**1. Install System Dependencies**
OpenCV requires a few system-level libraries to render and process video on the Raspberry Pi. Run this first:

```bash
sudo apt update
sudo apt install libgl1-mesa-glx -y
```

**2. Create Virtual Environment**
It is crucial to isolate the dependencies for this project:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3. Install Python Libraries**
Install all required packages using the generated `requirements.txt`:

```bash
pip install -r requirements.txt
```

## Usage

Run the main application script:

```bash
python main.py
```

The script will wait for the door sensor to trigger the capture sequence.

## How It Works

1. **Initialization**: The script loads the YOLOv8n model and initializes the GPIO pin.
2. **Wait for Open**: The program pauses until the magnetic switch is released (Door Open).
3. **Capture "Before"**: A frame is captured immediately.
4. **Wait for Close**: The program waits for the switch to be pressed again (Door Closed).
5. **Capture "After"**: After a 5-second delay (allowing the user to place items), a second frame is captured.
6. **Comparison**: The script compares the sets of detected objects from both frames to determine what was added, removed, or unchanged.

## Model Details

- **Model**: YOLOv8n (Nano)
- **Inference Size**: 320x320 (Optimized for Raspberry Pi CPU)
- **FPS**: Capped at 6 for performance.

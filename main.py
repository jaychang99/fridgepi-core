import cv2
import time
from ultralytics import YOLO
from gpiozero import Button

# 1. Initialize YOLOv8 nano model
# It will automatically download yolov8n.pt on the first run
model = YOLO('yolov8n.pt')

# 2. Simulate magnetic door sensor on GPIO 14
# Pull-up is enabled by default. 
# Wire connected to GND = Pressed (Door Closed)
# Wire disconnected = Released (Door Open)
door_sensor = Button(14)

def get_detected_items(frame):
    # Run YOLO inference
    # Note: imgsz=320 reduces resolution to help the Pi CPU process faster
    results = model(frame, imgsz=320, verbose=False)
    items = set()
    for r in results:
        for c in r.boxes.cls:
            items.add(model.names[int(c)]) # e.g., 'apple', 'bottle'
    return items

def main():
    # 3. Initialize Webcam
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FPS, 6) # Request 6 FPS from the camera

    print("System initialized. Waiting for the door to open (disconnect wire)...")

    while True:
        # Wait until the wire is removed from GND (Door Opens)
        door_sensor.wait_for_release()
        print("\n[EVENT] Door opened! Capturing 'Before' state...")
        
        # Give camera sensor a moment to adjust to the fridge light
        time.sleep(0.5)
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame.")
            continue

        items_before = get_detected_items(frame)
        print(f"Items inside BEFORE: {items_before}")

        # Wait until the wire is connected to GND again (Door Closes)
        door_sensor.wait_for_press()
        print("[EVENT] Door closed. Waiting 5 seconds before final capture...")
        time.sleep(5)

        ret, frame = cap.read()
        if not ret:
            continue

        items_after = get_detected_items(frame)
        print(f"Items inside AFTER: {items_after}")

        # 4. Compare States
        all_items = items_before.union(items_after)
        
        if not all_items:
            print("결과: 그냥 확인만 한 것 (Just checked - empty before and after)")
        else:
            for item in all_items:
                A = item in items_before  # Before state
                B = item in items_after   # After state

                if not A and B:
                    print(f"결과: {item} - 넣은 것 (Put in)")
                elif A and not B:
                    print(f"결과: {item} - 뺀 것 (Taken out)")
                elif A and B:
                    print(f"결과: {item} - 그대로/교체 (Unchanged/Swapped)")

        print("-" * 40)
        print("Transaction complete. Waiting for next door open...")

if __name__ == '__main__':
    main()
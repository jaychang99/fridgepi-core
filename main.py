import cv2
import time
from ultralytics import YOLO
import sys
try:
    if sys.platform != "linux":
        raise ImportError("Force mock on non-Linux")
    from gpiozero import Button
except ImportError:
    print("[WARNING] Not on Pi or gpiozero not found. Using mock Button.")
    class Button:
        def __init__(self, pin):
            self.pin = pin
            
        def wait_for_release(self):
            input("\n[MOCK SENSOR] Press ENTER to simulate door OPEN...")
            
        def wait_for_press(self):
            input("\n[MOCK SENSOR] Press ENTER to simulate door CLOSE...")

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

def mac_live_preview_wait(event_type, cap, model):
    target_key = ord('o') if event_type == "open" else ord('c')
    prompt = "'o' to OPEN door" if event_type == "open" else "'c' to CLOSE door"
    print(f"\n[MAC LIVE] Press {prompt} in the video window (or 'q' to quit).")
    while True:
        ret, frame = cap.read()
        if ret:
            res = model(frame, imgsz=320, verbose=False)
            cv2.imshow('FridgePi (Mac Live)', res[0].plot())
        key = cv2.waitKey(1) & 0xFF
        if key == target_key:
            break
        elif key == ord('q'):
            sys.exit(0)

def mac_live_preview_sleep(duration, cap, model):
    start = time.time()
    while time.time() - start < duration:
        ret, frame = cap.read()
        if ret:
            res = model(frame, imgsz=320, verbose=False)
            cv2.imshow('FridgePi (Mac Live)', res[0].plot())
        cv2.waitKey(1)

def main():
    # 3. Initialize Webcam
    cap = cv2.VideoCapture(0)
    
    if sys.platform != "darwin":
        cap.set(cv2.CAP_PROP_FPS, 6) # Request 6 FPS from the camera
    
    if not cap.isOpened():
        print("[ERROR] Cannot open webcam. Check macOS Privacy Settings > Camera, or try VideoCapture(1).")
        sys.exit(1)
        
    # Grab a few dummy frames to "wake up" the camera (critical for Mac webcams)
    for _ in range(5):
        cap.read()

    print("System initialized. Waiting for the door to open (disconnect wire)...")

    while True:
        # Wait until the wire is removed from GND (Door Opens)
        if sys.platform == "darwin":
            mac_live_preview_wait("open", cap, model)
        else:
            door_sensor.wait_for_release()
            
        print("\n[EVENT] Door opened! Capturing 'Before' state...")
        
        # Give camera sensor a moment to adjust to the fridge light
        if sys.platform == "darwin":
            mac_live_preview_sleep(0.5, cap, model)
        else:
            time.sleep(0.5)

        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame. (Hint: Please check Mac System Settings > Privacy > Camera)")
            continue

        items_before = get_detected_items(frame)
        print(f"Items inside BEFORE: {items_before}")

        # Wait until the wire is connected to GND again (Door Closes)
        if sys.platform == "darwin":
            mac_live_preview_wait("close", cap, model)
        else:
            door_sensor.wait_for_press()
            
        print("[EVENT] Door closed. Waiting 5 seconds before final capture...")
        if sys.platform == "darwin":
            mac_live_preview_sleep(5, cap, model)
        else:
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
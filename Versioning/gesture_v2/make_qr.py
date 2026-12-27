"""Make qr_codes.png. Usage: python3 make_qr.py [wifi_password] [pin]"""
import re, sys
from urllib.parse import quote
import cv2
import numpy as np

password = sys.argv[1] if len(sys.argv) > 1 else "ESPSmartHome"
pin = sys.argv[2] if len(sys.argv) > 2 else "2468"
safe = re.sub(r'([\\;,:"])', r"\\\1", password)
codes = [("1. Join Wi-Fi", f"WIFI:T:WPA;S:GestureGrid;P:{safe};;"),
         ("2. Open controls", f"http://192.168.4.1/#pin={quote(pin)}")]

page = np.full((500, 900), 255, np.uint8)
for i, (label, data) in enumerate(codes):
    qr = cv2.QRCodeEncoder_create().encode(data)
    qr = cv2.copyMakeBorder(qr, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=255)
    page[70:470, 25 + i * 450:425 + i * 450] = cv2.resize(qr, (400, 400), interpolation=cv2.INTER_NEAREST)
    cv2.putText(page, label, (80 + i * 450, 45), cv2.FONT_HERSHEY_DUPLEX, 1, 0, 2, cv2.LINE_AA)
cv2.imwrite("qr_codes.png", page)
for i, (_, data) in enumerate(codes):   # read each code back to check it
    crop = page[70:470, 25 + i * 450:425 + i * 450]
    crop = cv2.copyMakeBorder(crop, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=255)
    read = cv2.QRCodeDetector().detectAndDecode(crop)[0]
    print(i + 1, "OK" if read == data else "check by scanning")
print("Saved qr_codes.png")

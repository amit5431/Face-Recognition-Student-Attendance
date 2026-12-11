
import cv2
import face_recognition
import os
import pickle

IMAGE_PATH = "static/Files/Images"
ENCODE_FILE = "EncodeFile.p"

encodeList = []
studentIds = []

print("Starting Face Encoding...")

if not os.path.exists(IMAGE_PATH):
    print("Images folder not found!")
    exit()

imageFiles = os.listdir(IMAGE_PATH)

for file in imageFiles:

    imagePath = os.path.join(IMAGE_PATH, file)

    # Only process image files
    if not file.lower().endswith((".jpg", ".jpeg", ".png")):
        continue

    studentId = os.path.splitext(file)[0]

    print("Processing:", studentId)

    img = cv2.imread(imagePath)

    if img is None:
        print("Could not read image:", file)
        continue

    # Convert BGR to RGB
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # Generate face encoding
    faceLocations = face_recognition.face_locations(imgRGB)

    if len(faceLocations) == 0:
        print("No face detected:", file)
        continue

    if len(faceLocations) > 1:
        print("Multiple faces detected:", file)
        continue

    encodings = face_recognition.face_encodings(
        imgRGB, faceLocations
    )

    if len(encodings) > 0:
        encodeList.append(encodings[0])
        studentIds.append(studentId)
        print("Encoding successful:", studentId)

# Save encodings and IDs
if len(encodeList) > 0:
    with open(ENCODE_FILE, "wb") as file:
        pickle.dump((encodeList, studentIds), file)

    print("\nEncoding completed successfully!")
    print("Total students encoded:", len(studentIds))
    print("Student IDs:", studentIds)
else:
    print("\nNo valid face encodings generated.")

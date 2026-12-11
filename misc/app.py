import cv2
import os
import pickle
import sqlite3
import face_recognition
import numpy as np
import cvzone
from datetime import datetime

# --------------------------------------------------
# SQLITE CONFIGURATION
# --------------------------------------------------
DB_PATH = os.path.join("database", "attendance.db")
STUDENT_IMAGE_DIR = os.path.join("static", "Files", "Images")


def get_student(student_id):
    """Fetch one student record from the local SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute(
            "SELECT * FROM Students WHERE id = ?",
            (str(student_id),)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def mark_attendance(student_id, student_info):
    """
    Mark attendance if the student has not been marked in the last
    30 seconds. Returns (updated_student_info, marked_now).
    """
    now = datetime.now()
    now_text = now.strftime("%Y-%m-%d %H:%M:%S")

    last_time_text = student_info.get("last_attendance_time")
    elapsed = None

    if last_time_text:
        try:
            last_time = datetime.strptime(last_time_text, "%Y-%m-%d %H:%M:%S")
            elapsed = (now - last_time).total_seconds()
        except (TypeError, ValueError):
            # Treat a missing/invalid timestamp as eligible for attendance.
            elapsed = None

    if elapsed is not None and elapsed <= 30:
        return student_info, False

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("BEGIN")

        conn.execute(
            """
            UPDATE Students
            SET total_attendance = COALESCE(total_attendance, 0) + 1,
                last_attendance_time = ?
            WHERE id = ?
            """,
            (now_text, str(student_id))
        )

        conn.execute(
            """
            INSERT INTO Attendance (student_id, attendance_date, attendance_time)
            VALUES (?, ?, ?)
            """,
            (
                str(student_id),
                now.strftime("%Y-%m-%d"),
                now.strftime("%H:%M:%S")
            )
        )

        conn.commit()

        updated = conn.execute(
            "SELECT * FROM Students WHERE id = ?",
            (str(student_id),)
        ).fetchone()

        if updated is None:
            return None, False

        return dict(updated), True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# Check required local files before starting the camera.
if not os.path.isfile(DB_PATH):
    raise FileNotFoundError(
        f"Database not found: {DB_PATH}. Run create_database.py first."
    )

if not os.path.isdir(STUDENT_IMAGE_DIR):
    raise FileNotFoundError(
        f"Student images folder not found: {STUDENT_IMAGE_DIR}"
    )

# --------------------------------------------------
# CAMERA CONFIGURATION
# --------------------------------------------------
capture = cv2.VideoCapture(0)
capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not capture.isOpened():
    raise RuntimeError(
        "Could not open webcam. Check that your camera is connected "
        "and not being used by another app."
    )

# --------------------------------------------------
# LOAD BACKGROUND AND MODE IMAGES
# --------------------------------------------------
imgBackground = cv2.imread("static/Files/Resources/background.png")

if imgBackground is None:
    capture.release()
    raise FileNotFoundError(
        "Could not find static/Files/Resources/background.png. "
        "Run this script from the project root folder."
    )

folderModePath = "static/Files/Resources/Modes/"
if not os.path.isdir(folderModePath):
    capture.release()
    raise FileNotFoundError(f"Modes folder not found: {folderModePath}")

modePathList = sorted(os.listdir(folderModePath))
imgModeList = []

for path in modePathList:
    mode_image = cv2.imread(os.path.join(folderModePath, path))
    if mode_image is not None:
        imgModeList.append(mode_image)

if len(imgModeList) < 5:
    capture.release()
    raise ValueError(
        "The Modes folder must contain at least 5 readable mode images "
        "(the original code uses indexes 0 through 4)."
    )

# --------------------------------------------------
# LOAD KNOWN FACE ENCODINGS
# --------------------------------------------------
with open("EncodeFile.p", "rb") as file:
    encodeListKnownWithIds = pickle.load(file)

encodedFaceKnown, studentIds = encodeListKnownWithIds
print(f"Loaded {len(studentIds)} registered face encodings.")
print("SQLite database ready:", DB_PATH)
print("Starting face attendance camera. Press Q to quit.")

# --------------------------------------------------
# INITIAL VARIABLES
# --------------------------------------------------
modeType = 0
student_id = -1
imgStudent = None
studentInfo = None
counter = 0
last_processed_student_id = None

# --------------------------------------------------
# MAIN CAMERA LOOP
# --------------------------------------------------
try:
    while True:
        success, img = capture.read()

        if not success:
            print("Could not read a frame from the webcam.")
            break

        imgSmall = cv2.resize(img, (0, 0), fx=0.25, fy=0.25)
        imgSmall = cv2.cvtColor(imgSmall, cv2.COLOR_BGR2RGB)

        faceCurrentFrame = face_recognition.face_locations(imgSmall)
        encodeCurrentFrame = face_recognition.face_encodings(
            imgSmall, faceCurrentFrame
        )

        # Place webcam image and current mode image on the background.
        imgBackground[162:162 + 480, 55:55 + 640] = img
        imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]

        if faceCurrentFrame:
            for encodeFace, faceLocation in zip(
                encodeCurrentFrame, faceCurrentFrame
            ):
                if len(encodedFaceKnown) == 0:
                    cvzone.putTextRect(
                        imgBackground, "No Registered Faces",
                        (65, 200), thickness=2
                    )
                    continue

                matches = face_recognition.compare_faces(
                    encodedFaceKnown, encodeFace
                )
                faceDistance = face_recognition.face_distance(
                    encodedFaceKnown, encodeFace
                )
                matchIndex = int(np.argmin(faceDistance))

                y1, x2, y2, x1 = faceLocation
                y1, x2, y2, x1 = y1 * 4, x2 * 4, y2 * 4, x1 * 4

                bbox = (55 + x1, 162 + y1, x2 - x1, y2 - y1)
                imgBackground = cvzone.cornerRect(imgBackground, bbox, rt=0)

                if matches[matchIndex]:
                    student_id = str(studentIds[matchIndex])

                    if counter == 0:
                        cvzone.putTextRect(
                            imgBackground,
                            "Face Detected",
                            (65, 200),
                            thickness=2,
                        )
                        counter = 1
                        modeType = 1
                else:
                    cvzone.putTextRect(
                        imgBackground,
                        "Face Not Found",
                        (65, 200),
                        thickness=2,
                    )
                    modeType = 4
                    counter = 0
                    imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]

            # --------------------------------------------------
            # FETCH STUDENT DETAILS AND UPDATE ATTENDANCE
            # --------------------------------------------------
            if counter != 0:
                if counter == 1:
                    # Do not reprocess the same continuously visible face.
                    if student_id == last_processed_student_id:
                        counter = 0
                        continue

                    studentInfo = get_student(student_id)

                    if studentInfo is None:
                        print(
                            f"Student record not found in SQLite database: "
                            f"{student_id}"
                        )
                        counter = 0
                        modeType = 0
                        continue

                    # Load the student's photo from the local project folder.
                    student_image_path = os.path.join(
                        STUDENT_IMAGE_DIR, f"{student_id}.jpg"
                    )

                    if not os.path.isfile(student_image_path):
                        print(
                            f"Student image not found: {student_image_path}"
                        )
                        counter = 0
                        modeType = 0
                        studentInfo = None
                        continue

                    imgStudent = cv2.imread(student_image_path)

                    if imgStudent is None:
                        print(
                            f"Could not read student image: {student_image_path}"
                        )
                        counter = 0
                        modeType = 0
                        studentInfo = None
                        continue

                    studentInfo, marked_now = mark_attendance(
                        student_id, studentInfo
                    )
                    last_processed_student_id = student_id

                    if studentInfo is None:
                        print(f"Could not update student record: {student_id}")
                        counter = 0
                        modeType = 0
                        continue

                    if not marked_now:
                        print(
                            f"Attendance already marked recently for "
                            f"student {student_id}."
                        )
                        modeType = 3
                        counter = 0
                        imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]

                # --------------------------------------------------
                # DISPLAY STUDENT INFORMATION
                # --------------------------------------------------
                if counter != 0 and modeType != 3:
                    if 10 < counter <= 20:
                        modeType = 2

                    imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]

                    if counter <= 10 and studentInfo is not None:
                        cv2.putText(
                            imgBackground,
                            str(studentInfo.get("total_attendance", 0)),
                            (861, 125),
                            cv2.FONT_HERSHEY_COMPLEX,
                            1,
                            (255, 255, 255),
                            1,
                        )
                        cv2.putText(
                            imgBackground,
                            str(studentInfo.get("major", "")),
                            (1006, 550),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.5,
                            (255, 255, 255),
                            1,
                        )
                        cv2.putText(
                            imgBackground,
                            str(student_id),
                            (1006, 493),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.5,
                            (255, 255, 255),
                            1,
                        )
                        cv2.putText(
                            imgBackground,
                            str(studentInfo.get("standing", "")),
                            (910, 625),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.6,
                            (100, 100, 100),
                            1,
                        )
                        cv2.putText(
                            imgBackground,
                            str(studentInfo.get("year", "")),
                            (1025, 625),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.6,
                            (100, 100, 100),
                            1,
                        )
                        cv2.putText(
                            imgBackground,
                            str(studentInfo.get("starting_year", "")),
                            (1125, 625),
                            cv2.FONT_HERSHEY_COMPLEX,
                            0.6,
                            (100, 100, 100),
                            1,
                        )

                        name = str(studentInfo.get("name", ""))
                        (w, h), _ = cv2.getTextSize(
                            name, cv2.FONT_HERSHEY_COMPLEX, 1, 1
                        )
                        offset = (414 - w) // 2
                        cv2.putText(
                            imgBackground,
                            name,
                            (808 + offset, 445),
                            cv2.FONT_HERSHEY_COMPLEX,
                            1,
                            (50, 50, 50),
                            1,
                        )

                        imgStudentResize = cv2.resize(imgStudent, (216, 216))
                        imgBackground[175:175 + 216, 909:909 + 216] = imgStudentResize

                    counter += 1

                    if counter >= 20:
                        counter = 0
                        modeType = 0
                        studentInfo = None
                        imgStudent = None
                        imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]

        else:
            modeType = 0
            counter = 0
            last_processed_student_id = None

        cv2.imshow("Face Attendance", imgBackground)

        # Quit with Q or by clicking the window close (X) button.
        key = cv2.waitKey(1) & 0xFF
        try:
            window_closed = cv2.getWindowProperty(
                "Face Attendance", cv2.WND_PROP_VISIBLE
            ) < 1
        except cv2.error:
            window_closed = True

        if key == ord("q") or window_closed:
            break

finally:
    capture.release()
    cv2.destroyAllWindows()
    print("Face Recognition Attendance System stopped.")

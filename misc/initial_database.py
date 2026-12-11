import firebase_admin
from firebase_admin import credentials
from firebase_admin import db

cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(
    cred,
    {
        "databaseURL": "https://face-recognition-system-16045-default-rtdb.firebaseio.com",
        # database URL 155022
    },
)

ref = db.reference(
    "Students"
)  # reference path to our database... will create student directory in the database

data = {
    "155021": {  # id of student which is a key
        "id": "155021",
        "name": "Amit Kumar Prajapati",
        "password": "004223Amit",
        "dob": "2005-07-01",
        "address": "Jankipuram, Lucknow",
        "phone": "2348657951",
        "email": "amitkp2628@gmail.com",
        "major": "Data Science",
        "starting_year": 2020,
        "standing": "G",
        "total_attendance": 4,
        "year": 2,
        "last_attendance_time": "2023-02-21 12:33:10",
        "content": "This section aims to offer essential guidance for students to successfully complete the course. It will be regularly updated \
                to ensure its relevance and usefulness. Stay tuned for valuable \
                insights and tips that will help you excel in your studies.",
    },
    "155022":{
        "id": "155022",
        "name": "Amretesh Mishra",
        "password": "004224Amretesh",
        "dob": "2005-07-02",
        "address": "Jankipuram, Lucknow",
        "phone": "2348657952",
        "email": "amreteshmishra@gmail.com",
        "major": "Data Science",
        "starting_year": 2020,
        "standing": "G",
        "total_attendance": 5,
        "year": 2,
        "last_attendance_time": "2023-02-21 12:33:10",
        "content": "This section aims to offer essential guidance for students to successfully complete the course. It will be regularly updated \
                to ensure its relevance and usefulness. Stay tuned for valuable \
                insights and tips that will help you excel in your studies.",
    },
    "155014":{
        "id": "155014",
        "name": "Akshay Pratap Singh",
        "password": "004225Akshay",
        "dob": "2005-07-04",
        "address": "Jankipuram, Lucknow",
        "phone": "2348657954",
        "email": "akshaypratapai@gmail.com",
        "major": "Data Science",
        "starting_year": 1940,
        "standing": "G",
        "total_attendance": 10,
        "year": 2,
        "last_attendance_time": "2023-02-21 12:33:10",
        "content": "This section aims to offer essential guidance for students to successfully complete the course. It will be regularly updated \
                to ensure its relevance and usefulness. Stay tuned for valuable \
                insights and tips that will help you excel in your studies.",
    }
}


for key, value in data.items():
    ref.child(key).set(value)

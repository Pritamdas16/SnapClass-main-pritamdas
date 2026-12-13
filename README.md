# SnapClass — AI-Powered Attendance

SnapClass takes class attendance in seconds. A teacher uploads (or captures) a photo of the classroom, the app recognises every enrolled student by face, and one click saves the attendance. Students can also be marked present by **voice**. Students log in with their **face** — no password to remember.

Built with **Python, Streamlit, Supabase (PostgreSQL), dlib and Resemblyzer**.

**Author:** Pritam Das

---

## Table of contents

1. [Features](#features)
2. [Tech stack](#tech-stack)
3. [Project structure](#project-structure)
4. [How the backend works](#how-the-backend-works)
5. [Database schema](#database-schema)
6. [Face recognition pipeline](#face-recognition-pipeline)
7. [Voice recognition pipeline](#voice-recognition-pipeline)
8. [Security and privacy](#security-and-privacy)
9. [Getting started](#getting-started)
10. [Deployment](#deployment)
11. [Troubleshooting](#troubleshooting)
12. [Roadmap](#roadmap)

---

## Features

**For teachers**
- Register / log in with username and password (passwords are hashed with bcrypt).
- Create subjects (code, name, section) and see enrolled students, classes held and more on each subject card.
- Share a subject with a **join link and QR code**.
- **Take AI attendance:** add classroom photos (camera or upload), run face analysis, review the result, confirm and save.
- **Voice attendance:** record the class saying "I am present" and the AI recognises who spoke.
- **Attendance records:** one row per class with the present / total count.

**For students**
- **Face ID login.** A new face is registered on the spot (name + photo, optional voice enrollment).
- Enroll in a subject with a subject code, or by opening the teacher's link / QR code.
- See enrolled subjects with total classes and classes attended.
- Unenroll from a subject at any time.

---

## Tech stack

| Layer | Technology |
|---|---|
| UI and app server | [Streamlit](https://streamlit.io) |
| Database | [Supabase](https://supabase.com) (PostgreSQL) through `supabase-py` |
| Face detection and embeddings | `dlib` + `face_recognition_models` |
| Face identification | `scikit-learn` (SVC classifier) + distance check |
| Voice embeddings | [Resemblyzer](https://github.com/resemble-ai/Resemblyzer) (PyTorch) + `librosa` |
| Password hashing | `bcrypt` |
| QR codes | `segno` |
| Images and data | `Pillow`, `NumPy`, `pandas` |

---

## Project structure

```text
SnapClass/
├── app.py                      # Entry point: page config, join-link handling, screen router
├── requirements.txt
├── assets/                     # Logos
├── .streamlit/
│   ├── config.toml             # Theme
│   └── secrets.toml            # Supabase credentials (NOT committed)
└── src/
    ├── screens/                # One file per page
    │   ├── home_screen.py          # Student / Teacher portal chooser
    │   ├── teacher_screen.py       # Teacher register + login
    │   ├── teacher_dashboard.py    # Take Attendance, Manage Subjects, Attendance Records
    │   ├── student_screen.py       # Face ID login + registration
    │   └── student_dashboard.py    # Enrolled subjects, enroll, voice enrollment
    ├── components/             # Reusable UI pieces and pop-up dialogs
    │   ├── header.py, footer.py, logo.py, subject_card.py
    │   ├── dialog_create_subject.py     # Teacher: create a subject
    │   ├── dialog_share_subject.py      # Teacher: join link + QR code
    │   ├── dialog_add_photo.py          # Teacher: camera / upload photos
    │   ├── dialog_voice_attendance.py   # Teacher: voice attendance + review
    │   ├── dialog_attendance_report.py  # Teacher: review table, confirm and save
    │   ├── dialog_enroll.py             # Student: enroll with a code
    │   └── dialog_auto_enroll.py        # Student: "Quick Enrollment" from a link / QR
    ├── database/
    │   ├── config.py           # Supabase client (cached, credentials from st.secrets)
    │   └── db.py               # Every database query lives here
    ├── pipelines/              # The AI code
    │   ├── face_pipeline.py        # Detect, embed, train classifier, predict
    │   ├── voice_pipeline.py       # Voice embeddings, speaker identification
    │   └── check_voice.py          # Diagnostic: checks the voice packages work
    └── ui/
        └── base_layout.py      # Shared CSS
```

The code is split in three clear layers:

- **Screens and components** only draw the UI and call functions.
- **`database/db.py`** is the only place that talks to Supabase.
- **`pipelines/`** is the only place that does face / voice AI.

---

## How the backend works

SnapClass has no separate API server. Streamlit runs the Python code on the server, and that code talks to Supabase directly. The browser only receives the rendered UI, so credentials and AI models never reach the user's device.

```mermaid
flowchart LR
    B[Browser] <--> S[Streamlit app<br/>screens and components]
    S --> D[database/db.py]
    S --> F[pipelines/face_pipeline.py]
    S --> V[pipelines/voice_pipeline.py]
    D <--> P[(Supabase<br/>PostgreSQL)]
    F --> D
```

### 1. App start and routing (`app.py`)
- `st.session_state['login_type']` decides the page: `None` → home, `'teacher'` → teacher pages, `'student'` → student pages.
- If the URL contains `?join-code=CODE` (a shared link or QR code), the code is saved in the session and the user is sent straight to the student page.

### 2. Database access (`database/config.py`, `database/db.py`)
- `config.py` builds one Supabase client, cached with `st.cache_resource`. The URL and key are read from `st.secrets`.
- `db.py` exposes plain functions such as `create_teacher`, `teacher_login`, `get_all_students`, `create_subject`, `enroll_student_to_subject`, `get_subject_students`, `create_attendance`, `get_teacher_attendance`.

### 3. Teacher authentication
1. **Register:** the app checks the username is free, hashes the password with `bcrypt` (random salt) and stores only the hash.
2. **Login:** the stored hash is fetched by username and compared with `bcrypt.checkpw`.
3. On success the teacher row is kept in `st.session_state['teacher_data']`; **Logout** clears it.

### 4. Student authentication (Face ID)
1. The student takes a photo with `st.camera_input`.
2. `predict_attendance()` finds the face and identifies the student (see [Face recognition pipeline](#face-recognition-pipeline)).
3. A recognised face logs the student in. An unknown face opens **Register new Profile**: the 128-number face embedding is saved, the classifier is retrained, and the student is logged in.

### 5. Subjects and enrollment
- A teacher creates a subject with a unique **subject code**.
- A student joins by typing the code, or by opening `https://<app>/?join-code=CODE` (also encoded in the QR code). After the face login a **Quick Enrollment** dialog asks for confirmation.
- Enrollment is a row in `subject_students` (`subject_id`, `student_id`). Unenrolling deletes that row.

### 6. Taking attendance

```mermaid
sequenceDiagram
    participant T as Teacher
    participant UI as Streamlit
    participant AI as face / voice pipeline
    participant DB as Supabase
    T->>UI: Select subject, add photos
    T->>UI: Run Face Analysis
    UI->>DB: get_subject_students(subject)
    loop every photo
        UI->>AI: predict_attendance(photo)
        AI-->>UI: recognised student ids
    end
    UI-->>T: Review table (Name, ID, Source, Present / Absent)
    T->>UI: Confirm and Save
    UI->>DB: insert one attendance row per enrolled student
```

- Results from all photos are merged. Only students **enrolled in the selected subject** are counted.
- The **Source** column shows where each student was recognised (`Photo 1`, `Photo 2`, `Voice`).
- **Confirm and Save** inserts one row **per enrolled student** (`is_present = true` or `false`) in a single batch, so every row of one class shares the same database timestamp.
- Photos are held in memory only and discarded after saving. They are never written to disk or the database.

### 7. Attendance records
- `get_teacher_attendance()` loads the logs of all the teacher's subjects.
- Rows with the same timestamp (to the second) and subject are grouped into **one class**, shown as `✅ present / total Students`.
- Students see their own **Total** and **Attended** per subject, calculated from their rows in `attendance_logs`.

---

## Database schema

| Table | Purpose | Main columns |
|---|---|---|
| `teachers` | Teacher accounts | `id`, `username` (unique), `name`, `password_hash` |
| `students` | Student profiles | `id`, `name`, `face_embedding` (jsonb), `voice_embedding` (jsonb, optional) |
| `subjects` | Subjects created by teachers | `subject_id`, `subject_code` (unique), `name`, `section`, `teacher_id` |
| `subject_students` | Which student is enrolled in which subject | `subject_id`, `student_id` (unique pair) |
| `attendance_logs` | One row per student per class | `subject_id`, `student_id`, `is_present`, `attended_at` |

```sql
create table if not exists public.teachers (
    id bigint generated always as identity primary key,
    username text unique not null,
    name text not null,
    password_hash text not null,
    created_at timestamptz default now()
);

create table if not exists public.students (
    id bigint generated always as identity primary key,
    name text not null,
    face_embedding jsonb not null,
    voice_embedding jsonb,
    created_at timestamptz default now()
);

create table if not exists public.subjects (
    subject_id bigint generated always as identity primary key,
    subject_code text unique not null,
    name text not null,
    section text not null,
    teacher_id bigint not null,
    created_at timestamptz default now()
);

create table if not exists public.subject_students (
    id bigint generated always as identity primary key,
    subject_id bigint not null,
    student_id bigint not null,
    created_at timestamptz default now(),
    unique (subject_id, student_id)
);

create table if not exists public.attendance_logs (
    id bigint generated always as identity primary key,
    subject_id bigint not null,
    student_id bigint not null,
    is_present boolean default true,
    attended_at timestamptz default now()
);

-- the app connects with the service_role (secret) key
grant usage on schema public to service_role;
grant select, insert, update, delete on all tables in schema public to service_role;
grant usage, select on all sequences in schema public to service_role;
notify pgrst, 'reload schema';
```

---

## Face recognition pipeline

Implemented in `src/pipelines/face_pipeline.py`.

1. **Detect:** `dlib.get_frontal_face_detector()` finds every face in the image.
2. **Align:** a 68-point landmark model locates the eyes, nose and mouth.
3. **Embed:** dlib's ResNet face model turns each face into a **128-number embedding**. The same person gives embeddings that are close together.
4. **Store:** at registration the embedding is saved as JSON in `students.face_embedding`. **No photo is stored.**
5. **Train:** `get_trained_model()` fits a linear `SVC` (balanced class weights) on all students' embeddings. It is cached with `st.cache_resource`, and `train_classifier()` clears the cache whenever a new student registers.
6. **Identify:** for every face in a photo the SVC suggests the most likely student (with only one student, that student is used).
7. **Verify:** the Euclidean distance between the new embedding and that student's stored embedding must be `<= RESEMBLANCE_THRESHOLD` (**0.45**). This step rejects strangers, because a classifier alone always answers with *some* student.

`predict_attendance(image)` returns `(detected_students, all_student_ids, number_of_faces)`, which the screens use for both login and class attendance.

**Tuning:** lower the threshold for stricter matching (fewer false accepts), raise it slightly if real students fail to match. Good light and a front-facing face help the most.

---

## Voice recognition pipeline

Implemented in `src/pipelines/voice_pipeline.py`.

1. **Enrollment:** a student records a short phrase. Resemblyzer's `VoiceEncoder` converts it to a **256-number voice embedding**, stored in `students.voice_embedding`.
2. **Class recording:** the teacher records the class audio with `st.audio_input`.
3. **Split:** `librosa.effects.split(top_db=30)` cuts the recording at silences. Segments shorter than 0.5 s are ignored.
4. **Embed:** each segment gets its own voice embedding.
5. **Match:** the cosine similarity (dot product of normalised embeddings) is compared with the embeddings of the students **enrolled in that subject**. The best match must score `>= 0.65`.
6. The result is merged with the face result in the review table. Voice packages are optional; if they are missing the rest of the app still works.

Run `python -m src.pipelines.check_voice` to test that the voice packages are installed correctly.

---

## Security and privacy

- **Passwords** are never stored; only salted `bcrypt` hashes are.
- **Biometrics:** only mathematical embeddings are stored, not photos or audio recordings.
- **Secrets:** the Supabase secret key lives in `.streamlit/secrets.toml` (local) or the Streamlit Cloud *Secrets* box (deployed). It is listed in `.gitignore` and must never be committed. The key stays on the server and is never sent to the browser.
- The `service_role` key bypasses row level security, so keep all database calls on the server side, as the app does.
- All user input is handled through the Supabase client (parameterised queries), not string-built SQL.

---

## Getting started

### Prerequisites
- Python 3.12
- A free [Supabase](https://supabase.com) project

### 1. Install

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

python -m venv venv
# Windows (PowerShell)
venv\Scripts\Activate.ps1
# macOS / Linux
source venv/bin/activate

python -m pip install -r requirements.txt
```

> `setuptools<70` is pinned on purpose: `face_recognition_models` needs `pkg_resources`.
>
> On Windows the voice packages need `webrtcvad-wheels` (already in `requirements.txt`) so no C++ compiler is required.

### 2. Create the database
Open the Supabase **SQL Editor** and run the SQL from [Database schema](#database-schema).

### 3. Add your credentials
Create `.streamlit/secrets.toml`:

```toml
SUPABASE_URL = "https://<your-project>.supabase.co"
SUPABASE_SECRET_KEY = "<your-secret-key>"   # name must match src/database/config.py
```

Find both in Supabase: **Project Settings → API Keys**.

### 4. Run

```bash
python -m streamlit run app.py
```

Open `http://localhost:8501`. Your browser asks for camera and microphone permission the first time.

---

## Deployment

The app is designed for **Streamlit Community Cloud**.

1. Push the project to GitHub (make sure `.streamlit/secrets.toml` and `venv/` are in `.gitignore`).
2. Go to [share.streamlit.io](https://share.streamlit.io), click **Create app**, and choose the repository, the `main` branch and `app.py`.
3. In **Advanced settings** choose Python 3.12 and paste the contents of `secrets.toml` into **Secrets**.
4. Set a custom **App URL**, for example `snapclass-yourname`.
5. In `src/components/dialog_share_subject.py` set `app_domain` to the deployed address, so join links and QR codes open the live app:

```python
app_domain = "https://snapclass-yourname.streamlit.app"
```

> **Memory note:** the voice packages (`torch`) are large. If the free tier runs out of memory, remove the voice lines from `requirements.txt`. Face login, subjects and face attendance keep working; only voice features are disabled.
>
> Browsers allow the camera and microphone only on `https`, which Streamlit Cloud provides.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'pkg_resources'` | `python -m pip install "setuptools<70"` |
| `permission denied for table ...` | Run the `grant ... to service_role` lines from the schema section |
| `Could not find the '<column>' column` | The table is missing a column. Add it, then run `notify pgrst, 'reload schema';` |
| "Face not recognized" for a registered student | Better light, face the camera, or raise `RESEMBLANCE_THRESHOLD` slightly in `face_pipeline.py` |
| A stranger is accepted | Lower `RESEMBLANCE_THRESHOLD` (for example `0.40`) |
| Voice wave stays flat while speaking | Allow the microphone in the browser and check the input device in your OS sound settings |
| `streamlit.exe` blocked on Windows | Use `python -m streamlit run app.py` |
| Camera does not open on a phone | Use the `https` deployed link; the camera is blocked on plain `http` |

---

## Roadmap

- Teacher view of each student's attendance percentage and CSV export.
- Multiple face samples per student for higher accuracy.
- Liveness check against photo spoofing.
- Edit and delete subjects.
- Email or push notifications for low attendance.

---

Built by **Pritam Das**.

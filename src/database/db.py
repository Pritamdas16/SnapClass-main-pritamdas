from src.database.config import supabase
import bcrypt


def hash_pass(pwd):
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()


def check_pass(pwd, hashed):
    try:
        return bcrypt.checkpw(pwd.encode(), hashed.encode())
    except ValueError:
        # stored value is not a bcrypt hash (e.g. plain text)
        print("[login] stored password is not a valid bcrypt hash")
        return False


def check_teacher_exists(username):
    # returns True when the username is already taken
    response = supabase.table("teachers").select("username").eq("username", username).execute()
    return len(response.data) > 0


def create_teacher(username, password, name):
    hashed = hash_pass(password)
    try:
        data = {"username": username, "password_hash": hashed, "name": name}
        response = supabase.table("teachers").insert(data).execute()
    except Exception:
        # table might use a column called "password" instead
        data = {"username": username, "password": hashed, "name": name}
        response = supabase.table("teachers").insert(data).execute()
    return response.data


def teacher_login(username, password):
    response = supabase.table("teachers").select("*").eq("username", username).execute()

    if not response.data:
        print(f"[login] no teacher found with username: {username!r}")
        return None

    teacher = response.data[0]
    stored = teacher.get("password_hash") or teacher.get("password")

    if stored and check_pass(password, stored):
        return teacher

    print("[login] username found, but password does not match")
    return None


# ---------------- students ----------------

def create_student(new_name, face_embedding=None, voice_embedding=None):
    data = {
        "name": new_name,
        "face_embedding": face_embedding,
        "voice_embedding": voice_embedding,
    }
    response = supabase.table("students").insert(data).execute()
    return response.data


def get_all_students():
    response = supabase.table("students").select("*").execute()
    return response.data


def update_student_voice(student, voice_embedding):
    col = "student_id" if "student_id" in student else "id"
    response = (
        supabase.table("students")
        .update({"voice_embedding": voice_embedding})
        .eq(col, student[col])
        .execute()
    )
    return response.data


# ---------------- subjects ----------------

def create_subject(subject_code, name, section, teacher_id):
    existing = (
        supabase.table("subjects").select("subject_code")
        .eq("subject_code", subject_code).execute().data
    )
    if existing:
        raise ValueError("duplicate subject code")

    data = {
        "subject_code": subject_code,
        "name": name,
        "section": section,
        "teacher_id": teacher_id,
    }
    response = supabase.table("subjects").insert(data).execute()
    return response.data


def get_teacher_subjects(teacher_id):
    query = supabase.table("subjects").select("*").eq("teacher_id", teacher_id)

    try:
        response = query.order("created_at", desc=True).execute()
    except Exception:
        # table has no created_at column
        response = query.execute()

    subjects = response.data or []

    for sub in subjects:
        # works with an 'id' or a 'subject_id' primary key column
        sub['id'] = sub.get('id', sub.get('subject_id'))
        sub['total_students'] = 0
        sub['total_classes'] = 0

    if not subjects:
        return subjects

    ids = [s['id'] for s in subjects]

    try:
        enrolled = supabase.table("subject_students").select("subject_id").in_("subject_id", ids).execute().data
        for row in enrolled:
            for sub in subjects:
                if sub['id'] == row['subject_id']:
                    sub['total_students'] += 1

        logs = supabase.table("attendance_logs").select("*").in_("subject_id", ids).execute().data
        class_days = {}
        for row in logs:
            stamp = row.get('attended_at') or row.get('timestamp') or row.get('created_at') or ''
            class_days.setdefault(row['subject_id'], set()).add(str(stamp)[:10])
        for sub in subjects:
            sub['total_classes'] = len(class_days.get(sub['id'], set()))
    except Exception:
        # stats tables not created yet -> keep zeros
        pass

    return subjects


# ---------------- student <-> subject ----------------

def get_subject_by_code(subject_code):
    response = (
        supabase.table("subjects")
        .select("*")
        .ilike("subject_code", subject_code.strip())
        .execute()
    )
    if not response.data:
        return None

    subject = response.data[0]
    subject['id'] = subject.get('id', subject.get('subject_id'))
    return subject


def is_student_enrolled(student_id, subject_id):
    response = (
        supabase.table("subject_students")
        .select("*")
        .eq("subject_id", subject_id)
        .eq("student_id", student_id)
        .execute()
    )
    return len(response.data) > 0


def enroll_student_to_subject(student_id, subject_id):
    data = {"student_id": student_id, "subject_id": subject_id}
    response = supabase.table("subject_students").insert(data).execute()
    return response.data


def unenroll_student_to_subject(student_id, subject_id):
    response = (
        supabase.table("subject_students")
        .delete()
        .eq("student_id", student_id)
        .eq("subject_id", subject_id)
        .execute()
    )
    return response.data


def get_student_subjects(student_id):
    """All subjects this student joined (list of subject dicts)."""
    links = (
        supabase.table("subject_students")
        .select("subject_id")
        .eq("student_id", student_id)
        .execute()
        .data
    )
    ids = [row['subject_id'] for row in links]

    if not ids:
        return []

    subjects = supabase.table("subjects").select("*").in_("subject_id", ids).execute().data

    for sub in subjects:
        sub['id'] = sub.get('id', sub.get('subject_id'))

    return subjects


def get_student_attendance(student_id):
    response = supabase.table("attendance_logs").select("*").eq("student_id", student_id).execute()
    return response.data


# ---------------- attendance ----------------

def get_subject_students(subject_id):
    """All students enrolled in a subject (full student rows)."""
    links = (
        supabase.table("subject_students")
        .select("student_id")
        .eq("subject_id", subject_id)
        .execute()
        .data
    )
    ids = [row['student_id'] for row in links]

    if not ids:
        return []

    try:
        students = supabase.table("students").select("*").in_("student_id", ids).execute().data
    except Exception:
        # students table uses the default 'id' column
        students = supabase.table("students").select("*").in_("id", ids).execute().data

    for student in students:
        student['student_id'] = student.get('student_id', student.get('id'))

    return students


def create_attendance(rows):
    """rows = [{'subject_id': .., 'student_id': .., 'is_present': True/False}, ...]"""
    response = supabase.table("attendance_logs").insert(rows).execute()
    return response.data


def get_teacher_attendance(teacher_id):
    """Every attendance row of every subject of this teacher."""
    subjects = (
        supabase.table("subjects").select("*").eq("teacher_id", teacher_id).execute().data
    )

    if not subjects:
        return []

    by_id = {s.get('subject_id', s.get('id')): s for s in subjects}

    logs = (
        supabase.table("attendance_logs")
        .select("*")
        .in_("subject_id", list(by_id.keys()))
        .execute()
        .data
    )

    records = []
    for row in logs:
        subject = by_id.get(row['subject_id'])
        if not subject:
            continue

        records.append({
            "timestamp": row.get('timestamp') or row.get('attended_at') or row.get('created_at'),
            "subject": subject['name'],
            "subject_code": subject['subject_code'],
            "is_present": bool(row.get('is_present', True)),
        })

    return records
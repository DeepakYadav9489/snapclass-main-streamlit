from src.database.config import supabase
import bcrypt

def hash_pass(pwd):
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()

def check_pass(pwd, hash_pwd):
    return bcrypt.checkpw(pwd.encode(), hash_pwd.encode())


def check_teacher_exists(username):
    response = supabase.table("teachers").select("username").eq("username",username).execute()

    return len(response.data) > 0

def create_teacher(username,name, password):

    data = {'username':username, 'password':hash_pass(password), 'name':name}
    response = supabase.table("teachers").insert(data).execute()

    if response.data:
        return response.data[0]

    return None


def teacher_login(username,password):

    response = supabase.table("teachers").select("*").eq("username", username).execute()
    if response.data:
        teacher  = response.data[0]
        if check_pass(password, teacher['password']):
            return teacher

    return None


def get_all_students():
    response = supabase.table("students").select("*").execute()

    if response:
        return response.data

    return None

def create_student(name, face_emb, voice_emb=None):
    data = {
        'name':name,
        'face_embedding':face_emb,
        'voice_embedding':voice_emb
    }

    response = supabase.table('students').insert(data).execute()
    return response.data[0] if response.data else None

def create_subject(code,name,section,teacher_id):
    data = {
        "subject_code":code,
        "name":name,
        "section":section,
        "teacher_id":teacher_id
    }

    response = supabase.table("subjects").insert(data).execute()
    return response.data

def get_teacher_subjects(teacher_id):
    response = supabase.table("subjects").select("*, subject_student(count), attendance_logs(timestamp)").eq("teacher_id",teacher_id).execute()
    subjects = response.data

    for sub in subjects:
        sub['total_students'] = sub.get('subject_student', [{}])[0].get('count',0) if sub.get('subject_student') else 0
        attendance = sub.get('attendance_logs', [])
        unique_sessions = len(set(log['timestamp'] for log in attendance))
        sub['total_classes'] = unique_sessions

        sub.pop('subject_student', None)
        sub.pop('attendance_logs', None)

    return subjects


def enroll_student_to_subject(student_id, subject_id):
    data = {
        "student_id":student_id,
        "subject_id":subject_id,
    }

    res = supabase.table("subject_student").insert(data).execute()

    return res.data

def unenroll_student_to_subject(student_id, subject_id):
    res = supabase.table("subject_student").delete().eq("student_id",student_id).eq("subject_id", subject_id).execute()
    return res.data


def get_student_subjects(student_id):
    res = supabase.table("subject_student").select("*, subjects(*)").eq("student_id", student_id).execute()
    return res.data

def get_student_attendance(student_id):
    res = supabase.table("attendance_logs").select("*, subjects(*)").eq("student_id", student_id).execute()
    return res.data

def create_attendance(logs):
    res = supabase.table("attendance_logs").insert(logs).execute()
    return res.data

def get_attendance_for_teacher(teacher_id):
    res = supabase.table("attendance_logs").select("*, subjects!inner(*)").eq("subjects.teacher_id",  teacher_id).execute()
    return res.data




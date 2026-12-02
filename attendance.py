from datetime import datetime

FILE_NAME = "student.csv"
LOG_FILE = "attendance_log.csv"


def view_students():
    students = []

    try:
        f = open(FILE_NAME, "r")
    except FileNotFoundError:
        return students

    for line in f:
        line = line.strip()
        if line == "":
            continue
        parts = line.split(",")
        if len(parts) < 3:
            continue
        roll = parts[0]
        name = parts[1]
        email = parts[2]
        total = 0
        present = 0
        if len(parts) >= 5:
            total = int(parts[3])
            present = int(parts[4])
        students.append([roll, name, email, total, present])
    f.close()
    return students


def save_students(students):
    f = open(FILE_NAME, "w")
    for s in students:
        line = s[0] + "," + s[1] + "," + s[2] + "," + str(s[3]) + "," + str(s[4])
        f.write(line + "\n")
    f.close()


def add_student(roll, name, email):
    students = view_students()
    for s in students:
        if s[0] == roll:
            return False

    f = open(FILE_NAME, "a")
    f.write(roll + "," + name + "," + email + ",0,0\n")
    f.close()
    return True


def delete_student(roll):
    students = view_students()
    new_list = []
    found = False

    for s in students:
        if s[0] == roll:
            found = True
        else:
            new_list.append(s)

    if found == False:
        return False

    save_students(new_list)
    return True


def edit_student(roll, name, email):
    students = view_students()
    found = False

    for s in students:
        if s[0] == roll:
            s[1] = name
            s[2] = email
            found = True

    if found == False:
        return False

    save_students(students)
    return True


def is_valid_date(date):
    try:
        datetime.strptime(date, "%d-%m-%Y")
        return True
    except ValueError:
        return False


def date_already_done(date):
    try:
        f = open(LOG_FILE, "r")
    except FileNotFoundError:
        return False

    for line in f:
        parts = line.strip().split(",")
        if parts[0] == date:
            f.close()
            return True
    f.close()
    return False


def get_all_dates():
    dates = []

    try:
        f = open(LOG_FILE, "r")
    except FileNotFoundError:
        return dates

    for line in f:
        parts = line.strip().split(",")
        if parts[0] != "" and parts[0] not in dates:
            dates.append(parts[0])
    f.close()
    return dates


def get_date_record(date):
    record = []
    students = view_students()

    try:
        f = open(LOG_FILE, "r")
    except FileNotFoundError:
        return record

    for line in f:
        parts = line.strip().split(",")
        if parts[0] == date:
            roll = parts[1]

            name = "Deleted"
            for s in students:
                if s[0] == roll:
                    name = s[1]

            if parts[2] == "P":
                status = "Present"
            else:
                status = "Absent"
            record.append([roll, name, status])
    f.close()
    return record


def submit_attendance(date, absent_rolls):
    students = view_students()

    log = open(LOG_FILE, "a")
    for s in students:
        s[3] = s[3] + 1
        if s[0] in absent_rolls:
            status = "A"
        else:
            s[4] = s[4] + 1
            status = "P"
        log.write(date + "," + s[0] + "," + status + "\n")
    log.close()

    save_students(students)


def get_percentage(student):
    total = student[3]
    present = student[4]
    if total == 0:
        return 0
    return (present / total) * 100


def low_attendance():
    result = []
    for s in view_students():
        if get_percentage(s) < 75:
            result.append(s)
    return result

import calendar
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import attendance


radio_list = []
shown_students = []

cal_year = date.today().year
cal_month = date.today().month
cal_window = None
cal_frame = None


window = tk.Tk()
window.title("Student Attendance Register")
window.geometry("900x640")


tk.Label(window, text="Roll").grid(row=0, column=0, padx=5, pady=5)
roll_entry = tk.Entry(window)
roll_entry.grid(row=0, column=1, padx=5, pady=5)

tk.Label(window, text="Name").grid(row=0, column=2, padx=5, pady=5)
name_entry = tk.Entry(window)
name_entry.grid(row=0, column=3, padx=5, pady=5)

tk.Label(window, text="Email").grid(row=0, column=4, padx=5, pady=5)
email_entry = tk.Entry(window)
email_entry.grid(row=0, column=5, padx=5, pady=5)


columns = ("roll", "name", "email", "total", "present", "percentage")
table = ttk.Treeview(window, columns=columns, show="headings", height=8)

table.heading("roll", text="Roll")
table.heading("name", text="Name")
table.heading("email", text="Email")
table.heading("total", text="Total")
table.heading("present", text="Present")
table.heading("percentage", text="Percentage")

table.column("roll", width=60)
table.column("name", width=160)
table.column("email", width=240)
table.column("total", width=80)
table.column("present", width=80)
table.column("percentage", width=100)

table.grid(row=2, column=0, columnspan=6, padx=10, pady=5)

table_scroll = ttk.Scrollbar(window, orient="vertical", command=table.yview)
table.configure(yscrollcommand=table_scroll.set)
table_scroll.grid(row=2, column=6, sticky="ns", pady=5)

table.tag_configure("low", foreground="red")


tk.Label(window, text="Mark Attendance (select Present or Absent for each student)",
         font=("Arial", 10, "bold")).grid(row=3, column=0, columnspan=6, pady=3)

radio_canvas = tk.Canvas(window, height=170)
radio_canvas.grid(row=4, column=0, columnspan=6, padx=10, sticky="we")

radio_scroll = ttk.Scrollbar(window, orient="vertical", command=radio_canvas.yview)
radio_canvas.configure(yscrollcommand=radio_scroll.set)
radio_scroll.grid(row=4, column=6, sticky="ns")

radio_frame = tk.Frame(radio_canvas)
radio_canvas.create_window((0, 0), window=radio_frame, anchor="nw")


def update_scroll(event):
    radio_canvas.configure(scrollregion=radio_canvas.bbox("all"))


radio_frame.bind("<Configure>", update_scroll)


def show_table(students):
    for row in table.get_children():
        table.delete(row)
    shown_students.clear()

    for s in students:
        percent = attendance.get_percentage(s)
        percent_text = str(round(percent, 1)) + "%"
        values = (s[0], s[1], s[2], s[3], s[4], percent_text)

        if percent < 75:
            table.insert("", "end", values=values, tags=("low",))
        else:
            table.insert("", "end", values=values)
        shown_students.append(s)


def show_radio_buttons():
    for widget in radio_frame.winfo_children():
        widget.destroy()
    radio_list.clear()

    students = attendance.view_students()

    row_no = 0
    for s in students:
        var = tk.StringVar(value="P")

        text = s[0] + " - " + s[1]
        tk.Label(radio_frame, text=text, width=35, anchor="w").grid(row=row_no, column=0)
        tk.Radiobutton(radio_frame, text="Present", variable=var, value="P").grid(row=row_no, column=1)
        tk.Radiobutton(radio_frame, text="Absent", variable=var, value="A").grid(row=row_no, column=2)

        radio_list.append([s[0], var])
        row_no = row_no + 1


def refresh_all():
    show_table(attendance.view_students())
    show_radio_buttons()


def clear_entries():
    roll_entry.delete(0, tk.END)
    name_entry.delete(0, tk.END)
    email_entry.delete(0, tk.END)


def row_select(event):
    selected = table.selection()
    if len(selected) == 0:
        return
    s = shown_students[table.index(selected[0])]

    clear_entries()
    roll_entry.insert(0, s[0])
    name_entry.insert(0, s[1])
    email_entry.insert(0, s[2])


table.bind("<<TreeviewSelect>>", row_select)


def open_calendar():
    global cal_window, cal_frame, cal_year, cal_month

    day = date_entry.get().strip()
    if attendance.is_valid_date(day):
        parts = day.split("-")
        cal_month = int(parts[1])
        cal_year = int(parts[2])
    else:
        cal_month = date.today().month
        cal_year = date.today().year

    cal_window = tk.Toplevel(window)
    cal_window.title("Select Date")
    cal_window.resizable(False, False)

    cal_frame = tk.Frame(cal_window)
    cal_frame.pack(padx=10, pady=10)

    draw_calendar()


def draw_calendar():
    for widget in cal_frame.winfo_children():
        widget.destroy()

    done_dates = attendance.get_all_dates()

    tk.Button(cal_frame, text="<", command=prev_month).grid(row=0, column=0)
    title = calendar.month_name[cal_month] + " " + str(cal_year)
    tk.Label(cal_frame, text=title, font=("Arial", 11, "bold")).grid(row=0, column=1, columnspan=5)
    tk.Button(cal_frame, text=">", command=next_month).grid(row=0, column=6)

    day_names = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
    col_no = 0
    for name in day_names:
        tk.Label(cal_frame, text=name).grid(row=1, column=col_no)
        col_no = col_no + 1

    weeks = calendar.monthcalendar(cal_year, cal_month)
    row_no = 2
    for week in weeks:
        col_no = 0
        for d in week:
            if d != 0:
                date_text = str(d).zfill(2) + "-" + str(cal_month).zfill(2) + "-" + str(cal_year)

                btn = tk.Button(cal_frame, text=str(d), width=3,
                                command=lambda x=date_text: pick_date(x))

                if date_text in done_dates:
                    btn.config(bg="green", fg="white")

                btn.grid(row=row_no, column=col_no, padx=1, pady=1)
            col_no = col_no + 1
        row_no = row_no + 1

    tk.Label(cal_frame, text="Green = attendance already marked", fg="green").grid(
        row=row_no, column=0, columnspan=7, pady=5)


def prev_month():
    global cal_year, cal_month
    cal_month = cal_month - 1
    if cal_month == 0:
        cal_month = 12
        cal_year = cal_year - 1
    draw_calendar()


def next_month():
    global cal_year, cal_month
    cal_month = cal_month + 1
    if cal_month == 13:
        cal_month = 1
        cal_year = cal_year + 1
    draw_calendar()


def pick_date(date_text):
    date_entry.delete(0, tk.END)
    date_entry.insert(0, date_text)
    cal_window.destroy()


def view_date_click():
    day = date_entry.get().strip()

    if day == "":
        messagebox.showerror("Error", "Please enter a date or select one from the calendar!")
        return

    if attendance.is_valid_date(day) == False:
        messagebox.showerror("Error", "Invalid date! Format: DD-MM-YYYY")
        return

    record = attendance.get_date_record(day)
    if len(record) == 0:
        messagebox.showerror("Error", "No attendance record found for this date!")
        return

    view_window = tk.Toplevel(window)
    view_window.title("Attendance - " + day)

    view_table = ttk.Treeview(view_window, columns=("roll", "name", "status"),
                              show="headings", height=12)
    view_table.heading("roll", text="Roll")
    view_table.heading("name", text="Name")
    view_table.heading("status", text="Status")
    view_table.column("roll", width=70)
    view_table.column("name", width=180)
    view_table.column("status", width=100)
    view_table.tag_configure("absent", foreground="red")
    view_table.pack(padx=10, pady=10)

    present_count = 0
    absent_count = 0
    for r in record:
        if r[2] == "Present":
            present_count = present_count + 1
            view_table.insert("", "end", values=(r[0], r[1], r[2]))
        else:
            absent_count = absent_count + 1
            view_table.insert("", "end", values=(r[0], r[1], r[2]), tags=("absent",))

    summary = "Present: " + str(present_count) + "    Absent: " + str(absent_count)
    tk.Label(view_window, text=summary, font=("Arial", 10, "bold")).pack(pady=5)


def add_student_click():
    roll = roll_entry.get().strip()
    name = name_entry.get().strip()
    email = email_entry.get().strip()

    if roll == "" or name == "" or email == "":
        messagebox.showerror("Error", "Please fill in roll, name, and email!")
        return

    done = attendance.add_student(roll, name, email)
    if done == False:
        messagebox.showerror("Error", "This roll number already exists!")
        return

    messagebox.showinfo("Done", "Student added successfully.")
    clear_entries()
    refresh_all()


def edit_student_click():
    roll = roll_entry.get().strip()
    name = name_entry.get().strip()
    email = email_entry.get().strip()

    if roll == "" or name == "" or email == "":
        messagebox.showerror("Error", "Please fill in roll, name, and email!")
        return

    done = attendance.edit_student(roll, name, email)
    if done == False:
        messagebox.showerror("Error", "Roll number not found!")
        return

    messagebox.showinfo("Done", "Student updated successfully.")
    clear_entries()
    refresh_all()


def delete_student_click():
    roll = roll_entry.get().strip()

    if roll == "":
        messagebox.showerror("Error", "Please enter a roll number or select a student from the table!")
        return

    sure = messagebox.askyesno("Confirm", "Are you sure you want to delete roll " + roll + "?")
    if sure == False:
        return

    done = attendance.delete_student(roll)
    if done == False:
        messagebox.showerror("Error", "Roll number not found!")
        return

    clear_entries()
    refresh_all()


def view_all_click():
    show_table(attendance.view_students())


def low_attendance_click():
    show_table(attendance.low_attendance())


def submit_click():
    day = date_entry.get().strip()

    if day == "":
        messagebox.showerror("Error", "Please enter a date!")
        return

    if attendance.is_valid_date(day) == False:
        messagebox.showerror("Error", "Invalid date! Format: DD-MM-YYYY")
        return

    if attendance.date_already_done(day):
        messagebox.showerror("Error", "Attendance for this date has already been marked!")
        return

    if len(radio_list) == 0:
        messagebox.showerror("Error", "No students found!")
        return

    absent_rolls = []
    for item in radio_list:
        roll = item[0]
        var = item[1]
        if var.get() == "A":
            absent_rolls.append(roll)

    msg = "Date: " + day + "\nTotal students: " + str(len(radio_list))
    msg = msg + "\nAbsent: " + str(len(absent_rolls)) + "\n\nSubmit attendance?"
    sure = messagebox.askyesno("Confirm", msg)
    if sure == False:
        return

    attendance.submit_attendance(day, absent_rolls)

    refresh_all()
    messagebox.showinfo("Done", "Attendance submitted successfully.")


tk.Button(window, text="Add Student", command=add_student_click).grid(row=1, column=0, pady=5)
tk.Button(window, text="Edit Student", command=edit_student_click).grid(row=1, column=1, pady=5)
tk.Button(window, text="Delete Student", command=delete_student_click).grid(row=1, column=2, pady=5)
tk.Button(window, text="View All", command=view_all_click).grid(row=1, column=3, pady=5)
tk.Button(window, text="Low Attendance", command=low_attendance_click).grid(row=1, column=4, pady=5)


tk.Label(window, text="Date (DD-MM-YYYY)").grid(row=5, column=0, pady=8)
date_entry = tk.Entry(window)
date_entry.grid(row=5, column=1, pady=8)
date_entry.insert(0, date.today().strftime("%d-%m-%Y"))

tk.Button(window, text="Calendar", command=open_calendar).grid(row=5, column=2, pady=8)
tk.Button(window, text="View Date", command=view_date_click).grid(row=5, column=3, pady=8)

tk.Button(window, text="Submit Attendance", bg="green", fg="white",
          command=submit_click).grid(row=5, column=4, columnspan=2, pady=8)


refresh_all()

window.mainloop()

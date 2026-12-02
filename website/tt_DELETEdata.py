from flask import Blueprint,flash, get_flashed_messages, redirect, url_for,render_template,request,session
from .models import User,TTData
from . import db
import pandas as pd
from pathlib import Path
from sqlalchemy import select,delete

# Define Blueprint -----------------------------------------------Blueprint-----------
tt_DELETEdata = Blueprint('tt_DELETEdata',__name__)

# First Sheet...........................................................................
DEPARTMENTS = ["Civil Engineering","Electrical Engineering","Mechanical Engineering"]
SEMESTERS = ["s1","s2","s3","s4","s5","s6","s7","s8"]
weekdays = ["Monday","Tuesday","Wednesday","Thursday","Friday"]
slots = ["FN-Slot1","FN-Slot2","FN-Slot3","FN-Slot4","AN-Slot5", "AN-Slot6","AN-SlotX"]
OPTIONS = ["byFaculty","byFacultyWeekSlot","byWeekdaySlot","byLTPRsubject","classAll"]
#OPTIONS = ["byFaculty","byFacultyWeekSlot","byFacultyWeekday","byWeekdaySlot","byWeekday","byLTPRsubject","classAll"]
LTPRS = ["Lecture","Tutorial","Practical","Project/Seminar"]
FACULTY_SHEET = {
    "Civil Engineering": "CE",
    "Electrical Engineering": "EE",
    "Mechanical Engineering": "ME",
}
data_holder={}; lock={}; hide={}
"""
class FromOption:
    def __init__(self, department,semester):
        self.department = department
        self.semester = semester
    def get_entries(self):
        if self.department and self.semester:
            self.entries = (
                TTData.query
                .filter_by(dept_a=self.department,semester=self.semester, )
                .order_by(TTData.id)
                .all()
            )
    print("end of parent class")
class FacultyList(FromOption):
    def __init__(self,department,semester,option_read):
        super().__init__(department,semester)
        self.option_read = option_read
    def child_method(self):
        if data_holder.get("option") == self.option_read:
            self.faculty_list = []
            for entry in self.entries:
                if entry.emp_code:
                    self.faculty_list.append(entry.emp_code)     
            if not self.faculty_list:
                flash("!!! No ENTRY is assigned for faculty/faculties", "danger")
            return list(set(self.faculty_list))
        print(f"Hello, my name is {self.first_name} {self.last_name}.")
"""
# -----------------------------------------------------------------------------------------
# HTML '/tt_view" to display the Time Table
# -----------------------------------------------------------------------------------------
def view_tt():
    department = data_holder.get("dept")
    semester = data_holder.get("semester")
    tt_rows = 6; tt_cols = 8
    tt_table = [["" for _ in range(tt_cols)] for _ in range(tt_rows)]
    ltpr_display=[["" for _ in range(tt_cols)] for _ in range(tt_rows)]
    tt_dataStore_lec,tt_dataStore_tut,tt_dataStore_lab = [],[],[]
    if department and semester:
        users = (
            TTData.query
            .filter_by(dept_a=department, semester=semester, )
            .order_by(TTData.id)
            .all()
        )
        for user in users:
            if user.ltpr=="Lecture":
                temp_store_lec={"ltpr":user.ltpr,"subject":user.subject,"faculty":user.emp_code,"weekday":user.weekday,"slot":user.slot}
                tt_dataStore_lec.append(temp_store_lec)
                #Fill Lecture
                ltpr_display[weekdays.index(user.weekday)+1][slots.index(user.slot)+1]="lecture"
                tt_table[weekdays.index(user.weekday)+1][slots.index(user.slot)+1]=f"{user.ltpr}, {user.subject}, {user.emp_code}"
            elif user.ltpr=="Tutorial":
                temp_store_tut={"ltpr":user.ltpr,"subject":user.subject,"faculty":user.emp_code,"weekday":user.weekday,"slot":user.slot}
                tt_dataStore_tut.append(temp_store_tut)           
            elif user.ltpr=="Practical":
                temp_store_lab={"ltpr":user.ltpr,"subject":user.subject,"faculty":user.emp_code,"weekday":user.weekday,"slot":user.slot}
                tt_dataStore_lab.append(temp_store_lab)
        #Fill Tutorial
        tut_sub_list=[]
        for temp_store_tut in tt_dataStore_tut:
            tut_sub_list.append(temp_store_tut["subject"])
        tut_sub_list=list(set(tut_sub_list))
        tut_name,tut_day,tut_slot=[],[],[]
        for i in range(len(tut_sub_list)):
            tut_name_sel="_"
            for temp_store_tut in tt_dataStore_tut:
                if tut_sub_list[i]==temp_store_tut["subject"]:
                    tut_day_sel=f"{temp_store_tut['weekday']}"
                    tut_slot_sel=f"{temp_store_tut['slot']}"
                    if tut_name_sel=="_":
                        tut_name_sel=f"{temp_store_tut['faculty']}"
                    else:
                        tut_name_sel=f"{temp_store_tut['faculty']}, {tut_name_sel}"
            tut_name.append(tut_name_sel)
            tut_day.append(tut_day_sel)
            tut_slot.append(tut_slot_sel)
        for i in range(len(tut_name)):
            ltpr_display[weekdays.index(tut_day[i])+1][slots.index(tut_slot[i])+1]="tutorial"
            tt_table[weekdays.index(tut_day[i])+1][slots.index(tut_slot[i])+1]=f"Tutorial, {tut_sub_list[i]}, {tut_name[i]}"
        #Fill Practical
       # Practical rows are stored for both cells of the pair; map either row
        # back to the pair's starting slot for the merged timetable display.
        practical_pair_start = {
            slots[2]: slots[2],
            slots[3]: slots[2],
            slots[4]: slots[4],
            slots[5]: slots[4],
        }
        practical_groups = {}
        for practical in tt_dataStore_lab:
            weekday = practical["weekday"]
            pair_start = practical_pair_start.get(practical["slot"])
            subject = practical["subject"]
            if weekday not in weekdays or pair_start is None or not subject:
                continue
            group_key = (weekday, subject, pair_start)
            faculties = practical_groups.setdefault(group_key, [])
            faculty = practical["faculty"]
            if faculty is not None and faculty not in faculties:
                faculties.append(faculty)

        for (weekday, subject, pair_start), faculties in practical_groups.items():
            row = weekdays.index(weekday) + 1
            column = slots.index(pair_start) + 1
            ltpr_display[row][column] = "practical"
            faculty_display = ", ".join(str(faculty) for faculty in faculties)
            tt_table[row][column] = f"Practical, {subject}, {faculty_display}"
    return department or "", semester or "",tt_table,ltpr_display
    """
        lab_sub_list=[]
        for temp_store_lab in tt_dataStore_lab:
            lab_sub_list.append(temp_store_lab["subject"])
        lab_sub_list=list(set(lab_sub_list))
        lab_name,lab_day,lab_slot=[],[],[]
        for i in range(len(lab_sub_list)):
            lab_name_sel="_"
            for temp_store_lab in tt_dataStore_lab:
                if lab_sub_list[i]==temp_store_lab["subject"]:
                    lab_day_sel=f"{temp_store_lab['weekday']}"
                    lab_slot_sel=f"{temp_store_lab['slot']}"
                    if lab_name_sel=="_":
                        lab_name_sel=f"{temp_store_lab['faculty']}"
                    else:
                        lab_name_sel=f"{temp_store_lab['faculty']},{lab_name_sel}"
            lab_name.append(lab_name_sel)
            lab_day.append(lab_day_sel)
            lab_slot.append(lab_slot_sel)
        #Remove double values in names and slots for the practical
        for i in range(len(lab_name)):
            lab_name[i]=list(set(lab_name[i].split(",")))     
        slot_index = []
        for slot_value in lab_slot:
            if slot_value == 'slot3' or slot_value == 'slot4':
                slot_index.append(3)
            else:
                slot_index.append(5)
        for i in range(len(lab_name)):
            ltpr_display[weekdays.index(lab_day[i])+1][slot_index[i]]="practical"
            tt_table[weekdays.index(lab_day[i])+1][slot_index[i]]=f"Practical, {lab_sub_list[i]}, {lab_name[i]}"
    return department or "", semester or "",tt_table,ltpr_display
"""
def del_faculty(department,semester,option):
    if department and semester and option:    
        entries = (
            TTData.query
            .filter_by(dept_a=department,semester=semester,
                emp_code=option)
            .order_by(TTData.id)
            .all()
        )
        for entry in entries:
            if entry.ltpr=="Practical":
                if entry.slot.strip()[-1] in {'5'or'3'}:
                    stmt = delete(TTData).where(TTData.id==entry.id)
                    stmt = delete(TTData).where(TTData.id==entry.id+1)
                else:
                    stmt = delete(TTData).where(TTData.id==entry.id)
                    stmt = delete(TTData).where(TTData.id==entry.id-1)
            else:
                stmt = delete(TTData).where(TTData.id==entry.id)         
            #db.session.execute(stmt)
            #db.session.commit()
def del_facultyWS(department,semester,option,week,slot):
    if department and semester and option:
        print(department,semester,option,week,slot,"Inside function")
        emp_code = int(option) if str(option).isdigit() else option
        entries = (
            TTData.query
            .filter_by(dept_a=department,semester=semester,
                emp_code=emp_code,weekday=week,slot=slot)
            .order_by(TTData.id)
            .all()
        )
        for entry in entries:
            print(entry.id,entry.slot)
            if entry.ltpr=="Practical":
                if entry.slot.strip()[-1] in {'5'or'3'}:
                    stmt = delete(TTData).where(TTData.id==entry.id)
                    stmt = delete(TTData).where(TTData.id==entry.id+1)
                    print(entry.slot,entry.id,entry.id+1)
                else:
                    stmt = delete(TTData).where(TTData.id==entry.id)
                    stmt = delete(TTData).where(TTData.id==entry.id-1)
                    print(entry.slot,entry.id,entry.id-1)
            else:
                stmt = delete(TTData).where(TTData.id==entry.id)         
            #db.session.execute(stmt)
            #db.session.commit(
def del_weekSlot(department,semester,option,weekSlot):
    if department and semester and option and weekSlot:
        print(department,semester,option,weekSlot,"Inside function")       
        entries = (
            TTData.query
            .filter_by(dept_a=department,semester=semester,
                weekday=option,slot=weekSlot)
            .order_by(TTData.id)
            .all()
        )
        for entry in entries:
            print(entry.id,entry.weekday,entry.slot)
            if entry.ltpr=="Practical":
                if entry.slot.strip()[-1] in {'5'or'3'}:
                    stmt = delete(TTData).where(TTData.id==entry.id)
                    stmt = delete(TTData).where(TTData.id==entry.id+1)
                    print(entry.slot,entry.id,entry.id+1)
                else:
                    stmt = delete(TTData).where(TTData.id==entry.id)
                    stmt = delete(TTData).where(TTData.id==entry.id-1)
                    print(entry.slot,entry.id,entry.id-1)
            else:
                stmt = delete(TTData).where(TTData.id==entry.id)         
            #db.session.execute(stmt)
            #db.session.commit()
def del_LTPRsubject(department,semester,option,subject):
    if department and semester and option and subject:
        print(department,semester,option,subject,"Inside function")       
        entries = (
            TTData.query
            .filter_by(dept_a=department,semester=semester,
                ltpr=option,subject=subject)
            .order_by(TTData.id)
            .all()
        )
        for entry in entries:
            print(entry.id,entry.ltpr,entry.subject)  
            if entry.ltpr=="Practical":
                if entry.slot.strip()[-1] in {'5'or'3'}:
                    stmt = delete(TTData).where(TTData.id==entry.id)
                    stmt = delete(TTData).where(TTData.id==entry.id+1)
                    print(entry.slot,entry.id,entry.id+1)
                else:
                    stmt = delete(TTData).where(TTData.id==entry.id)
                    stmt = delete(TTData).where(TTData.id==entry.id-1)
                    print(entry.slot,entry.id,entry.id-1)
            else:
                stmt = delete(TTData).where(TTData.id==entry.id)         
            #db.session.execute(stmt)
            #db.session.commit()
def del_all(department,semester):
    if department and semester:
        print(department,semester,"Inside function")       
        entries = (
            TTData.query
            .filter_by(dept_a=department,semester=semester)
            .order_by(TTData.id)
            .all()
        )
        for entry in entries:
            print(entry.id,entry.dept_a,entry.semester) 
            stmt = delete(TTData).where(TTData.id==entry.id)         
            db.session.execute(stmt)
            db.session.commit()

def normalize_emp_code(code):
    if code is None:
        return ""
    code_text = str(code).strip()
    try:
        code_number = float(code_text)
        if code_number.is_integer():
            return str(int(code_number))
    except (TypeError, ValueError):
        pass
    return code_text
def read_faculty_names(department):
    sheet_name = FACULTY_SHEET.get(department)
    if not sheet_name:
        return {}

    file_path = Path(__file__).parent / "static" / "faculty_data.xlsx"
    if not file_path.exists():
        return {}

    faculty_df = pd.read_excel(file_path, sheet_name=sheet_name, engine="openpyxl")
    faculty_df = faculty_df.dropna(subset=["emp_code", "nick_name"])
    return {
        normalize_emp_code(code): str(name).strip()
        for code, name in zip(faculty_df["emp_code"], faculty_df["nick_name"])
    }
def get_emp_list(department,semester):
    if department and semester and data_holder.get("option") == "byFaculty":
        entries = (
            TTData.query
            .filter_by(dept_a=department, semester=semester)
            .order_by(TTData.id)
            .all()
        )
        emp_codes = []
        for entry in entries:
            code = normalize_emp_code(entry.emp_code)
            if code and code not in emp_codes:
                emp_codes.append(code)
        if not emp_codes:
            flash("!!! No ENTRY is assigned for faculty/faculties !!! CANCEL Delete Option/RESET-HOME and Continue !!!", "danger")
        faculty_names = read_faculty_names(department)
        return [
            {"code": code, "name": faculty_names.get(code, "")}
            for code in emp_codes
        ]
    return []
def get_facultyWS_list(department,semester):
    if department and semester and data_holder.get("option") == "byFacultyWeekSlot":
        entries = (
            TTData.query
            .filter_by(dept_a=department, semester=semester)
            .order_by(TTData.id)
            .all()
        )
        emp_codes = []
        for entry in entries:
            code = normalize_emp_code(entry.emp_code)
            if code and code not in emp_codes:
                emp_codes.append(code)
        if not emp_codes:
            flash("!!! No ENTRY is assigned for faculty/faculties !!! CANCEL Delete Option/RESET-HOME and Continue !!!", "danger")
        faculty_names = read_faculty_names(department)
        return [
            {"code": code, "name": faculty_names.get(code, "")}
            for code in emp_codes
        ]
    return []
def get_facultyWeek_list(department,semester):
    faculty_code = data_holder.get("facultyWS")
    if department and semester and faculty_code:
        entries = (
            TTData.query
            .filter_by(
                dept_a=department,
                semester=semester,
                emp_code=int(faculty_code) if faculty_code.isdigit() else faculty_code,
            )
            .order_by(TTData.id)
            .all()
        )
        weekday_list = list(dict.fromkeys(
            entry.weekday for entry in entries if entry.weekday
        ))
        if not weekday_list:
            flash("!!! No weekday is assigned for the selected faculty !!! CANCEL ", "danger")
        return weekday_list
    return []
def get_facultySlot_list(department,semester):
    faculty_code = data_holder.get("facultyWS")
    weekday = data_holder.get("facultyWeek")
    if department and semester and faculty_code and weekday:
        entries = (
            TTData.query
            .filter_by(
                dept_a=department,
                semester=semester,
                emp_code=int(faculty_code) if faculty_code.isdigit() else faculty_code,
                weekday=weekday,
            )
            .order_by(TTData.id)
            .all()
        )
        slot_list = list(dict.fromkeys(entry.slot for entry in entries if entry.slot))
        if not slot_list:
            flash("!!! No slot is assigned for the selected faculty and weekday", "danger")
        return slot_list
    return []
def get_weekSlot_list(department,semester):
    if department and semester and data_holder.get("option")=="byWeekdaySlot":
        entries = (
            TTData.query
            .filter_by(dept_a=department, semester=semester)
            .order_by(TTData.id)
            .all()
        )
        weekday_list = []
        for entry in entries:
            if entry.weekday:
                weekday_list.append(entry.weekday)
        if not weekday_list:
            flash("!!! No ENTRY is assigned for weekdays !!! CANCEL Delete Option/RESET-HOME and Continue !!!", "danger")
        return list(dict.fromkeys(weekday_list))
    return []
def get_LTPRsubject_list(department,semester):
    if department and semester and data_holder.get("ltpr") in LTPRS:
        entries = (
            TTData.query
            .filter_by(dept_a=department, semester=semester, ltpr=data_holder.get("ltpr"))
            .order_by(TTData.id)
            .all()
        )
        ltpr_list = []
        for entry in entries:
            if entry.slot:
                ltpr_list.append(entry.slot)
        if not ltpr_list:
            flash("!!! No ENTRY is assigned in slots !!! CANCEL Delete Option/RESET-HOME and Continue !!!", "danger")
        return list(dict.fromkeys(ltpr_list))
    return []
def get_slotDay_list(department,semester):
    if department and semester and data_holder.get("weekday") in weekdays:
        entries = (
            TTData.query
            .filter_by(dept_a=department, semester=semester, weekday=data_holder.get("weekday"))
            .order_by(TTData.id)
            .all()
        )
        daySlot_list = []
        for entry in entries:
            if entry.slot:
                daySlot_list.append(entry.slot)
        if not daySlot_list:
            flash("!!! No ENTRY is assigned in slots", "danger")
        return list(dict.fromkeys(daySlot_list))
    return []
def get_subject_list(department,semester):
    selected_ltpr = data_holder.get("ltpr")
    if department and semester and selected_ltpr in LTPRS:
        entries = (
            TTData.query
            .filter_by(dept_a=department, semester=semester, ltpr=selected_ltpr)
            .order_by(TTData.id)
            .all()
        )
        subject_list = []
        for entry in entries:
            if entry.subject:
                subject_list.append(entry.subject)
        if not subject_list:
            flash("!!! No ENTRY is assigned in Subject !!! CANCEL LTPR Option/RESET-HOME and Continue !!!", "danger")
            return []
        subject_list.append("subjectAll")
        return list(dict.fromkeys(subject_list))
    return []

def get_item_option():
    if request.form.get("option") == "by Faculty":
        stmt = select(TTData.subject).where(TTData.emp_code != data_holder.get("emp_code"),
            TTData.ltpr == data_holder.get("ltpr"),TTData.dept_a == data_holder.get("dept_a"),
            TTData.semester == data_holder.get("semester"))
        results = db.session.execute(stmt).all()
# -----------------------------------------------------------------------------------------
data_holder.clear();lock.clear();hide.clear() 
lock["dept"]=False
# Data for tt_Flask routes class -----------------------------------------------------------
@tt_DELETEdata.route("/tt_deleteData",methods=["GET", "POST"])
def tt_deleteData():
    global data_holder,lock,hide
    if "username" not in session:
        return redirect(url_for("main.dashboard"))
    username = session["username"]
    lock["dept"]=False;
    lock["semester"]=lock["option"]=lock["continue"]=True
    lock["emp"]=True
    hide["faculty_week"]=hide["faculty_slot"]=hide["weekday_slot"]=hide["ltpr_subject"]=True
    if request.method == "POST":
        flash("SELECT the Department and then the Semester", "info")       
        if request.form.get("dept_but") == "dept":
            if request.form.get("dept") in DEPARTMENTS:
                data_holder["dept"] = request.form.get("dept")
                hide["faculty_week"]=hide["faculty_slot"]=hide["weekday_slot"]=hide["ltpr_subject"]=True
                lock["semester"]=False; lock["dept"]=lock["option"]=lock["continue"]=True
            else:
                flash("Select a valid department code from the list", "warning")
        elif request.form.get("dept_but") == "cancel":
            data_holder.pop("dept", None)
            data_holder.pop("semester", None)
            data_holder.pop("option", None)
            lock["dept"]=False; 
            lock["semester"]=lock["option"]=lock["continue"]=True
            hide["facultyWeekSlot"]=hide["weekdaySlot"]=hide["ltprSubject"]=True
            flash("Department selected cancelled", "danger")
# Read Semester
        elif request.form.get("semester_but") == "semester":
            if request.form.get("semester") in SEMESTERS:
                data_holder["semester"] = request.form.get("semester")
                lock["option"]=False;   lock["dept"]=lock["semester"]=True
            else:
                flash("Select a valid semester code from the list", "warning")
        elif request.form.get("semester_but") == "cancel":
            data_holder.pop("semester", None)
            data_holder.pop("option", None)
            data_holder.pop("weekday", None)
            lock["semester"]=False; 
            lock["dept"]=lock["option"]=lock["continue"]=True 
            flash("Semester selection cancelled", "danger")
# Select Delete Options
        elif request.form.get("option_but") == "option":
            if request.form.get("option") in OPTIONS:
                data_holder["option"] = request.form.get("option")
                data_holder.pop("emp", None)
                data_holder.pop("facultyWS", None)
                data_holder.pop("facultyWeek", None)
                data_holder.pop("week", None)
                data_holder.pop("slot", None)
                data_holder.pop("ltpr", None)
                data_holder.pop("subject", None)
                data_holder.pop("weekday", None)
                data_holder.pop("weekSlot", None)
                lock["facultyWeek"] = False
                lock["facultySlot"] = False
                lock["ltpr"] = False
                lock["subject"] = False
                lock["week_slot"] = False
                lock["dept"]=lock["option"]=lock["continue"]=True 
                lock["emp"]=lock["facultyWS"]=lock["weekSlot"]=True
                if request.form.get("option")== "byFaculty":
                    lock["emp"]=False;
                elif request.form.get("option") == "byFacultyWeekSlot":
                    lock["facultyWS"] = False
                    hide["faculty_week"] = True
                    hide["faculty_slot"] = True
                elif request.form.get("option") == "byWeekdaySlot":
                    lock["weekSlot"] = False
                    lock["week_slot"] = False
                    hide["week_slot"] = True
                elif request.form.get("option") == "byLTPRsubject":
                    lock["ltpr"] = False
                    hide["ltpr_subject"] = True
                elif request.form.get("option")== "classAll":
                    data_holder["all_inclass"] = "all_inclass"
                    lock["continue"] = False
            else:
                flash("Select a valid option from the list", "warning")
        elif request.form.get("option_but") == "cancel":
            data_holder.pop("option", None); lock["option"]=False; 
            data_holder.pop("faculty", None); lock.pop("emp", None)
            data_holder.pop("facultyWS", None); lock.pop("facultyWS", None)
            data_holder.pop("weekdaySlot", None); lock.pop("weekdaySlot", None)
            data_holder.pop("week", None); lock.pop("week", None)
            data_holder.pop("ltpr", None); lock.pop("ltpr", None)
            data_holder.pop("subject", None); lock.pop("subject", None)
            data_holder.pop("slot", None); lock.pop("slot", None)
            hide["faculty_week"]=hide["faculty_slot"]=hide["weekday_slot"]=hide["ltpr_subject"]=True
            flash("Selected option cancelled", "danger") 
 #by Faculty options wrt emp code -----------------------------------------------------------     
        elif request.form.get("emp_but") == "emp":
            selected_emp = request.form.get("emp")
            valid_emps = get_emp_list(data_holder.get("dept"), data_holder.get("semester"))
            valid_codes = [faculty["code"] for faculty in valid_emps]
            if selected_emp in valid_codes:
                data_holder["emp"] = selected_emp
                lock["emp"] = True
                lock["continue"] = False
            else:
                flash("!!WARNING!! Select a valid faculty from the list; CANCEL Delete Option & Re-Enter", "warning")
        elif request.form.get("emp_but") == "cancel":
            data_holder.pop("emp", None); lock["emp"]=False
            data_holder.pop("facultyWS", None); lock.pop("facultyWS", None)
            data_holder.pop("weekdaySlot", None); lock.pop("weekdaySlot", None)
            data_holder.pop("ltpr", None); lock.pop("ltpr", None)
            lock["dept"]=lock["option"]=lock["continue"]=True 
            flash("Faculty selection", "danger")
#by Faculty Weekday Slot options  -----------------------------------------------------------      
        elif request.form.get("facultyWS_but") == "facultyWS":
            selected_faculty = request.form.get("facultyWS")
            lock["continue"] = True
            valid_faculties = get_facultyWS_list(
                data_holder.get("dept"), data_holder.get("semester")
            )
            valid_codes = [faculty["code"] for faculty in valid_faculties]
            if selected_faculty in valid_codes:
                data_holder["facultyWS"] = selected_faculty
                data_holder["emp"] = selected_faculty
                data_holder.pop("facultyWeek", None)
                data_holder.pop("week", None)
                data_holder.pop("slot", None)
                lock["continue"] = True
                lock["facultyWeek"] = False
                lock["facultySlot"] = False
                lock["facultyWS"] = True
                hide["faculty_week"] = False
                hide["faculty_slot"] = True
            else:
                flash("Select a valid faculty from the list", "warning")
        elif request.form.get("facultyWS_but") == "cancel":
            data_holder.pop("facultyWS", None)
            data_holder.pop("emp", None)
            data_holder.pop("facultyWeek", None)
            data_holder.pop("week", None)
            data_holder.pop("slot", None)
            lock["continue"] = True
            lock["facultyWS"] = False
            lock["facultyWeek"] = False
            lock["facultySlot"] = False
            hide["faculty_week"] = True
            hide["faculty_slot"] = True
#by Weekday Slot options ------------------------------------------------------------
        elif request.form.get("weekday_but") == "weekday":
            selected_weekday = request.form.get("weekday")
            valid_weekdays = get_weekSlot_list(
                data_holder.get("dept"), data_holder.get("semester")
            )
            if (
                data_holder.get("option") == "byWeekdaySlot"
                and selected_weekday in valid_weekdays
            ):
                data_holder["weekday"] = selected_weekday
                data_holder.pop("weekSlot", None)
                lock["continue"] = True
                lock["weekSlot"] = True
                lock["week_slot"] = False
            else:
                flash("Select a valid weekday from the list", "warning")
        elif request.form.get("weekday_but") == "cancel":
            data_holder.pop("weekday", None)
            data_holder.pop("weekSlot", None)
            lock["continue"] = True
            lock["weekSlot"] = False
            lock["week_slot"] = False
# Weekday Slot ---------sub for by Weekday Slot options
        elif request.form.get("weekSlot_but") == "weekSlot":
            selected_slot = request.form.get("weekSlot")
            valid_slots = get_slotDay_list(
                data_holder.get("dept"), data_holder.get("semester")
            )
            if (
                data_holder.get("option") == "byWeekdaySlot"
                and selected_slot in valid_slots
            ):
                data_holder["weekSlot"] = selected_slot
                lock["week_slot"] = True
                lock["continue"] = False
            else:
                flash("Select a valid slot for the selected weekday", "warning")
        elif request.form.get("weekSlot_but") == "cancel":
            data_holder.pop("weekSlot", None)
            lock["continue"] = True
            lock["week_slot"] = False
#faculty weekday -------Sub for by Faculty Weekday Slot options          
        elif request.form.get("facultyWeek_but") == "facultyWeek":
            selected_weekday = request.form.get("facultyWeek")
            lock["continue"] = True
            valid_weekdays = get_facultyWeek_list(
                data_holder.get("dept"), data_holder.get("semester")
            )
            if selected_weekday in valid_weekdays:
                data_holder["facultyWeek"] = selected_weekday
                data_holder["week"] = selected_weekday
                data_holder.pop("slot", None)
                lock["continue"] = True
                lock["facultyWeek"] = True
                lock["facultySlot"] = False
                hide["faculty_week"] = False
                hide["faculty_slot"] = False
            else:
                flash("Select a valid weekday for the faculty", "warning")
        elif request.form.get("facultyWeek_but") == "cancel":
            data_holder.pop("facultyWeek", None)
            data_holder.pop("week", None)
            data_holder.pop("slot", None)
            lock["continue"] = True
            lock["facultyWeek"] = False
            lock["facultySlot"] = False
            hide["faculty_week"] = False
            hide["faculty_slot"] = True
#by LTPR Subject options -------------------------------------------------------------
        elif request.form.get("ltpr_but") == "ltpr":
            selected_ltpr = request.form.get("ltpr")
            lock["continue"] = True
            if (
                data_holder.get("option") == "byLTPRsubject"
                and selected_ltpr in LTPRS
            ):
                data_holder["ltpr"] = selected_ltpr
                data_holder.pop("subject", None)
                lock["ltpr"] = True
                lock["subject"] = False
            else:
                flash("Select a valid LTPR option", "warning")
        elif request.form.get("ltpr_but") == "cancel":
            data_holder.pop("ltpr", None)
            data_holder.pop("subject", None)
            lock["continue"] = True
            lock["ltpr"] = False
            lock["subject"] = False
#subject.   ----------sub for by LTPR Subject options 
        elif request.form.get("subject_but") == "subject":
            selected_subject = request.form.get("subject")
            lock["continue"] = True
            valid_subjects = get_subject_list(
                data_holder.get("dept"), data_holder.get("semester")
            )
            if selected_subject in valid_subjects:
                data_holder["subject"] = selected_subject
                lock["subject"] = True
                lock["continue"] = False
            else:
                flash("Select a valid subject from the list", "warning")
        elif request.form.get("subject_but") == "cancel":
            data_holder.pop("subject", None)
            lock["subject"] = False
            lock["continue"] = True
#faculty slot -------by Faculty Weekday Slot options 
        elif request.form.get("facultySlot_but") == "facultySlot":
            selected_slot = request.form.get("facultySlot")
            data_holder.pop("slot", None)
            lock["continue"] = True
            valid_slots = get_facultySlot_list(
                data_holder.get("dept"), data_holder.get("semester")
            )
            if selected_slot in valid_slots:
                data_holder["slot"] = selected_slot
                lock["facultySlot"] = True
                lock["continue"] = False
            else:
                flash("Select a valid slot for the faculty and weekday", "warning")
        elif request.form.get("facultySlot_but") == "cancel":
            data_holder.pop("slot", None)
            lock["facultySlot"] = False
            lock["continue"] = True

# End of data options    --------------------------------------------------------------------        
        elif request.form.get("end_but") == "cancel":
            data_holder.clear();lock.clear();hide.clear()
            hide["faculty_week"]=hide["faculty_slot"]=hide["weekday_slot"]=hide["ltpr_subject"]=True
            data_holder={}; lock={};  hide={};
            lock["dept"]=False; lock["continue"]=True
        elif request.form.get("end_but") == "delete_data":
            reset_after_delete = True
            if request.form.get("option") == "byFaculty":
                print("byFaculty",data_holder.get("emp"))
                del_faculty(data_holder.get("dept"),data_holder.get("semester"),
                    data_holder.get("emp"))
            elif request.form.get("option") == "byFacultyWeekSlot":
                selected_emp = data_holder.get("emp") or request.form.get("emp")
                selected_week = data_holder.get("week") or request.form.get("week")
                selected_slot = data_holder.get("slot") or request.form.get("slot")
                if selected_emp and selected_week and selected_slot:
                    data_holder["emp"] = selected_emp
                    data_holder["week"] = selected_week
                    data_holder["slot"] = selected_slot
                    del_facultyWS(
                        data_holder.get("dept"),
                        data_holder.get("semester"),
                        selected_emp,
                        selected_week,
                        selected_slot,
                    )
                else:
                    reset_after_delete = False
                    flash(
                        "Select a faculty, weekday, and slot before continuing",
                        "warning",
                    )
            elif request.form.get("option") == "byWeekdaySlot":
                print("byWeekdaySlot")
                print(data_holder.get("weekday"),data_holder.get("weekSlot"))
                del_weekSlot(data_holder.get("dept"),data_holder.get("semester"),
                    data_holder.get("weekday"),data_holder.get("weekSlot"))
            elif request.form.get("option") == "byLTPRsubject":
                print("byLTPRsubject")
                print(data_holder.get("ltpr"),data_holder.get("subject"))
                del_LTPRsubject(data_holder.get("dept"),data_holder.get("semester"),
                    data_holder.get("ltpr"),data_holder.get("subject")) 
            elif request.form.get("option")== "classAll":
                print("classAll")
                del_all(data_holder.get("dept"),data_holder.get("semester"))              
            if reset_after_delete:
                data_holder.clear();lock.clear();hide.clear()
                hide["faculty_week"]=hide["faculty_slot"]=hide["weekday_slot"]=hide["ltpr_subject"]=True
                data_holder={}; lock={};  hide={};
                lock["dept"]=False; lock["continue"]=True
        
        elif request.form.get("end_but") == "view_tt":
            return redirect(url_for("tt_DELETEdata.tt_delete_view"))         
            return redirect(url_for("tt_display.tt_dispView"))

        
    get_emplist,subject_list,weekSlot_list = [],[],[]
    get_facultyWSlist,facultyWeek_list,facultySlot_list = [],[],[]

    get_emplist = get_emp_list(data_holder.get("dept"),data_holder.get("semester"))

    get_facultyWSlist = get_facultyWS_list(data_holder.get("dept"),data_holder.get("semester"))
    if data_holder.get("option") == "byFacultyWeekSlot":
        facultyWeek_list = get_facultyWeek_list(
            data_holder.get("dept"), data_holder.get("semester")
        )
        facultySlot_list = get_facultySlot_list(
            data_holder.get("dept"), data_holder.get("semester")
        )
        slot_list = facultySlot_list
    hide["faculty_week"] = not (
        data_holder.get("option") == "byFacultyWeekSlot"
        and data_holder.get("facultyWS")
    )
    hide["faculty_slot"] = not (
        data_holder.get("option") == "byFacultyWeekSlot"
        and data_holder.get("facultyWeek")
    )

    get_weekSlotlist = get_weekSlot_list(data_holder.get("dept"),data_holder.get("semester"))   
    if data_holder.get("option") == "byWeekdaySlot":
        weekSlot_list = get_slotDay_list(
            data_holder.get("dept"), data_holder.get("semester")
        )
    hide["week_slot"] = not (
        data_holder.get("option") == "byWeekdaySlot"
        and data_holder.get("weekSlot")
    )

    if data_holder.get("option") == "byLTPRsubject":
        subject_list = get_subject_list(
            data_holder.get("dept"), data_holder.get("semester")
        )
    hide["ltpr_subject"] = not (
        data_holder.get("option") == "byLTPRsubject"
        and data_holder.get("ltpr") in LTPRS
    )
    print(data_holder,"data_holder")
    print(lock,"lock")
    return render_template("tt_deleteData.html", 
        lock_dept=lock.get("dept"),depts=DEPARTMENTS,selected_dept=data_holder.get("dept"),
        lock_semester=lock.get("semester"),semesters=SEMESTERS,selected_semester=data_holder.get("semester"),
        lock_option=lock.get("option"),options=OPTIONS,selected_option=data_holder.get("option"),
        
        lock_emp=lock.get("emp"),emps=get_emplist,selected_emp=data_holder.get("emp"),
        
        lock_facultyWS=lock.get("facultyWS"),facultyWSs=get_facultyWSlist,selected_facultyWS=data_holder.get("facultyWS"),
            selected_facultyWeekSlot=data_holder.get("facultyWeekSlot"),   
        lock_weekFacultyHide=hide.get("faculty_week"),lock_facultyWeek=lock.get("facultyWeek"),
            facultyWeeks=facultyWeek_list, selected_facultyWeek=data_holder.get("facultyWeek"),
        lock_facultySlot=lock.get("facultySlot"),lock_slotFacultyHide=hide.get("faculty_slot"),
            facultySlots=facultySlot_list,selected_facultySlot=data_holder.get("slot"),
        
        lock_weekday=lock.get("weekSlot"),weekdays=get_weekSlotlist,selected_weekday=data_holder.get("weekday"),
        lock_bySlotHide=hide.get("week_slot"),lock_bySlot=lock.get("week_slot"),
            weekSlots=weekSlot_list,selected_weekSlot=data_holder.get("weekSlot"),

        lock_byLtpr=lock.get("ltpr"),ltprs=LTPRS,selected_ltpr=data_holder.get("ltpr"),      
        lock_bySubjectHide=hide.get("ltpr_subject"),lock_bySubject=lock.get("subject"),
            subjects=subject_list,selected_subject=data_holder.get("subject"),

        lock_continue = lock.get("continue"),
        username = username)

# HTML Routes....................................................................time_table..........
@tt_DELETEdata.route("/tt_delete_view", methods=["GET","POST"])
def tt_delete_view():
    if "username" not in session:
        return redirect(url_for("main.dashboard"))
    username = session["username"]
    department,semester,tt_table,ltpr_display = view_tt()
    return render_template("tt_delete_view.html",
        dept_sem=department,
        semester=semester,
        slots_rowCol=tt_table,
        ltpr=ltpr_display,
        username=username)

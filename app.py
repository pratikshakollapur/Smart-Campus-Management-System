
import streamlit as st
import pandas as pd

from database import connect_db

from modules.auth import (
    login_user,
    register_student,
    logout_user
)

from modules.student import (
    add_student,
    view_students,
    update_student,
    delete_student
)

from modules.attendance import (
    mark_attendance,
    view_attendance,
    attendance_summary
)

from modules.academic import (
    add_academic_record,
    view_academic_records,
    update_academic_record,
    delete_academic_record,
    academic_analysis
)

from modules.risk_prediction import (
    view_risk_dataset,
    predict_student_risk,
    individual_student_report,
    risk_analysis_dashboard
)

from modules.dsa_operations import (
    stack_operations,
    queue_operations,
    bst_operations
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Smart Campus Management System",
    page_icon="🎓",
    layout="wide"
)


# --------------------------------------------------
# LOGIN AND REGISTRATION
# --------------------------------------------------

if not st.session_state.get("logged_in", False):

    st.title("🎓 Smart Campus Management System")

    st.write("Welcome! Please log in or create a student account.")

    login_tab, register_tab = st.tabs(
        ["Login", "Student Registration"]
    )

    with login_tab:
        login_user()

    with register_tab:
        register_student()

    st.stop()


# --------------------------------------------------
# USER INFORMATION
# --------------------------------------------------

role = st.session_state.get("user_role")
student_id = st.session_state.get("student_id")


# Validate role
if role not in ["admin", "student"]:

    st.error("Invalid user session. Please log in again.")

    logout_user()
    st.stop()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.title("🎓 Smart Campus Management System")

st.sidebar.title("Navigation")

st.sidebar.write(
    f"Logged in as: {st.session_state.user_email}"
)

st.sidebar.write(
    f"Role: {role.title()}"
)

if st.sidebar.button("Logout", width="stretch"):
    logout_user()


# Different navigation for different roles

if role == "admin":

    options = [
        "Dashboard",
        "Student Management",
        "Attendance Management",
        "Academic Performance",
        "AI Risk Prediction",
        "Campus Services"
    ]

else:

    options = [
        "My Profile",
        "My Attendance",
        "My Academic Performance",
        "My Risk Report",
        "Campus Services"
    ]


# Set default menu
if (
    "menu" not in st.session_state
    or st.session_state.menu not in options
):
    st.session_state.menu = options[0]


# Navigation buttons
for i, option in enumerate(options):

    selected = st.session_state.menu == option

    if st.sidebar.button(
        option,
        key=f"nav_{i}",
        width="stretch",
        type="primary" if selected else "secondary"
    ):

        st.session_state.menu = option
        st.rerun()


menu = st.session_state.menu


# ==================================================
# ADMIN MODULES
# ==================================================


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

if role == "admin" and menu == "Dashboard":

    st.subheader("🎓 Campus Dashboard")

    conn = connect_db()

    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    total_attendance = conn.execute(
        "SELECT COUNT(*) FROM attendance"
    ).fetchone()[0]

    attendance_result = conn.execute("""
        SELECT
            SUM(
                CASE
                    WHEN status IN ('Present', 'Late')
                    THEN 1 ELSE 0
                END
            ) * 100.0 / NULLIF(COUNT(*), 0)
        FROM attendance
    """).fetchone()[0]

    attendance_percentage = attendance_result or 0

    academic_result = conn.execute("""
        SELECT
            SUM(marks_obtained) * 100.0 /
            NULLIF(SUM(total_marks), 0)
        FROM academic_records
    """).fetchone()[0]

    academic_percentage = academic_result or 0

    recent_activity = pd.read_sql_query("""
        SELECT
            students.name AS student,
            'Attendance' AS activity,
            attendance.attendance_date AS activity_date,
            attendance.status AS details
        FROM attendance
        JOIN students
        ON attendance.student_id = students.student_id

        UNION ALL

        SELECT
            students.name AS student,
            'Academic Record' AS activity,
            academic_records.exam_date AS activity_date,
            academic_records.exam_name || ' - ' ||
            academic_records.subject AS details
        FROM academic_records
        JOIN students
        ON academic_records.student_id = students.student_id

        ORDER BY activity_date DESC
        LIMIT 10
    """, conn)

    attendance_chart = pd.read_sql_query("""
        SELECT status, COUNT(*) AS total
        FROM attendance
        GROUP BY status
    """, conn)

    academic_chart = pd.read_sql_query("""
        SELECT
            subject,
            SUM(marks_obtained) * 100.0 /
            SUM(total_marks) AS average_percentage
        FROM academic_records
        GROUP BY subject
    """, conn)

    attendance_trend = pd.read_sql_query("""
        SELECT
            attendance_date,
            ROUND(
                SUM(
                    CASE
                        WHEN status IN ('Present', 'Late')
                        THEN 1 ELSE 0
                    END
                ) * 100.0 / COUNT(*), 2
            ) AS attendance_percentage
        FROM attendance
        GROUP BY attendance_date
        ORDER BY attendance_date
    """, conn)

    conn.close()

    st.write("Overview of campus performance and activities.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Students", total_students)
    col2.metric("Attendance Records", total_attendance)

    col3.metric(
        "Overall Attendance",
        f"{attendance_percentage:.1f}%"
    )

    col4.metric(
        "Average Academic",
        f"{academic_percentage:.1f}%"
    )

    st.divider()

    st.write("### 📋 Recent Campus Activity")

    if not recent_activity.empty:

        recent_activity.columns = [
            "Student Name",
            "Activity",
            "Date",
            "Details"
        ]

        st.dataframe(
            recent_activity,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            label="📥 Download Activity Report",
            data=recent_activity.to_csv(index=False),
            file_name="campus_activity_report.csv",
            mime="text/csv"
        )

    else:
        st.info("No recent campus activity available.")

    st.divider()

    st.write("### 📈 Daily Attendance Trend")

    if not attendance_trend.empty:

        attendance_trend["attendance_date"] = pd.to_datetime(
            attendance_trend["attendance_date"]
        )

        attendance_trend = attendance_trend.set_index(
            "attendance_date"
        )

        st.line_chart(
            attendance_trend,
            color="#3498DB",
            height=300,
            width="stretch"
        )

    else:
        st.info("No attendance trend data available.")


# --------------------------------------------------
# STUDENT MANAGEMENT
# --------------------------------------------------

elif role == "admin" and menu == "Student Management":

    st.subheader("Student Management")

    option = st.radio(
        "Choose an operation",
        [
            "Add Student",
            "View Students",
            "Update Student",
            "Delete Student"
        ]
    )

    if option == "Add Student":
        add_student()

    elif option == "View Students":
        view_students()

    elif option == "Update Student":
        update_student()

    elif option == "Delete Student":
        delete_student()


# --------------------------------------------------
# ATTENDANCE MANAGEMENT
# --------------------------------------------------

elif role == "admin" and menu == "Attendance Management":

    st.subheader("Attendance Management")

    option = st.radio(
        "Choose an operation",
        [
            "Mark Attendance",
            "View Attendance",
            "Attendance Summary"
        ]
    )

    if option == "Mark Attendance":
        mark_attendance()

    elif option == "View Attendance":
        view_attendance()

    elif option == "Attendance Summary":
        attendance_summary()


# --------------------------------------------------
# ACADEMIC PERFORMANCE
# --------------------------------------------------

elif role == "admin" and menu == "Academic Performance":

    st.subheader("Academic Performance Management")

    option = st.radio(
        "Choose an operation",
        [
            "Add Academic Record",
            "View Academic Records",
            "Update Academic Record",
            "Delete Academic Record",
            "Academic Analysis"
        ]
    )

    if option == "Add Academic Record":
        add_academic_record()

    elif option == "View Academic Records":
        view_academic_records()

    elif option == "Update Academic Record":
        update_academic_record()

    elif option == "Delete Academic Record":
        delete_academic_record()

    elif option == "Academic Analysis":
        academic_analysis()


# --------------------------------------------------
# AI RISK PREDICTION
# --------------------------------------------------

elif role == "admin" and menu == "AI Risk Prediction":

    st.subheader("AI-Based Academic Risk Prediction")

    option = st.radio(
        "Choose an operation",
        [
            "View Student Performance Dataset",
            "Predict Academic Risk",
            "Individual Student Risk Report",
            "Risk Analysis Dashboard"
        ]
    )

    if option == "View Student Performance Dataset":
        view_risk_dataset()

    elif option == "Predict Academic Risk":
        predict_student_risk()

    elif option == "Individual Student Risk Report":
        individual_student_report()

    elif option == "Risk Analysis Dashboard":
        risk_analysis_dashboard()


# ==================================================
# CAMPUS SERVICES - ADMIN AND STUDENT
# ==================================================

elif menu == "Campus Services":

    st.subheader("Campus Services")

    if role == "admin":

        service_options = [
            "Complaint Management",
            "Student Service Requests",
            "Student Directory Search"
        ]

    else:

        service_options = [
            "Complaint Management",
            "Student Service Requests"
        ]

    option = st.radio(
        "Select Campus Service",
        service_options
    )

    if option == "Complaint Management":
        stack_operations()

    elif option == "Student Service Requests":
        queue_operations()

    elif option == "Student Directory Search" and role == "admin":
        bst_operations()


# ==================================================
# STUDENT MODULES
# ==================================================


# --------------------------------------------------
# MY PROFILE
# --------------------------------------------------

elif role == "student" and menu == "My Profile":

    st.subheader("My Profile")

    conn = connect_db()

    student = conn.execute("""
        SELECT student_id, name, email, department, semester
        FROM students
        WHERE student_id = ?
    """, (student_id,)).fetchone()

    conn.close()

    if student:

        col1, col2 = st.columns(2)

        col1.metric("Student ID", student[0])
        col2.metric("Semester", student[4])

        st.write(f"**Student Name:** {student[1]}")
        st.write(f"**Email:** {student[2]}")
        st.write(f"**Department / Stream:** {student[3]}")

    else:
        st.error("Student record not found.")


# --------------------------------------------------
# MY ATTENDANCE
# --------------------------------------------------

elif role == "student" and menu == "My Attendance":

    st.subheader("My Attendance")

    conn = connect_db()

    df = pd.read_sql_query("""
        SELECT attendance_date, status
        FROM attendance
        WHERE student_id = ?
        ORDER BY attendance_date DESC
    """, conn, params=(student_id,))

    conn.close()

    if df.empty:

        st.info("No attendance records available.")

    else:

        total = len(df)

        present = df["status"].isin(
            ["Present", "Late"]
        ).sum()

        percentage = (present / total) * 100

        st.metric(
            "My Attendance Percentage",
            f"{percentage:.1f}%"
        )

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )


# --------------------------------------------------
# MY ACADEMIC PERFORMANCE
# --------------------------------------------------

elif role == "student" and menu == "My Academic Performance":

    st.subheader("My Academic Performance")

    conn = connect_db()

    df = pd.read_sql_query("""
        SELECT
            subject,
            exam_name,
            marks_obtained,
            total_marks,
            exam_date
        FROM academic_records
        WHERE student_id = ?
        ORDER BY exam_date DESC
    """, conn, params=(student_id,))

    conn.close()

    if df.empty:

        st.info("No academic records available.")

    else:

        df["Percentage"] = (
            df["marks_obtained"] * 100 /
            df["total_marks"]
        )

        overall_percentage = (
            df["marks_obtained"].sum() * 100 /
            df["total_marks"].sum()
        )

        st.metric(
            "Overall Academic Percentage",
            f"{overall_percentage:.2f}%"
        )

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )


# --------------------------------------------------
# MY RISK REPORT
# --------------------------------------------------

elif role == "student" and menu == "My Risk Report":

    st.subheader("My Academic Risk Overview")

    conn = connect_db()

    attendance_data = conn.execute("""
        SELECT
            COUNT(*),
            SUM(
                CASE
                    WHEN status IN ('Present', 'Late')
                    THEN 1 ELSE 0
                END
            )
        FROM attendance
        WHERE student_id = ?
    """, (student_id,)).fetchone()

    academic_data = conn.execute("""
        SELECT
            SUM(marks_obtained),
            SUM(total_marks)
        FROM academic_records
        WHERE student_id = ?
    """, (student_id,)).fetchone()

    conn.close()

    total_attendance = attendance_data[0] or 0
    attended = attendance_data[1] or 0

    total_marks = academic_data[1] or 0
    obtained_marks = academic_data[0] or 0

    attendance_percentage = (
        attended * 100 / total_attendance
        if total_attendance > 0 else 0
    )

    academic_percentage = (
        obtained_marks * 100 / total_marks
        if total_marks > 0 else 0
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Attendance",
        f"{attendance_percentage:.1f}%"
    )

    col2.metric(
        "Academic Performance",
        f"{academic_percentage:.1f}%"
    )

    if total_attendance == 0 or total_marks == 0:

        st.info(
            "Your risk overview will be available once "
            "attendance and academic records are added."
        )

    else:

        if academic_percentage < 60 or attendance_percentage < 60:
            risk = "High"

        elif academic_percentage < 80 or attendance_percentage < 85:
            risk = "Medium"

        else:
            risk = "Low"

        st.write("### Academic Risk Category")

        if risk == "High":
            st.error("High Risk")

        elif risk == "Medium":
            st.warning("Medium Risk")

        else:
            st.success("Low Risk")

        st.caption(
            "This is a rule-based overview using attendance "
            "and academic percentages. It is not the "
            "Decision Tree model's prediction."
        )


# --------------------------------------------------
# ACCESS CONTROL FALLBACK
# --------------------------------------------------

else:

    st.error(
        "You do not have permission to access this page "
        "or the selected page is unavailable."
    )

    st.session_state.menu = (
        "Dashboard" if role == "admin" else "My Profile"
    )

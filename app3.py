import streamlit as st
import pandas as pd
import random
from datetime import date, timedelta
import calendar
from fpdf import FPDF

# ------------------- PAGE CONFIG -------------------
st.set_page_config(page_title="Smart Leave System - SNSCT", page_icon="🤖", layout="wide")

# ------------------- GLOBAL VARIABLES -------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "role" not in st.session_state:
    st.session_state.role = None
if "user" not in st.session_state:
    st.session_state.user = None
if "attendance" not in st.session_state:
    st.session_state.attendance = 100  # Start with full attendance

# ------------------- BACKGROUND STYLE -------------------
page_bg = """
<style>
[data-testid="stAppViewContainer"] {
background: linear-gradient(135deg, #f0f4ff 0%, #d7e1fa 100%);
}
[data-testid="stHeader"] {background: rgba(0,0,0,0);}
</style>
"""
st.markdown(page_bg, unsafe_allow_html=True)

# ------------------- RANDOM LOGO -------------------
logos = [
    "https://cdn-icons-png.flaticon.com/512/906/906175.png",
    "https://cdn-icons-png.flaticon.com/512/2920/2920322.png",
    "https://cdn-icons-png.flaticon.com/512/3135/3135715.png"
]
st.image(random.choice(logos), width=100)

# ------------------- LOGIN / SIGNUP -------------------
def login_page():
    st.title("🔐 Smart Leave Login - SNS COLLEGE OF TECHNOLOGY")
    st.markdown("### Please log in to continue")

    role = st.radio("Login as", ["Student", "Teacher"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if role == "Student" and username == "student" and password == "1234":
            st.session_state.logged_in = True
            st.session_state.role = "student"
            st.session_state.user = username
        elif role == "Teacher" and username == "teacher" and password == "admin":
            st.session_state.logged_in = True
            st.session_state.role = "teacher"
            st.session_state.user = username
        else:
            st.error("Invalid credentials! Use student/1234 or teacher/admin")

    st.markdown("---")
    st.info("🧑‍🎓 Student Login → `student / 1234`\n🧑‍🏫 Teacher Login → `teacher / admin`")

# ------------------- STUDENT DASHBOARD -------------------
def student_dashboard():
    st.title("🎓 Student Dashboard - SNS COLLEGE OF TECHNOLOGY")
    st.write(f"Welcome, **{st.session_state.user}** 👋")

    tab1, tab2, tab3 = st.tabs(["📝 Apply Leave", "📅 Calendar", "📄 Download PDF"])

    # ---- APPLY LEAVE ----
    with tab1:
        st.subheader("Apply for Leave")
        reason = st.selectbox("Reason", ["Medical", "Personal", "Other"])
        from_date = st.date_input("From Date")
        to_date = st.date_input("To Date")

        days = (to_date - from_date).days + 1
        st.metric("Current Attendance", f"{st.session_state.attendance}%")

        if st.button("Submit Leave"):
            # Simple AI-like decision
            if st.session_state.attendance > 85 or reason == "Medical":
                status = "Approved"
                color = "green"
                # Attendance drops 3% per leave day
                st.session_state.attendance = max(0, st.session_state.attendance - (3 * days))
            elif st.session_state.attendance < 60:
                status = "Rejected"
                color = "red"
            else:
                status = "Pending"
                color = "orange"

            st.markdown(f"### Decision: <span style='color:{color}'>{status}</span>", unsafe_allow_html=True)
            st.session_state.leave_status = status
            st.session_state.leave_dates = (from_date, to_date)

            # Attendance warning
            if st.session_state.attendance < 75:
                st.warning("⚠️ Your attendance is below 75%. Further leave is not recommended!")

    # ---- CALENDAR ----
    with tab2:
        st.subheader("📅 Attendance Calendar")
        today = date.today()
        year, month = today.year, today.month
        cal = calendar.Calendar()
        days_in_month = cal.itermonthdates(year, month)

        st.write(f"### {calendar.month_name[month]} {year}")
        cols = st.columns(7)

        for i, day in enumerate(days_in_month):
            col = cols[i % 7]
            if day.month == month:
                color = "#90EE90" if "leave_status" in st.session_state and st.session_state.leave_status == "Approved" and st.session_state.leave_dates[0] <= day <= st.session_state.leave_dates[1] else \
                        "#FF7F7F" if "leave_status" in st.session_state and st.session_state.leave_status == "Rejected" and st.session_state.leave_dates[0] <= day <= st.session_state.leave_dates[1] else "#F8F9FA"
                col.markdown(f"<div style='background:{color};padding:8px;border-radius:8px;text-align:center'>{day.day}</div>", unsafe_allow_html=True)

    # ---- DOWNLOAD PDF ----
    with tab3:
        st.subheader("📄 Download Leave PDF")
        if "leave_status" in st.session_state:
            if st.button("Generate Leave PDF"):
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Arial", "B", 16)
                pdf.cell(0, 10, "SNS COLLEGE OF TECHNOLOGY", ln=True, align="C")
                pdf.ln(10)
                pdf.set_font("Arial", size=12)
                pdf.cell(0, 10, f"Student Name: {st.session_state.user}", ln=True)
                pdf.cell(0, 10, f"Leave From: {st.session_state.leave_dates[0]} To: {st.session_state.leave_dates[1]}", ln=True)
                pdf.cell(0, 10, f"Status: {st.session_state.leave_status}", ln=True)
                pdf.cell(0, 10, f"Updated Attendance: {st.session_state.attendance}%", ln=True)
                pdf.output("leave_approval.pdf")

                with open("leave_approval.pdf", "rb") as file:
                    st.download_button("⬇️ Download Leave PDF", file, "leave_approval.pdf")
        else:
            st.warning("No leave record found to download.")

# ------------------- TEACHER DASHBOARD -------------------
def teacher_dashboard():
    st.title("🧑‍🏫 Teacher Dashboard - SNS COLLEGE OF TECHNOLOGY")
    st.write("View and manage student leave requests")

    dummy_data = pd.DataFrame({
        "Student": ["student1", "student2", "student3"],
        "Reason": ["Medical", "Personal", "Other"],
        "From": ["2025-10-25", "2025-10-26", "2025-10-27"],
        "To": ["2025-10-26", "2025-10-27", "2025-10-28"],
        "Status": ["Pending", "Approved", "Pending"]
    })

    edited = st.data_editor(dummy_data, num_rows="dynamic")
    st.success("Changes will be saved automatically (mock demo).")

# ------------------- MAIN -------------------
if not st.session_state.logged_in:
    login_page()
else:
    if st.session_state.role == "student":
        student_dashboard()
    else:
        teacher_dashboard()

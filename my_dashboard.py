import streamlit as st
import pandas as pd
import plotly.express as px

# Dashboard Setup
st.set_page_config(layout="wide")
st.title("💰 Fee Defaulter Dashboard")

# Initialize Session State
if 'student_data' not in st.session_state:
    st.session_state.student_data = pd.DataFrame(columns=['Student Name', 'Batch', 'Pending Amount', 'Total Fees', 'Days Late'])

# Sidebar Form
with st.sidebar:
    st.header("➕ Add New Student")
    with st.form("add_student", clear_on_submit=True):
        name = st.text_input("Student Name")
        batch = st.text_input("Batch")
        pending = st.number_input("Pending Amount", min_value=0)
        total = st.number_input("Total Fees", min_value=0)
        days = st.number_input("Days Late", min_value=0)
        if st.form_submit_button("Add Student"):
            new_df = pd.DataFrame([{'Student Name': name, 'Batch': batch, 'Pending Amount': pending, 'Total Fees': total, 'Days Late': days}])
            st.session_state.student_data = pd.concat([st.session_state.student_data, new_df], ignore_index=True)

# Data Processing
df = st.session_state.student_data.copy()
if not df.empty:
    def get_risk(row):
        if row['Pending Amount'] == 0: return 'Paid'
        if row['Days Late'] > 15: return 'High'
        if row['Days Late'] > 5: return 'Medium'
        return 'Low'
    df['Status'] = df.apply(get_risk, axis=1)

    # 💰 Top KPIs
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Students", len(df))
    c2.metric("Total Fees", f"₹{df['Total Fees'].sum():,}")
    c3.metric("Total Collected", f"₹{(df['Total Fees'] - df['Pending Amount']).sum():,}")
    c4.metric("Total Pending", f"₹{df['Pending Amount'].sum():,}")

    st.divider()

    # 📊 Charts Section
    col1, col2, col3 = st.columns(3)
    col1.plotly_chart(px.pie(df, names='Status', title="Payment Status", color='Status', 
                             color_discrete_map={'Paid':'green', 'High':'red', 'Medium':'orange', 'Low':'yellow'}), use_container_width=True)
    col2.plotly_chart(px.bar(df, x='Batch', y='Pending Amount', title="Batch-wise Defaulters"), use_container_width=True)
    col3.plotly_chart(px.line(df.sort_values('Days Late'), x='Days Late', y='Pending Amount', title="Collection Trend"), use_container_width=True)

    # 📋 Table & Risk Section
    st.subheader("📋 Student Detailed View")
    
    # Delete Option
    del_idx = st.number_input("Enter Row Index to delete", min_value=0, max_value=len(df)-1, step=1)
    if st.button("Delete Selected Student"):
        st.session_state.student_data = st.session_state.student_data.drop(del_idx).reset_index(drop=True)
        st.rerun()

    # Apply Colors
    def color_status(val):
        color = 'background-color: green; color: white' if val == 'Paid' else 'background-color: red; color: white' if val == 'High' else 'background-color: yellow; color: black' if val == 'Medium' else ''
        return color
    
    st.dataframe(df.style.map(color_status, subset=['Status']), use_container_width=True)
else:
    st.info("Add students using the sidebar to generate the dashboard.")
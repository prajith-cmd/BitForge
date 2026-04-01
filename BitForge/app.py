import streamlit as st
import pandas as pd
import plotly.express as px
import json
from database import (
    init_database, create_form, get_all_forms, 
    get_form_by_id, submit_form_data, get_all_submissions
)

st.set_page_config(
    page_title="BitForge",
    page_icon="🔨",
    layout="wide"
)

 
init_database()

st.sidebar.title("🔨 BitForge")
page = st.sidebar.selectbox("Navigate", ["Create Form", "Submit Data", "Dashboard"])

if page == "Create Form":
    st.title("Create New Form")
    
    if "fields" not in st.session_state:
        st.session_state.fields = []
    
    if st.session_state.fields:
        st.subheader("Current Fields")
        for idx, field in enumerate(st.session_state.fields):
            col1, col2, col3 = st.columns([3, 2, 1])
            with col1:
                st.write(f"• **{field['name']}**")
            with col2:
                st.write(f"Type: {field['type']}")
            with col3:
                if st.button("Remove", key=f"remove_{idx}"):
                    st.session_state.fields.pop(idx)
                    st.rerun()
        st.divider()
    
    with st.form("create_form_form"):
        form_name = st.text_input("Form Name", placeholder="e.g., Inventory Form")
        
        st.subheader("Add New Field")
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            field_name = st.text_input("Field Name", key="new_field_name", placeholder="e.g., stock")
        with col2:
            field_type = st.selectbox("Field Type", ["text", "number", "date", "select"], key="new_field_type")
        with col3:
            st.write("")  
            st.write("")  
            add_field = st.form_submit_button("Add Field")
        
        st.divider()
        submitted = st.form_submit_button("Create Form", type="primary")
        
        if add_field:
            if field_name:
                st.session_state.fields.append({
                    "name": field_name,
                    "type": field_type
                })
                st.rerun()
        
        if submitted:
            if not form_name:
                st.error("Please enter a form name")
            elif not st.session_state.fields:
                st.error("Please add at least one field")
            else:
                schema = {
                    "fields": st.session_state.fields
                }
                success = create_form(form_name, schema)
                if success:
                    st.success(f"Form '{form_name}' created successfully!")
                    st.session_state.fields = []   
                else:
                    st.error(f"Form name '{form_name}' already exists. Please choose a different name.")

elif page == "Submit Data":
    st.title("Submit Form Data")
    
    forms = get_all_forms()
    
    if not forms:
        st.info("No forms available. Please create a form first.")
    else:
        form_options = {f"{form[1]} (ID: {form[0]})": form[0] for form in forms}
        selected_form_label = st.selectbox("Select a Form", list(form_options.keys()))
        selected_form_id = form_options[selected_form_label]
        
        form_data = get_form_by_id(selected_form_id)
        if form_data:
            form_name = form_data[1]
            schema = json.loads(form_data[2])
            
            st.subheader(f"Fill {form_name}")
            
            with st.form("submit_data_form"):
                form_values = {}
                
                for field in schema["fields"]:
                    field_name = field["name"]
                    field_type = field["type"]
                    
                    if field_type == "text":
                        form_values[field_name] = st.text_input(field_name)
                    elif field_type == "number":
                        form_values[field_name] = st.number_input(field_name, value=0, step=1)
                    elif field_type == "date":
                        form_values[field_name] = st.date_input(field_name)
                    elif field_type == "select":
                        form_values[field_name] = st.text_input(field_name)
                
                submitted = st.form_submit_button("Submit", type="primary")
                
                if submitted:
                    low_stock_alert = False
                    if "stock" in form_values and isinstance(form_values["stock"], (int, float)):
                        if form_values["stock"] < 5:
                            low_stock_alert = True
                    
                    submit_form_data(selected_form_id, form_name, form_values)
                    st.success("Data submitted successfully!")
                    
                    if low_stock_alert:
                        st.warning("⚠️ **Low Stock Alert**: Stock value is less than 5!")

elif page == "Dashboard":
    st.title("Dashboard")
    
    submissions = get_all_submissions()
    
    if not submissions:
        st.info("No submissions yet. Submit some data to see the dashboard.")
    else:
        all_data = []
        for sub in submissions:
            data = json.loads(sub[3])  
            data["submission_id"] = sub[0]
            data["form_name"] = sub[2]
            data["submitted_at"] = sub[4]
            all_data.append(data)
        
        df = pd.DataFrame(all_data)
        
        st.subheader("All Submissions")
        st.dataframe(df, use_container_width=True)
        
        if "stock" in df.columns:
            st.subheader("Stock Analysis")
            
            df["stock"] = pd.to_numeric(df["stock"], errors="coerce")
            
            stock_df = df[df["stock"].notna()].copy()
            
            if not stock_df.empty:
                fig = px.bar(
                    stock_df,
                    x="submission_id",
                    y="stock",
                    title="Stock Levels by Submission",
                    labels={"submission_id": "Submission ID", "stock": "Stock Level"},
                    color="stock",
                    color_continuous_scale="RdYlGn"
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Submissions", len(stock_df))
                with col2:
                    st.metric("Average Stock", f"{stock_df['stock'].mean():.2f}")
                with col3:
                    st.metric("Min Stock", int(stock_df["stock"].min()))
                with col4:
                    st.metric("Max Stock", int(stock_df["stock"].max()))
                
                low_stock = stock_df[stock_df["stock"] < 5]
                if not low_stock.empty:
                    st.warning(f"⚠️ **Low Stock Alert**: {len(low_stock)} submission(s) have stock < 5")
                    st.dataframe(low_stock[["submission_id", "form_name", "stock", "submitted_at"]])
            else:
                st.info("No valid stock data available for charting.")
        else:
            st.info("No 'stock' field found in submissions. Create a form with a 'stock' field to see stock analysis.")

# BitForge - Technical Study Guide

## 📚 Table of Contents
1. [Project Architecture](#project-architecture)
2. [Database Design](#database-design)
3. [Code Structure](#code-structure)
4. [Function-by-Function Breakdown](#function-by-function-breakdown)
5. [Data Flow](#data-flow)
6. [Key Technical Concepts](#key-technical-concepts)
7. [Streamlit Patterns](#streamlit-patterns)
8. [SQL & Database Concepts](#sql--database-concepts)
9. [JSON Schema Pattern](#json-schema-pattern)
10. [Best Practices Demonstrated](#best-practices-demonstrated)

---

## 🏗️ Project Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    USER INTERFACE LAYER                      │
│                    (Streamlit Frontend)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Create Form  │  │ Submit Data  │  │  Dashboard   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   APPLICATION LOGIC LAYER                    │
│                        (app.py)                              │
│  • Form Creation Logic                                        │
│  • Dynamic Form Rendering                                    │
│  • Data Validation                                           │
│  • Business Rules (Low Stock Alert)                          │
│  • Data Visualization                                        │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    DATA ACCESS LAYER                         │
│                     (database.py)                            │
│  • Database Connection Management                           │
│  • CRUD Operations                                           │
│  • JSON Serialization/Deserialization                        │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                      DATA STORAGE LAYER                      │
│                    (SQLite Database)                         │
│  ┌──────────────┐              ┌──────────────┐            │
│  │   forms      │              │ submissions  │            │
│  │   table      │              │    table     │            │
│  └──────────────┘              └──────────────┘            │
└─────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

```
User Action → Streamlit UI → app.py → database.py → SQLite DB
                ↓
         Response/Data ← database.py ← SQLite DB
                ↓
         Streamlit UI displays result
```

---

## 🗄️ Database Design

### Entity Relationship Diagram

```
┌─────────────┐         ┌──────────────┐
│    forms    │         │ submissions  │
├─────────────┤         ├──────────────┤
│ id (PK)     │◄────────│ form_id (FK) │
│ form_name   │         │ id (PK)      │
│ schema_json │         │ form_name    │
│ created_at  │         │ data_json    │
└─────────────┘         │ submitted_at │
                        └──────────────┘
```

### Table Schemas

#### 1. `forms` Table
```sql
CREATE TABLE forms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Auto-incrementing primary key
    form_name TEXT NOT NULL UNIQUE,        -- Unique constraint prevents duplicates
    schema_json TEXT NOT NULL,             -- JSON string storing form structure
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP  -- Auto-timestamp
)
```

**Purpose**: Stores form definitions (metadata)
- **id**: Unique identifier (Primary Key)
- **form_name**: Human-readable name (must be unique)
- **schema_json**: JSON string containing field definitions
- **created_at**: Automatic timestamp

**Example Row**:
```
id: 1
form_name: "Inventory Form"
schema_json: '{"fields": [{"name": "product_name", "type": "text"}, {"name": "stock", "type": "number"}]}'
created_at: 2026-01-15 10:30:00
```

#### 2. `submissions` Table
```sql
CREATE TABLE submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    form_id INTEGER NOT NULL,              -- Foreign key to forms table
    form_name TEXT NOT NULL,                -- Denormalized for quick access
    data_json TEXT NOT NULL,                -- JSON string storing actual data
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (form_id) REFERENCES forms(id)  -- Referential integrity
)
```

**Purpose**: Stores actual form submissions (data)
- **id**: Unique submission identifier
- **form_id**: Links to the form definition (Foreign Key)
- **form_name**: Denormalized for performance (avoid joins)
- **data_json**: JSON string containing submitted values
- **submitted_at**: Automatic timestamp

**Example Row**:
```
id: 1
form_id: 1
form_name: "Inventory Form"
data_json: '{"product_name": "Laptop", "stock": 10, "price": 999.99}'
submitted_at: 2026-01-15 10:35:00
```

### Database Design Patterns

1. **Normalization**: Forms and submissions are separated (1-to-many relationship)
2. **Denormalization**: `form_name` stored in both tables (trade-off for query performance)
3. **JSON Storage**: Flexible schema storage (NoSQL-like flexibility in SQL database)
4. **Foreign Key Constraint**: Ensures data integrity (submission must reference valid form)

---

## 📁 Code Structure

### File Organization

```
BitForge/
├── app.py              # Main application (UI + Business Logic)
├── database.py         # Database operations (Data Access Layer)
├── requirements.txt    # Python dependencies
├── README.md           # Project documentation
└── bitforge.db         # SQLite database (created at runtime)
```

### Module Responsibilities

#### `app.py` - Main Application
- **Responsibility**: User interface, business logic, data visualization
- **Imports**: Streamlit, Pandas, Plotly, JSON, database functions
- **Key Sections**:
  1. Page configuration
  2. Database initialization
  3. Navigation logic
  4. Three main pages (Create Form, Submit Data, Dashboard)

#### `database.py` - Data Access Layer
- **Responsibility**: All database operations
- **Imports**: sqlite3, json, datetime
- **Key Functions**:
  1. Database initialization
  2. Form CRUD operations
  3. Submission CRUD operations
  4. Connection management

---

## 🔧 Function-by-Function Breakdown

### `database.py` Functions

#### 1. `init_database()`
```python
def init_database():
    """Initialize the database with required tables"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Creates tables if they don't exist
    conn.commit()
    conn.close()
```

**Purpose**: Database schema initialization
- **When called**: Once at app startup (line 18 in app.py)
- **What it does**: Creates `forms` and `submissions` tables if they don't exist
- **Key Concept**: `CREATE TABLE IF NOT EXISTS` - idempotent operation (safe to call multiple times)

**Technical Details**:
- Uses `sqlite3.connect()` to create/connect to database file
- `cursor.execute()` runs SQL DDL (Data Definition Language)
- `conn.commit()` saves changes
- `conn.close()` releases connection

#### 2. `get_connection()`
```python
def get_connection():
    """Get database connection"""
    return sqlite3.connect(DB_NAME)
```

**Purpose**: Connection factory pattern
- **Why separate function**: Reusable, consistent connection creation
- **Pattern**: Factory function (creates objects without exposing instantiation logic)

#### 3. `create_form(form_name, schema)`
```python
def create_form(form_name, schema):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO forms (form_name, schema_json) VALUES (?, ?)",
            (form_name, json.dumps(schema))
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Form name already exists
    finally:
        conn.close()
```

**Purpose**: Create a new form definition
- **Parameters**:
  - `form_name`: String (must be unique)
  - `schema`: Python dictionary (converted to JSON)
- **Returns**: `True` if successful, `False` if form name exists
- **Key Concepts**:
  - **Parameterized Queries**: `?` placeholders prevent SQL injection
  - **JSON Serialization**: `json.dumps()` converts Python dict → JSON string
  - **Exception Handling**: Catches `IntegrityError` for duplicate names
  - **Resource Management**: `finally` block ensures connection closes

**Example Call**:
```python
schema = {"fields": [{"name": "stock", "type": "number"}]}
success = create_form("Inventory", schema)
```

#### 4. `get_all_forms()`
```python
def get_all_forms():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, form_name, schema_json FROM forms ORDER BY created_at DESC")
    forms = cursor.fetchall()
    conn.close()
    return forms
```

**Purpose**: Retrieve all form definitions
- **Returns**: List of tuples `[(id, form_name, schema_json), ...]`
- **Ordering**: Most recent first (`DESC`)
- **Key Concept**: `fetchall()` retrieves all result rows

#### 5. `get_form_by_id(form_id)`
```python
def get_form_by_id(form_id):
    cursor.execute("SELECT id, form_name, schema_json FROM forms WHERE id = ?", (form_id,))
    form = cursor.fetchone()
    return form
```

**Purpose**: Get single form by ID
- **Returns**: Tuple `(id, form_name, schema_json)` or `None`
- **Key Concept**: `fetchone()` gets single row, `WHERE` clause filters

#### 6. `submit_form_data(form_id, form_name, data)`
```python
def submit_form_data(form_id, form_name, data):
    cursor.execute(
        "INSERT INTO submissions (form_id, form_name, data_json) VALUES (?, ?, ?)",
        (form_id, form_name, json.dumps(data))
    )
    conn.commit()
```

**Purpose**: Store form submission
- **Parameters**:
  - `form_id`: Links to form definition
  - `form_name`: Denormalized for quick access
  - `data`: Python dictionary (converted to JSON)
- **Key Concept**: Stores actual user input data

#### 7. `get_all_submissions()`
```python
def get_all_submissions():
    cursor.execute("""
        SELECT id, form_id, form_name, data_json, submitted_at 
        FROM submissions 
        ORDER BY submitted_at DESC
    """)
    return cursor.fetchall()
```

**Purpose**: Get all submissions for dashboard
- **Returns**: List of tuples with all submission data
- **Use Case**: Dashboard displays all submissions

---

### `app.py` Key Sections

#### 1. Imports and Configuration
```python
import streamlit as st
import pandas as pd
import plotly.express as px
import json
from database import (...)
```

**Explanation**:
- `streamlit`: Web framework for UI
- `pandas`: Data manipulation (DataFrames)
- `plotly.express`: Chart creation
- `json`: JSON parsing
- `database`: Custom module with DB functions

#### 2. Page Configuration
```python
st.set_page_config(
    page_title="BitForge",
    page_icon="🔨",
    layout="wide"
)
```

**Purpose**: Sets Streamlit app metadata
- `layout="wide"`: Uses full screen width

#### 3. Navigation System
```python
page = st.sidebar.selectbox("Navigate", ["Create Form", "Submit Data", "Dashboard"])
```

**Pattern**: Single-page app with conditional rendering
- `st.sidebar`: Persistent sidebar navigation
- `selectbox`: Dropdown menu
- Conditional blocks (`if/elif`) show different content

#### 4. Session State Pattern
```python
if "fields" not in st.session_state:
    st.session_state.fields = []
```

**Purpose**: Persist data across Streamlit reruns
- **Problem**: Streamlit reruns script on every interaction (stateless)
- **Solution**: `st.session_state` maintains state between reruns
- **Use Case**: Store fields list while building form

**Key Concept**: Streamlit's execution model
- Script runs top-to-bottom on every interaction
- Session state preserves data between runs
- `st.rerun()` triggers script rerun

#### 5. Form Creation Logic

**Step 1: Display Existing Fields**
```python
if st.session_state.fields:
    for idx, field in enumerate(st.session_state.fields):
        if st.button("Remove", key=f"remove_{idx}"):
            st.session_state.fields.pop(idx)
            st.rerun()
```

**Explanation**:
- `enumerate()`: Gets index and value
- `st.button()`: Creates clickable button
- `key`: Unique identifier (required for buttons in loops)
- `pop(idx)`: Removes item from list
- `st.rerun()`: Refreshes page

**Step 2: Add New Field**
```python
with st.form("create_form_form"):
    field_name = st.text_input("Field Name", key="new_field_name")
    field_type = st.selectbox("Field Type", ["text", "number", "date", "select"])
    add_field = st.form_submit_button("Add Field")
    
    if add_field:
        st.session_state.fields.append({"name": field_name, "type": field_type})
        st.rerun()
```

**Explanation**:
- `st.form()`: Groups inputs together (submits all at once)
- `st.form_submit_button()`: Only submits when clicked
- `append()`: Adds to list
- Dictionary structure: `{"name": "...", "type": "..."}`

**Step 3: Create Form**
```python
submitted = st.form_submit_button("Create Form", type="primary")
if submitted:
    schema = {"fields": st.session_state.fields}
    success = create_form(form_name, schema)
```

**Explanation**:
- `type="primary"`: Highlights button
- Creates schema dictionary
- Calls database function
- Handles success/error

#### 6. Dynamic Form Rendering
```python
form_data = get_form_by_id(selected_form_id)
schema = json.loads(form_data[2])  # Parse JSON string

for field in schema["fields"]:
    field_name = field["name"]
    field_type = field["type"]
    
    if field_type == "text":
        form_values[field_name] = st.text_input(field_name)
    elif field_type == "number":
        form_values[field_name] = st.number_input(field_name, value=0, step=1)
    # ... more types
```

**Pattern**: Schema-driven UI generation
- **Key Concept**: Form structure stored in database, UI generated dynamically
- **Benefits**: No hardcoded forms, flexible
- **Process**:
  1. Load schema from database
  2. Parse JSON string → Python dict
  3. Loop through fields
  4. Render appropriate input based on type
  5. Collect values in dictionary

#### 7. Low Stock Alert Logic
```python
low_stock_alert = False
if "stock" in form_values and isinstance(form_values["stock"], (int, float)):
    if form_values["stock"] < 5:
        low_stock_alert = True

if low_stock_alert:
    st.warning("⚠️ **Low Stock Alert**: Stock value is less than 5!")
```

**Explanation**:
- **Conditional Check**: Field name must be "stock"
- **Type Check**: `isinstance()` ensures numeric value
- **Business Rule**: Value < 5 triggers alert
- **UI Feedback**: `st.warning()` displays alert

**Key Concepts**:
- Dictionary membership: `"stock" in form_values`
- Type checking: `isinstance()`
- Business logic: Encapsulates rule

#### 8. Dashboard Data Processing
```python
all_data = []
for sub in submissions:
    data = json.loads(sub[3])  # Parse JSON string
    data["submission_id"] = sub[0]  # Add metadata
    data["form_name"] = sub[2]
    data["submitted_at"] = sub[4]
    all_data.append(data)

df = pd.DataFrame(all_data)
```

**Pattern**: Data transformation pipeline
- **Step 1**: Loop through raw database rows
- **Step 2**: Parse JSON string → Python dict
- **Step 3**: Add metadata (id, form_name, timestamp)
- **Step 4**: Append to list
- **Step 5**: Convert to Pandas DataFrame

**Why DataFrame?**:
- Easy data manipulation
- Built-in visualization support
- Handles missing data gracefully

#### 9. Data Visualization
```python
df["stock"] = pd.to_numeric(df["stock"], errors="coerce")
stock_df = df[df["stock"].notna()].copy()

fig = px.bar(
    stock_df,
    x="submission_id",
    y="stock",
    title="Stock Levels by Submission",
    color="stock",
    color_continuous_scale="RdYlGn"
)
st.plotly_chart(fig, use_container_width=True)
```

**Explanation**:
- **Type Conversion**: `pd.to_numeric()` converts to numbers, `errors="coerce"` handles invalid values
- **Filtering**: `df[df["stock"].notna()]` removes NaN values
- **Chart Creation**: Plotly Express creates interactive bar chart
- **Color Mapping**: `color_continuous_scale` maps values to colors (red-yellow-green)

**Key Concepts**:
- Data cleaning: Handle invalid/missing data
- Visualization: Transform data → visual representation
- Interactive charts: Plotly provides zoom, hover, etc.

#### 10. Summary Statistics
```python
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Submissions", len(stock_df))
with col2:
    st.metric("Average Stock", f"{stock_df['stock'].mean():.2f}")
```

**Pattern**: Layout with columns
- `st.columns(4)`: Creates 4 equal-width columns
- `st.metric()`: Displays key-value pair with formatting
- Pandas aggregation: `.mean()`, `.min()`, `.max()`

---

## 🔄 Data Flow

### Form Creation Flow

```
User Input (Form Name + Fields)
    ↓
Session State (temporary storage)
    ↓
"Create Form" Button Clicked
    ↓
Validation (check form_name and fields)
    ↓
Schema Dictionary Creation
    ↓
json.dumps() → JSON String
    ↓
database.create_form() → SQL INSERT
    ↓
SQLite Database (forms table)
    ↓
Success Message Displayed
```

### Form Submission Flow

```
User Selects Form
    ↓
database.get_form_by_id() → SQL SELECT
    ↓
JSON String Retrieved
    ↓
json.loads() → Python Dictionary
    ↓
Dynamic Form Rendered (based on schema)
    ↓
User Fills Form
    ↓
Form Values Collected (Python dict)
    ↓
Low Stock Check (if "stock" field exists)
    ↓
json.dumps() → JSON String
    ↓
database.submit_form_data() → SQL INSERT
    ↓
SQLite Database (submissions table)
    ↓
Success Message + Alert (if applicable)
```

### Dashboard Flow

```
Page Load
    ↓
database.get_all_submissions() → SQL SELECT
    ↓
List of Tuples Retrieved
    ↓
Loop Through Submissions
    ↓
json.loads() → Parse Each data_json
    ↓
Add Metadata (id, form_name, timestamp)
    ↓
List of Dictionaries
    ↓
pd.DataFrame() → Convert to DataFrame
    ↓
Data Cleaning (type conversion, filtering)
    ↓
Display Table (st.dataframe)
    ↓
Create Chart (Plotly)
    ↓
Calculate Statistics (mean, min, max)
    ↓
Display Metrics and Alerts
```

---

## 🎓 Key Technical Concepts

### 1. Separation of Concerns
- **UI Layer** (`app.py`): Presentation and user interaction
- **Data Layer** (`database.py`): Database operations
- **Benefits**: Maintainability, testability, reusability

### 2. JSON Schema Pattern
- **Problem**: Need flexible, dynamic form structures
- **Solution**: Store schema as JSON string in database
- **Benefits**: 
  - No schema changes needed for new forms
  - Easy to extend (add new field types)
  - Human-readable

### 3. Dynamic UI Generation
- **Pattern**: Schema-driven rendering
- **Process**: Database → Schema → UI Components
- **Benefits**: Single codebase handles all forms

### 4. Session State Management
- **Problem**: Streamlit is stateless (reruns on every interaction)
- **Solution**: `st.session_state` persists data
- **Use Case**: Building form fields list incrementally

### 5. Parameterized Queries
```python
cursor.execute("INSERT INTO forms (form_name) VALUES (?)", (form_name,))
```
- **Why**: Prevents SQL injection attacks
- **How**: `?` is placeholder, values passed separately
- **Security**: User input never directly in SQL string

### 6. Exception Handling
```python
try:
    # Database operation
except sqlite3.IntegrityError:
    # Handle duplicate
finally:
    # Cleanup (close connection)
```
- **Purpose**: Graceful error handling
- **Pattern**: Try-except-finally
- **Benefit**: App doesn't crash on errors

### 7. Data Type Conversion
```python
df["stock"] = pd.to_numeric(df["stock"], errors="coerce")
```
- **Why**: JSON stores numbers as strings sometimes
- **How**: Convert to numeric, handle errors gracefully
- **Result**: Can perform mathematical operations

### 8. Conditional Rendering
```python
if "stock" in df.columns:
    # Show stock chart
else:
    # Show message
```
- **Pattern**: Check data availability before rendering
- **Benefit**: Prevents errors, better UX

---

## 🎨 Streamlit Patterns

### 1. Page Navigation
```python
page = st.sidebar.selectbox("Navigate", ["Page1", "Page2"])
if page == "Page1":
    # Page 1 content
elif page == "Page2":
    # Page 2 content
```
- **Pattern**: Single script, conditional rendering
- **Alternative**: Multi-page apps (separate files)

### 2. Form Handling
```python
with st.form("my_form"):
    name = st.text_input("Name")
    submitted = st.form_submit_button("Submit")
    if submitted:
        # Process data
```
- **Why**: Groups inputs, submits together
- **Benefit**: Prevents partial submissions

### 3. Layout Management
```python
col1, col2, col3 = st.columns(3)
with col1:
    st.write("Column 1")
with col2:
    st.write("Column 2")
```
- **Purpose**: Create multi-column layouts
- **Use Case**: Side-by-side content

### 4. State Management
```python
if "key" not in st.session_state:
    st.session_state.key = initial_value
```
- **Pattern**: Initialize if not exists
- **Use Case**: Persistent data across reruns

### 5. Rerun Control
```python
if st.button("Action"):
    # Modify state
    st.rerun()  # Refresh page
```
- **Purpose**: Update UI after state change
- **When**: After modifying session state

---

## 💾 SQL & Database Concepts

### 1. Primary Keys
```sql
id INTEGER PRIMARY KEY AUTOINCREMENT
```
- **Purpose**: Unique identifier for each row
- **AUTOINCREMENT**: Automatically generates next number
- **Benefit**: No manual ID management

### 2. Foreign Keys
```sql
FOREIGN KEY (form_id) REFERENCES forms(id)
```
- **Purpose**: Links tables, maintains referential integrity
- **Benefit**: Prevents orphaned records (submission without form)
- **Constraint**: Can't delete form if submissions exist (without CASCADE)

### 3. UNIQUE Constraint
```sql
form_name TEXT NOT NULL UNIQUE
```
- **Purpose**: Prevents duplicate form names
- **Benefit**: Data integrity
- **Error**: `IntegrityError` if duplicate attempted

### 4. Timestamps
```sql
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
```
- **Purpose**: Automatic timestamp on insert
- **Benefit**: Tracks when records created
- **Use Case**: Ordering, auditing

### 5. Parameterized Queries
```python
cursor.execute("SELECT * FROM forms WHERE id = ?", (form_id,))
```
- **Security**: Prevents SQL injection
- **Syntax**: `?` placeholder, tuple of values
- **Note**: Comma in `(form_id,)` makes it a tuple (not parentheses)

### 6. Connection Management
```python
conn = sqlite3.connect(DB_NAME)
try:
    # Operations
finally:
    conn.close()
```
- **Pattern**: Always close connections
- **Why**: Prevents resource leaks
- **Best Practice**: Use `finally` to ensure cleanup

---

## 📋 JSON Schema Pattern

### Schema Structure
```json
{
  "fields": [
    {"name": "product_name", "type": "text"},
    {"name": "stock", "type": "number"},
    {"name": "price", "type": "number"}
  ]
}
```

### Serialization (Python → JSON String)
```python
schema = {"fields": [...]}
json_string = json.dumps(schema)  # Python dict → JSON string
# Store in database
```

### Deserialization (JSON String → Python)
```python
json_string = '{"fields": [...]}'
schema = json.loads(json_string)  # JSON string → Python dict
# Use in code
```

### Why This Pattern?
1. **Flexibility**: Add new fields without schema changes
2. **Simplicity**: Single table stores all form types
3. **Extensibility**: Easy to add new field types
4. **Portability**: JSON is universal format

### Trade-offs
- **Pros**: Flexible, easy to extend
- **Cons**: No type enforcement at database level, harder to query specific fields

---

## ✅ Best Practices Demonstrated

### 1. **Separation of Concerns**
- UI logic separate from database logic
- Each module has single responsibility

### 2. **Error Handling**
- Try-except blocks for database operations
- User-friendly error messages

### 3. **Resource Management**
- Always close database connections
- Use `finally` blocks

### 4. **Security**
- Parameterized queries (SQL injection prevention)
- Input validation

### 5. **Code Organization**
- Functions for reusable operations
- Clear naming conventions
- Comments/docstrings

### 6. **User Experience**
- Loading states
- Success/error messages
- Conditional rendering (show relevant content)

### 7. **Data Validation**
- Check for required fields
- Type checking (low stock alert)
- Handle missing data gracefully

### 8. **Performance**
- Denormalization (form_name in submissions)
- Efficient queries (only select needed columns)
- Indexed primary keys

---

## 🔍 Study Questions

1. **Why is the form schema stored as JSON instead of separate tables?**
   - Answer: Flexibility - allows dynamic forms without schema changes

2. **What happens if you try to create a form with a duplicate name?**
   - Answer: `IntegrityError` caught, returns `False`, shows error message

3. **Why is `form_name` stored in both `forms` and `submissions` tables?**
   - Answer: Denormalization - avoids JOIN for better query performance

4. **How does Streamlit maintain state between reruns?**
   - Answer: `st.session_state` dictionary persists across reruns

5. **What prevents SQL injection in this code?**
   - Answer: Parameterized queries using `?` placeholders

6. **Why convert stock to numeric before charting?**
   - Answer: JSON may store as string, numeric needed for math operations

7. **What's the purpose of `st.rerun()`?**
   - Answer: Triggers script rerun to update UI after state change

8. **How does the low stock alert work?**
   - Answer: Checks if "stock" field exists, validates type, compares value to 5

---

## 🚀 Extension Ideas

1. **Add form editing**: Modify existing forms
2. **Form validation**: Required fields, min/max values
3. **User authentication**: Login system
4. **Export data**: CSV/Excel download
5. **Form templates**: Pre-built form structures
6. **Advanced charts**: Line charts, pie charts
7. **Search/filter**: Filter submissions by form or date
8. **Bulk operations**: Delete multiple submissions

---

## 📖 Additional Resources

- **Streamlit Docs**: https://docs.streamlit.io
- **SQLite Tutorial**: https://www.sqlitetutorial.net
- **Pandas Docs**: https://pandas.pydata.org/docs
- **Plotly Docs**: https://plotly.com/python
- **JSON Specification**: https://www.json.org

---

**End of Technical Study Guide**

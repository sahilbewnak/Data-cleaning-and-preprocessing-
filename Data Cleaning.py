import pandas as pd
import numpy as np
import os
from tkinter import Tk, filedialog
from tabulate import tabulate  # for pretty tables

# ===============================
# 1. Choose File Interactively
# ===============================
Tk().withdraw()  # hide the root tkinter window
print("📂 Please select your 'netflix_raw_dataset.csv' file...")
file_path = filedialog.askopenfilename(
    title="Select Netflix Raw Dataset",
    filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
)

if not file_path:
    print("❌ No file selected. Exiting.")
    exit()

print(f"✅ File selected: {file_path}")

# ===============================
# 2. Load Dataset
# ===============================
df = pd.read_csv(file_path)

# ===============================
# 3. Handle Missing Values
# ===============================
if ' RATING' in df.columns and df[' RATING'].isnull().sum() > 0:
    df[' RATING'] = df[' RATING'].fillna(df[' RATING'].mode()[0])

if ' Country' in df.columns:
    df[' Country'] = df[' Country'].fillna("Unknown")

if 'Director ' in df.columns:
    df['Director '] = df['Director '].fillna("Not Available")

if ' Cast' in df.columns:
    df[' Cast'] = df[' Cast'].fillna("Not Available")

if ' Date Added ' in df.columns:
    df[' Date Added '] = df[' Date Added '].fillna("01-01-2000")

# ===============================
# 4. Remove Duplicates
# ===============================
before_dup = df.shape[0]
df = df.drop_duplicates()
after_dup = df.shape[0]

# ===============================
# 5. Standardize Text Values
# ===============================
if ' TYPE' in df.columns:
    df[' TYPE'] = df[' TYPE'].astype(str).str.strip().str.lower().replace({
        'movie': 'Movie',
        'tv show': 'TV Show'
    })

if ' Country' in df.columns:
    df[' Country'] = (
        df[' Country']
        .astype(str)
        .str.strip()
        .str.title()
        .replace({
            'Us': 'USA',
            'Usa': 'USA',
            'United States': 'USA',
            'Uk': 'UK',
            'United Kingdom': 'UK',
            ' Canada': 'Canada'
        })
    )

if ' RATING' in df.columns:
    df[' RATING'] = df[' RATING'].astype(str).str.strip().str.upper()

# ===============================
# 6. Convert Date Formats
# ===============================
if ' Date Added ' in df.columns:
    df[' Date Added '] = pd.to_datetime(
        df[' Date Added '], errors='coerce', dayfirst=True
    )
    df[' Date Added '] = df[' Date Added '].fillna(pd.to_datetime("2000-01-01"))

# ===============================
# 7. Rename Columns
# ===============================
df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

# ===============================
# 8. Fix Data Types
# ===============================
if 'release_year' in df.columns:
    df['release_year'] = df['release_year'].astype(int)

# ===============================
# 9. Save Cleaned Dataset
# ===============================
folder = os.path.dirname(file_path)
cleaned_path = os.path.join(folder, "netflix_cleaned_dataset.csv")
df.to_csv(cleaned_path, index=False)

# ===============================
# 10. Display All Outputs in Tables
# ===============================

# Missing Values Table
missing_table = pd.DataFrame({
    "Column": df.columns,
    "Missing Values": df.isnull().sum().values
})

# Duplicate Info Table
dup_table = pd.DataFrame({
    "Description": ["Rows before duplicate removal", "Rows after duplicate removal"],
    "Count": [before_dup, after_dup]
})

# Data Cleaning Summary Table
summary_table = pd.DataFrame({
    "Description": ["Cleaned dataset path"],
    "Details": [cleaned_path]
})

print("\n📊 Missing Values Table:")
print(tabulate(missing_table, headers='keys', tablefmt='grid', showindex=False))

print("\n📊 Duplicate Removal Summary:")
print(tabulate(dup_table, headers='keys', tablefmt='grid', showindex=False))

print("\n📊 Cleaned Dataset Info:")
print(tabulate(summary_table, headers='keys', tablefmt='grid', showindex=False))

print("\n📊 Sample Cleaned Table (first 15 rows):")
print(tabulate(df.head(15), headers='keys', tablefmt='grid', showindex=False))

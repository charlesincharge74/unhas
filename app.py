{\rtf1\ansi\ansicpg1252\cocoartf2868
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww11520\viewh8400\viewkind0
\pard\tx566\tx1133\tx1700\tx2267\tx2834\tx3401\tx3968\tx4535\tx5102\tx5669\tx6236\tx6803\pardirnatural\partightenfactor0

\f0\fs24 \cf0 import streamlit as st\
import pandas as pd\
import re\
import io\
\
st.set_page_config(page_title="Data Processor", layout="wide")\
st.title("File Processing Tool")\
\
# Uploaders\
file_a = st.file_uploader("Upload Main Data File (Excel/CSV)", type=["xlsx", "csv"])\
file_b = st.file_uploader("Upload Reference/Code File (Excel/CSV)", type=["xlsx", "csv"])\
\
def find_header_row(df, keyword):\
    """Finds the first row containing a specific keyword to set as header."""\
    for i, row in df.iterrows():\
        if row.astype(str).str.contains(keyword, case=False).any():\
            return i\
    return 0\
\
def clean_airport_name(text):\
    if pd.isna(text): return ""\
    # Regex to handle 'Name Pax on/off' or simple 'Name'\
    match = re.search(r'^(.*?)\\s+Pax (?:on|off):', str(text), re.IGNORECASE)\
    return match.group(1).strip() if match else str(text).strip()\
\
if file_a and file_b:\
    try:\
        # Load Reference File (e.g., Airport Codes)\
        if file_b.name.endswith('.xlsx'):\
            ref_df_raw = pd.read_excel(file_b, sheet_name=None)\
            # Pick the first sheet or one containing 'Active'\
            sheet_name = next((s for s in ref_df_raw.keys() if 'Active' in s), list(ref_df_raw.keys())[0])\
            ref_df = ref_df_raw[sheet_name]\
        else:\
            ref_df = pd.read_csv(file_b, encoding='latin-1')\
        \
        # Reset header for Reference File\
        h_idx_ref = find_header_row(ref_df, "Latitude")\
        ref_df.columns = ref_df.iloc[h_idx_ref]\
        ref_df = ref_df.iloc[h_idx_ref+1:].reset_index(drop=True)\
\
        # Load Main Data File (e.g., DFS)\
        if file_a.name.endswith('.xlsx'):\
            main_df_raw = pd.read_excel(file_a, sheet_name=None)\
            sheet_name_main = next((s for s in main_df_raw.keys() if 'time' in s.lower()), list(main_df_raw.keys())[0])\
            main_df = main_df_raw[sheet_name_main]\
        else:\
            main_df = pd.read_csv(file_a, encoding='latin-1')\
\
        # Reset header for Main File\
        h_idx_main = find_header_row(main_df, "From")\
        main_df.columns = main_df.iloc[h_idx_main]\
        main_df = main_df.iloc[h_idx_main+1:].reset_index(drop=True)\
\
        # Extraction Logic\
        airports = set()\
        for col in ['From', 'To']:\
            if col in main_df.columns:\
                extracted = main_df[col].apply(clean_airport_name).unique()\
                airports.update([a for a in extracted if a])\
        \
        # Coordinate Mapping\
        results = []\
        ref_df['Name_Match'] = ref_df['Name'].astype(str).str.strip().str.upper()\
        \
        for name in sorted(list(airports)):\
            match = ref_df[ref_df['Name_Match'] == name.upper()]\
            if not match.empty:\
                results.append(\{\
                    'Name': name,\
                    'Latitude': match.iloc[0]['Latitude'],\
                    'Longitude': match.iloc[0]['Longitude']\
                \})\
        \
        output_df = pd.DataFrame(results)\
        st.success("Processing Complete")\
        st.dataframe(output_df)\
\
        csv = output_df.to_csv(index=False).encode('utf-8')\
        st.download_button("Download Result.csv", data=csv, file_name="result.csv", mime="text/csv")\
\
    except Exception as e:\
        st.error(f"Error: \{e\}")\
        st.info("Check if your file headers match the expected names (Name, Latitude, From, To).")}
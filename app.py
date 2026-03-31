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
st.title("UNHAS DFS to Airport List Generator")\
st.write("Upload your DFS and Airport Code files to generate tomorrow's flight list.")\
\
# File Uploaders\
dfs_file = st.file_uploader("Upload DFS.xlsx", type=["xlsx", "csv"])\
airport_db_file = st.file_uploader("Upload Airport Code.xlsx", type=["xlsx", "csv"])\
\
def extract_airport_name(text):\
    """Extracts airport name from 'Name Pax on: X' format."""\
    if pd.isna(text): return None\
    match = re.search(r'^(.*?)\\s+Pax (?:on|off):', str(text))\
    return match.group(1).strip() if match else str(text).strip()\
\
if dfs_file and airport_db_file:\
    try:\
        # Load Airport Database (Assumes "Active Airports" sheet or CSV)\
        if airport_db_file.name.endswith('.xlsx'):\
            db_df = pd.read_excel(airport_db_file, sheet_name='Active Airports', skiprows=2)\
        else:\
            db_df = pd.read_csv(airport_db_file, skiprows=2)\
            \
        # Load DFS (Assumes "Flight Details by dep time" sheet or CSV)\
        if dfs_file.name.endswith('.xlsx'):\
            dfs_df = pd.read_excel(dfs_file, sheet_name='Flight Details by dep time', skiprows=8)\
        else:\
            dfs_df = pd.read_csv(dfs_file, skiprows=8)\
\
        # Extract Unique Airports\
        airports_from = dfs_df['From'].apply(extract_airport_name).unique()\
        airports_to = dfs_df['To'].apply(extract_airport_name).unique()\
        unique_airports = sorted(list(set(airports_from) | set(airports_to)))\
\
        # Create Result DataFrame\
        results = []\
        db_df['Name_Clean'] = db_df['Name'].str.strip().str.upper()\
        \
        for name in unique_airports:\
            match = db_df[db_df['Name_Clean'] == name.upper()]\
            if not match.empty:\
                results.append(\{\
                    'Name': name,\
                    'Latitude': match.iloc[0]['Latitude'],\
                    'Longitude': match.iloc[0]['Longitude']\
                \})\
            else:\
                st.warning(f"Coordinates not found for: \{name\}")\
\
        final_df = pd.DataFrame(results)\
\
        # Ensure Juba is at the top if it exists\
        if 'Juba' in final_df['Name'].values:\
            juba = final_df[final_df['Name'] == 'Juba']\
            others = final_df[final_df['Name'] != 'Juba'].sort_values('Name')\
            final_df = pd.concat([juba, others])\
\
        st.success("Successfully processed!")\
        st.dataframe(final_df)\
\
        # Download Button\
        csv = final_df.to_csv(index=False).encode('utf-8')\
        st.download_button("Download Result.csv", data=csv, file_name="Result.csv", mime="text/csv")\
\
    except Exception as e:\
        st.error(f"Error processing files: \{e\}")}
import streamlit as st
import sqlite3
import datetime
import os
import pandas as pd
from streamlit_js_eval import get_geolocation
from reportlab.pdfgen import canvas

from blockchain import generate_hash, get_last_hash, verify_chain
from database import create_table


# -------------------------------
# CREATE DATABASE TABLES
# -------------------------------
create_table()


# -------------------------------
# CREATE UPLOAD FOLDER
# -------------------------------
UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# -------------------------------
# PDF EXPORT FUNCTION
# -------------------------------
def export_pdf():

    conn = sqlite3.connect("digital_mb.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT engineer, work, quantity, gps, timestamp 
    FROM measurements
    """)

    rows = cursor.fetchall()

    conn.close()

    file_name = "measurement_report.pdf"

    c = canvas.Canvas(file_name)

    y = 800

    c.drawString(50, 820, "Digital Measurement Book Report")

    for row in rows:

        text = f"Engineer: {row[0]} | Work: {row[1]} | Qty: {row[2]} | GPS: {row[3]} | Time: {row[4]}"

        c.drawString(50, y, text)

        y -= 20

    c.save()

    return file_name


# -------------------------------
# PAGE TITLE
# -------------------------------
st.title("Digital Measurement Book")


# -------------------------------
# ENGINEER INPUT
# -------------------------------
engineer = st.text_input("Engineer Name")

work = st.text_input("Work Description")

quantity = st.number_input("Quantity", min_value=0.0)


# -------------------------------
# AUTO GPS LOCATION
# -------------------------------
st.subheader("Auto GPS Location")

location = get_geolocation()

gps = ""

if location:

    lat = location["coords"]["latitude"]
    lon = location["coords"]["longitude"]

    gps = f"{lat},{lon}"

    st.success(f"GPS Detected: {gps}")

else:

    st.warning("Allow location access to capture GPS")


# -------------------------------
# CAMERA INPUT
# -------------------------------
photo = st.camera_input("Take Work Photo")

if photo is not None:

    st.image(photo, caption="Captured Work Photo")


# -------------------------------
# SUBMIT MEASUREMENT
# -------------------------------
if st.button("Submit Measurement"):

    if engineer == "" or work == "":

        st.error("Please fill all required fields")

    else:

        timestamp = str(datetime.datetime.now())

        previous_hash = get_last_hash()

        photo_filename = None

        if photo is not None:

            photo_filename = photo.name

            file_path = os.path.join(UPLOAD_FOLDER, photo_filename)

            with open(file_path, "wb") as f:
                f.write(photo.getbuffer())


        # Create blockchain data
        data = engineer + work + str(quantity) + gps + timestamp + previous_hash

        current_hash = generate_hash(data)


        # Store record
        conn = sqlite3.connect("digital_mb.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO measurements
        (engineer, work, quantity, gps, photo, timestamp, previous_hash, hash)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (engineer, work, quantity, gps, photo_filename, timestamp, previous_hash, current_hash))

        conn.commit()
        conn.close()

        st.success("Measurement Recorded Successfully")


# -------------------------------
# BLOCKCHAIN VERIFICATION
# -------------------------------
st.subheader("Blockchain Status")

if verify_chain():

    st.success("Blockchain Integrity Verified")

else:

    st.error("Blockchain Tampering Detected!")


# -------------------------------
# LOCATION MAP
# -------------------------------
st.subheader("Work Location Map")

if gps != "":

    try:

        lat, lon = map(float, gps.split(","))

        map_data = pd.DataFrame({
            "lat": [lat],
            "lon": [lon]
        })

        st.map(map_data)

    except:
        pass


# -------------------------------
# DASHBOARD
# -------------------------------
st.subheader("Measurement Dashboard")

conn = sqlite3.connect("digital_mb.db")

df = pd.read_sql_query(
    "SELECT engineer, work, quantity, gps, timestamp FROM measurements",
    conn
)

st.dataframe(df)

conn.close()


# -------------------------------
# PDF EXPORT
# -------------------------------
st.subheader("Export Measurement Report")

if st.button("Generate PDF Report"):

    file = export_pdf()

    with open(file, "rb") as f:

        st.download_button(
            label="Download PDF",
            data=f,
            file_name="measurement_report.pdf",
            mime="application/pdf"
        )
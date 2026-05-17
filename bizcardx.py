import streamlit as st
import easyocr
import numpy as np
import re
import pymysql
import pandas as pd
from PIL import Image


st.set_page_config(page_title="BizCardX", layout="wide")
st.title("BizCardX Business Card Data Extraction App")
st.write("Upload a business card image and extract details using OCR.")

@st.cache_resource
def load_reader():
    return easyocr.Reader(['en'], gpu=False)
reader = load_reader()

uploaded_file = st.file_uploader("Upload a Business Card Image", type=["png", "jpg", "jpeg"])
if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Business Card", width="stretch")
    image_np = np.array(image)
    results = reader.readtext(image_np)
    extracted_text = " ".join([text for (_, text, _) in results])
    # normalize spacing
    extracted_text = re.sub(r'\s+', ' ', extracted_text)
    extracted_text = re.sub(r'www\s+', 'www.', extracted_text)
    # fix email spacing issues
    extracted_text = re.sub(r'\s+com\b', '.com', extracted_text)
    extracted_text = re.sub(r'\s+org\b', '.org', extracted_text)
    extracted_text = re.sub(r'\s+net\b', '.net', extracted_text)
    # fix spacing around symbols
    extracted_text = re.sub(r'\s+@\s+', '@', extracted_text)
    extracted_text = re.sub(r'\s+\.\s+', '.', extracted_text)
    st.text_area("Extracted Text", extracted_text, height=200)

   # Email Extraction
    email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', extracted_text)
    if email_match:
          email = email_match.group()
    else:
          email = "Not Found"
    st.text_input("Email", email, key="email")

   # Phone Number Extraction       
    phone_match = re.search(r'(\+?\d[\d\s\-]{9,14}\d)', extracted_text)
    if phone_match:
        phone = phone_match.group()
    else:
        phone = "Not Found"
    st.text_input("Phone", phone, key="phone")

    # Website/URL Extraction
    website_match = re.search(r'(https?://\S+|www\.\S+|(?<!@)\b[a-zA-Z0-9-]+\.(com|in|org|net|co)\b)', extracted_text)
    if website_match:
         website = website_match.group()
    else:
         website = 'Not Found'
    st.text_input("Website", website, key="website")

    # Pincode Extraction
    pincode_match = re.search(r'(zip|pin|postal)\s*code?\s*[:\-]?\s*(\d{4,6})', extracted_text, re.I)
    if pincode_match:
         pincode = pincode_match.group(2)
    else:
         pincode = "Not Found"
    st.text_input("Pincode", pincode, key="pincode")

    # Name, Designation & Company Extraction
    lines = [text for (_, text, _) in results]

    name = "Not Found"
    designation = "Not Found"
    company = "Not Found"

    designation_keywords = ["designer","manager","engineer","developer","analyst","director","ceo"]
    company_keywords = ["studio","company","pvt","ltd","corp","solutions","art","tech"]

    

    for line in lines:
         l = line.lower()

         if "@" in l or any(c.isdigit() for c in l) or any(word in l for word in ["www", "http", "zip", "pin", "postal"]):
            continue


         if name == "Not Found":
              name = line.title()

         if designation == "Not Found" and any(word in l for word in designation_keywords):
              designation = line.title()
         
         if company == "Not Found" and any(word in l for word in company_keywords):
              company = line.title()

    st.text_input("Name", name, key="name")
    st.text_input("Designation", designation, key="designation")
    st.text_input("Company", company, key="company")

# Connect to MySQL

def bizcard_table():
    connection = None
    try:
        # Connect without DB first
        connection = pymysql.connect(
            host="localhost",
            user="root",
            password="aarthi",
            port=3306
        )

        cursor = connection.cursor()

        # Create DB
        cursor.execute("CREATE DATABASE IF NOT EXISTS bizcardx")
        cursor.execute("USE bizcardx")

        # Create Table
        create_query = """CREATE TABLE IF NOT EXISTS business_cards(
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100),
            designation VARCHAR(100),
            company VARCHAR(150),
            email VARCHAR(150),
            phone VARCHAR(50),
            website VARCHAR(150),
            pincode VARCHAR(20),
            image LONGBLOB
        )
        """
        cursor.execute(create_query)
        connection.commit()

        print("Database & Table created successfully")

    except Exception as e:
        print("Error creating DB/Table:", e)

    finally:
        if connection:
            connection.close()


def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="aarthi",
        database="bizcardx",
        port=3306,
        cursorclass=pymysql.cursors.DictCursor
    )


if st.button("Save to Database"):
    conn = get_connection()
    cursor = conn.cursor()

    insert_query = """
    INSERT INTO business_cards
    (name, designation, company, email, phone, website, pincode)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    cursor.execute(insert_query, (name, designation, company, email, phone, website, pincode))
    conn.commit()
    conn.close()

    st.success("Data saved successfully!")


def fetch_all_cards():
     conn = get_connection()
     cursor = conn.cursor()
     cursor.execute("SELECT * FROM business_cards")
     data = cursor.fetchall()
     conn.close()
     return data

st.subheader("Saved Business Cards")
cards = fetch_all_cards()
if cards:
     df = pd.DataFrame(cards)
     st.dataframe(df)
else:
     st.info("No records found in database.")


# Updating Records
st.subheader("Update Business Card")
card_ids = [card['id'] for card in cards]
selected_id = st.selectbox("Select Card Id to Update", options = card_ids)
for card in cards:
     if card['id'] == selected_id:
          selected_card = card

name = st.text_input("Name", value=selected_card['name'])
designation = st.text_input("Designation", value= selected_card['designation'])
company = st.text_input("Company", value= selected_card['company'])
email = st.text_input("Email", value= selected_card['email'])
phone = st.text_input("Phone", value= selected_card['phone'])
website = st.text_input("Website", value= selected_card['website'])
pincode = st.text_input("Pincode", value= selected_card['pincode'])

if st.button("Update"):
     conn = get_connection()
     cursor = conn.cursor()

     update_query = """
    UPDATE business_cards SET
    name = %s, designation = %s, company = %s, email = %s, phone = %s, website = %s, pincode = %s
    WHERE id = %s
    """
     
     cursor.execute(update_query, (name, designation, company, email, phone, website, pincode, selected_id))
     conn.commit()
     conn.close()

     st.success("Data updated successfully!")
     st.rerun()

# Deleting Records
st.subheader("Delete Business Card")
selected_id_del = st.selectbox("Select Card Id to delete", options= card_ids)
if st.button("Delete"):
     conn = get_connection()
     cursor = conn.cursor()

     delete_query = """
    DELETE FROM business_cards 
    WHERE id = %s
    """
     
     cursor.execute(delete_query, (selected_id_del,))
     conn.commit()
     conn.close()

     st.success("Data deleted successfully!")
     st.rerun()  
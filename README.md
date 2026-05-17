# 📇 BizCardX – Business Card Data Extraction App

## 📌 Project Overview
BizCardX is a Streamlit-based web application that extracts information from business card images using OCR (EasyOCR). The extracted data is cleaned using regex and stored in a MySQL database. The app also supports full CRUD operations (Create, Read, Update, Delete).

---

## 🚀 Features
- Upload business card images (JPG, PNG, JPEG)
- Extract text using EasyOCR
- Automatically extract structured data:
  - Name
  - Designation
  - Company
  - Email
  - Phone number
  - Website
  - Pincode
- Clean OCR output using regex preprocessing
- Store extracted data in MySQL database
- View all saved records in a table
- Update existing records
- Delete records
- Instant UI refresh using Streamlit rerun

---

## 🛠️ Technologies Used
- Python
- Streamlit
- EasyOCR
- Regular Expressions (re)
- MySQL (PyMySQL)
- Pandas
- NumPy
- Pillow (PIL)

---

## 🗄️ Database Setup

### Database Name:
bizcardx

### Table Name:
business_cards

### SQL Query:
CREATE TABLE business_cards (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    designation VARCHAR(100),
    company VARCHAR(150),
    email VARCHAR(150),
    phone VARCHAR(50),
    website VARCHAR(150),
    pincode VARCHAR(20)
);

---

## ▶️ How to Run the Project

### 1. Install dependencies
pip install streamlit easyocr pymysql pandas numpy pillow

### 2. Run the app
streamlit run bizcardx.py

---

## 📊 CRUD Operations
- CREATE → Save extracted business card data
- READ → Display stored records
- UPDATE → Modify existing records
- DELETE → Remove records using ID

---

## 📸 Workflow
1. Upload business card image
2. OCR extracts raw text
3. Regex cleans and structures data
4. Save data into MySQL database
5. View / Update / Delete records in UI

---

## 🎯 Project Outcome
This project demonstrates:
- OCR-based data extraction
- Text preprocessing using regex
- Database integration with MySQL
- Full CRUD web application using Streamlit

---

## 👩‍💻 Author
Aarthi M
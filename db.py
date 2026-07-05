import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="weather_forecasting"
)

cursor = conn.cursor()
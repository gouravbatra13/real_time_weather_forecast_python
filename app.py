import streamlit as st
import requests
import pandas as pd
from db import conn, cursor
from report_generator import generate_report

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

# OpenWeather API Key
API_KEY = "c678bc118d2d50f6c120aa6d23b895ed"

st.set_page_config(
    page_title="Weather Forecast Dashboard",
    page_icon="🌦️",
    layout="centered"
)

st.title("🌦️ Real-Time Weather Forecasting System")
st.sidebar.title("🌦 Weather Dashboard")

if st.session_state["logged_in"]:

    st.sidebar.success(
        f"👋 {st.session_state['user_name']}"
    )

    if st.sidebar.button("Logout"):

        st.session_state["logged_in"] = False
        st.session_state.pop("user_name", None)

        st.rerun()

page = st.sidebar.radio(
    "Select Module",
    [
        "Register",
        "Login",
        "Forgot Password",
        "Profile",
        "Current Weather",
        "Search History",
        "5 Day Forecast",
        "City Comparison",
        "Analytics Dashboard",
        "Admin Dashboard",
        "Feedback",
        "Favorite Cities",
        "Global Dashboard",
        "Weather Trends"
    ]
)

st.write("Developed using Python and OpenWeather API")

if page == "Register":

    st.subheader("👤 User Registration")

    name = st.text_input("Name")
    email = st.text_input("Email")
    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Register"):

        query = """
        INSERT INTO users
        (name, email, password)
        VALUES (%s,%s,%s)
        """

        values = (
            name,
            email,
            password
        )

        cursor.execute(query, values)
        conn.commit()

        st.success(
            "Registration Successful"
        )

if page == "Login":

    st.subheader("🔐 User Login")

    email = st.text_input("Email")
    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        query = """
        SELECT *
        FROM users
        WHERE email=%s
        AND password=%s
        """

        cursor.execute(
            query,
            (email, password)
        )

        user = cursor.fetchone()

        if user:

            st.session_state["logged_in"] = True
            st.session_state["user_name"] = user[1]
            st.session_state["user_email"] = user[2]
            st.success("Login Successful")

            st.rerun()

        else:
            st.error("Invalid Credentials")
    
if page == "Current Weather":

    city = st.text_input("Enter City Name")

    if st.button("Get Weather"):

        if city:

            url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

            response = requests.get(url)


            if response.status_code == 200:

                data = response.json()

                temp = data["main"]["temp"]
                humidity = data["main"]["humidity"]
                pressure = data["main"]["pressure"]
                wind = data["wind"]["speed"]
                weather = data["weather"][0]["main"]
                description = data["weather"][0]["description"]

                query = """
                INSERT INTO search_history
                (city, temperature, humidity, wind_speed, weather_condition)
                VALUES (%s,%s,%s,%s,%s)
                """

                values = (
                    city,
                    temp,
                    humidity,
                    wind,
                    weather
                )

                cursor.execute(query, values)
                conn.commit()

                st.success(f"Weather data for {city}")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric("🌡 Temperature", f"{temp} °C")
                    st.metric("💧 Humidity", f"{humidity}%")

                with col2:
                    st.metric("🌬 Wind Speed", f"{wind} m/s")
                    st.metric("📈 Pressure", f"{pressure} hPa")

                st.info(f"{weather} - {description}")

                st.markdown("---")
                st.subheader("🚨 Weather Alerts")

                # Heat Alert
                if temp >= 40:
                    st.error("🔥 Heat Wave Alert: Temperature is extremely high!")

                # Cold Alert
                elif temp <= 5:
                    st.warning("❄ Cold Weather Alert: Temperature is very low!")

                # Rain Alert
                if weather.lower() in ["rain", "drizzle"]:
                    st.warning("🌧 Rain Alert: Carry an umbrella.")

                # Storm Alert
                if weather.lower() in ["thunderstorm"]:
                    st.error("⛈ Storm Alert: Avoid outdoor activities.")

                # High Wind Alert
                if wind >= 10:
                    st.warning("🌬 High Wind Alert.")

                # Normal
                if temp > 5 and temp < 40 and weather.lower() not in ["rain", "drizzle", "thunderstorm"]:
                    st.success("✅ Weather conditions are normal.")

            else:
                st.error("City not found!")

        else:
            st.warning("Please enter a city name")

if page == "Search History":

    st.subheader("📜 Weather Search History")

    query = """
    SELECT
        id,
        city,
        temperature,
        humidity,
        wind_speed,
        weather_condition,
        searched_at
    FROM search_history
    ORDER BY id DESC
    """

    cursor.execute(query)

    rows = cursor.fetchall()

    if rows:

        import pandas as pd

        df = pd.DataFrame(
            rows,
            columns=[
                "ID",
                "City",
                "Temperature",
                "Humidity",
                "Wind Speed",
                "Condition",
                "Date Time"
            ]
        )

        st.dataframe(df)

        csv = df.to_csv(index=False).encode('utf-8')

        st.download_button(
            label="📥 Download Search History CSV",
            data=csv,
            file_name="weather_history.csv",
            mime="text/csv"
        )

        if st.button("Generate PDF Report"):

            generate_report(
                "weather_report.pdf",
                rows
            )

            with open(
                "weather_report.pdf",
                "rb"
            ) as pdf_file:

                st.download_button(
                    label="📥 Download PDF",
                    data=pdf_file,
                    file_name="weather_report.pdf",
                    mime="application/pdf"
                )

    else:
        st.warning("No search history found")

if page == "5 Day Forecast":

    st.subheader("📅 5 Day Weather Forecast")

    city = st.text_input("Enter City Name for Forecast")

    if st.button("Get Forecast"):

        forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"

        response = requests.get(forecast_url)

        

        if response.status_code == 200:

            data = response.json()

            dates = []
            temps = []

            for item in data["list"]:

                dates.append(item["dt_txt"])
                temps.append(item["main"]["temp"])

            df = pd.DataFrame({
                "Date": dates,
                "Temperature": temps
            })

            st.line_chart(df.set_index("Date"))

            st.dataframe(df)

        else:
            st.error("Forecast data not available")

if page == "City Comparison":

    st.subheader("🏙 City Weather Comparison")

    city1 = st.text_input("City 1", "Delhi")
    city2 = st.text_input("City 2", "Mumbai")
    city3 = st.text_input("City 3", "Jaipur")

    if st.button("Compare Cities"):

        cities = [city1, city2, city3]

        results = []

        for city in cities:

            url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

            response = requests.get(url)

            if response.status_code == 200:

                data = response.json()

                results.append({
                    "City": city,
                    "Temperature": data["main"]["temp"],
                    "Humidity": data["main"]["humidity"],
                    "Wind Speed": data["wind"]["speed"]
                })

        df = pd.DataFrame(results)

        st.dataframe(df)

        st.bar_chart(
            df.set_index("City")["Temperature"]
        )

if page == "Analytics Dashboard":

    st.subheader("📊 Weather Analytics Dashboard")

    query = """
    SELECT city, COUNT(*) as total_searches
    FROM search_history
    GROUP BY city
    ORDER BY total_searches DESC
    """

    cursor.execute(query)

    rows = cursor.fetchall()

    if rows:

        df = pd.DataFrame(
            rows,
            columns=["City", "Search Count"]
        )

        st.dataframe(df)

        st.bar_chart(
            df.set_index("City")
        )

        query = """
        SELECT city, AVG(temperature)
        FROM search_history
        GROUP BY city
        """

        cursor.execute(query)

        temp_rows = cursor.fetchall()

        if temp_rows:

            temp_df = pd.DataFrame(
                temp_rows,
                columns=[
                    "City",
                    "Average Temperature"
                ]
            )

            st.subheader("🌡 Average Temperature")

            st.bar_chart(
                temp_df.set_index("City")
            )

        query = """
        SELECT weather_condition, COUNT(*)
        FROM search_history
        GROUP BY weather_condition
        """

        cursor.execute(query)

        condition_rows = cursor.fetchall()

        if condition_rows:

            condition_df = pd.DataFrame(
                condition_rows,
                columns=[
                    "Condition",
                    "Count"
                ]
            )

            st.subheader("☁ Weather Conditions")

            st.dataframe(condition_df)

            st.bar_chart(
                condition_df.set_index("Condition")
            )

if page == "Profile":

    if st.session_state["logged_in"]:

        st.subheader("👤 User Profile")

        query = """
        SELECT name, email
        FROM users
        WHERE email=%s
        """

        cursor.execute(
            query,
            (st.session_state["user_email"],)
        )

        user = cursor.fetchone()

        if user:

            name = st.text_input(
                "Name",
                value=user[0]
            )

            email = st.text_input(
                "Email",
                value=user[1]
            )

            if st.button("Update Profile"):

                update_query = """
                UPDATE users
                SET name=%s,email=%s
                WHERE email=%s
                """

                cursor.execute(
                    update_query,
                    (
                        name,
                        email,
                        st.session_state["user_email"]
                    )
                )

                conn.commit()

                st.success("Profile Updated")

                current_password = st.text_input(
                    "Current Password",
                    type="password",
                    key="current_pwd"
                )

                new_password = st.text_input(
                    "New Password",
                    type="password",
                    key="new_pwd"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password",
                    key="confirm_pwd"
                )

                if st.button("Change Password"):

                    query = """
                    SELECT password
                    FROM users
                    WHERE email=%s
                    """

                    cursor.execute(
                        query,
                        (st.session_state["user_email"],)
                    )

                    result = cursor.fetchone()

                    if result:

                        db_password = result[0]

                        if current_password != db_password:

                            st.error("Current Password Incorrect")

                        elif new_password != confirm_password:

                            st.error("Passwords Do Not Match")

                        else:

                            update_query = """
                            UPDATE users
                            SET password=%s
                            WHERE email=%s
                            """

                            cursor.execute(
                                update_query,
                                (
                                    new_password,
                                    st.session_state["user_email"]
                                )
                            )

                            conn.commit()

                            st.success("Password Changed Successfully")

    else:
        st.warning("Please login first")

if page == "Admin Dashboard":

    st.subheader("📊 Admin Dashboard")

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM search_history")
    total_searches = cursor.fetchone()[0]

    col1, col2 = st.columns(2)

    with col1:
        st.metric("👥 Total Users", total_users)

    with col2:
        st.metric("🔍 Total Searches", total_searches)

    query = """
    SELECT city,
           COUNT(*) as total
    FROM search_history
    GROUP BY city
    ORDER BY total DESC
    LIMIT 1
    """

    cursor.execute(query)
    result = cursor.fetchone()

    if result:
        st.metric("🏆 Most Searched City", result[0])

    st.subheader("🕒 Recent Searches")

    query = """
    SELECT city,
           temperature,
           searched_at
    FROM search_history
    ORDER BY id DESC
    LIMIT 10
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    if rows:
        df = pd.DataFrame(
            rows,
            columns=["City", "Temperature", "Date"]
        )
        st.dataframe(df)

        st.subheader("📨 User Feedback")

        cursor.execute("""
        SELECT
            name,
            email,
            message,
            created_at
        FROM feedback
        ORDER BY id DESC
        """)

        feedbacks = cursor.fetchall()

        if feedbacks:

            feedback_df = pd.DataFrame(
                feedbacks,
                columns=[
                    "Name",
                    "Email",
                    "Message",
                    "Date"
                ]
            )

            st.dataframe(feedback_df)

            st.subheader("📈 Search Statistics")

            cursor.execute("""
            SELECT COUNT(DISTINCT city)
            FROM search_history
            """)

            total_cities = cursor.fetchone()[0]

            cursor.execute("""
            SELECT AVG(temperature)
            FROM search_history
            """)

            avg_temp = cursor.fetchone()[0]

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "🌍 Total Cities Searched",
                    total_cities
                )

            with col2:
                st.metric(
                    "🌡 Avg Temperature",
                    round(avg_temp, 2) if avg_temp else 0
                )

if page == "Forgot Password":

    st.subheader("🔑 Forgot Password")

    email = st.text_input("Enter Email")

    new_password = st.text_input(
        "New Password",
        type="password"
    )

    confirm_password = st.text_input(
        "Confirm Password",
        type="password"
    )

    if st.button("Reset Password"):

        if new_password != confirm_password:

            st.error("Passwords do not match")

        else:

            query = """
            UPDATE users
            SET password=%s
            WHERE email=%s
            """

            cursor.execute(
                query,
                (
                    new_password,
                    email
                )
            )

            conn.commit()

            if cursor.rowcount > 0:
                st.success("Password Reset Successfully")
            else:
                st.error("Email Not Found")

if page == "Feedback":

    st.subheader("📩 Contact & Feedback")

    name = st.text_input("Name")
    email = st.text_input("Email")

    message = st.text_area(
        "Enter Feedback"
    )

    if st.button("Submit Feedback"):

        query = """
        INSERT INTO feedback
        (name,email,message)
        VALUES (%s,%s,%s)
        """

        cursor.execute(
            query,
            (
                name,
                email,
                message
            )
        )

        conn.commit()

        st.success(
            "Feedback Submitted Successfully"
        )

if page == "Favorite Cities":

    st.subheader("⭐ Favorite Cities")

    city = st.text_input("City Name")

    if st.button("Add Favorite"):

        query = """
        INSERT INTO favorite_cities
        (user_email, city)
        VALUES (%s,%s)
        """

        cursor.execute(
            query,
            (
                st.session_state["user_email"],
                city
            )
        )

        conn.commit()

        st.success("City Added")

        cursor.execute("""
        SELECT city
        FROM favorite_cities
        WHERE user_email=%s
        """,
        (st.session_state["user_email"],))

        rows = cursor.fetchall()

        if rows:

            st.subheader("📍 My Favorite Cities")

            fav_df = pd.DataFrame(
                rows,
                columns=["City"]
            )

            st.dataframe(fav_df)

if page == "Global Dashboard":

    st.subheader("🌍 Global Weather Dashboard")

    cities = [
        "Delhi",
        "Mumbai",
        "Jaipur",
        "London",
        "Dubai",
        "New York"
    ]

    results = []

    for city in cities:

        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

        response = requests.get(url)

        if response.status_code == 200:

            data = response.json()

            results.append({
                "City": city,
                "Temperature": data["main"]["temp"],
                "Humidity": data["main"]["humidity"],
                "Condition": data["weather"][0]["main"]
            })

    if results:

        df = pd.DataFrame(results)

        st.dataframe(df)

        st.bar_chart(
            df.set_index("City")["Temperature"]
        )

if page == "Weather Trends":

    st.subheader("📈 Weather Trends")

    cursor.execute("""
    SELECT city,
    AVG(temperature)
    FROM search_history
    GROUP BY city
    """)

    rows = cursor.fetchall()

    if rows:

        df = pd.DataFrame(
            rows,
            columns=[
                "City",
                "Average Temperature"
            ]
        )

        st.dataframe(df)

        st.line_chart(
            df.set_index("City")
        )
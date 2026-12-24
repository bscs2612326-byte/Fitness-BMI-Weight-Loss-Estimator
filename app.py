from flask import Flask, request, redirect, send_from_directory
import mysql.connector

# Serve the html/css files that sit in the same folder as this file
app = Flask(__name__, static_folder="Iron Pulse Website", static_url_path="")

# ---------- MySQL settings ----------
DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "Enter your MYSQL password here",
    "database": "fitness_db",
}

def get_db():
    """Open a fresh connection to MySQL."""
    return mysql.connector.connect(**DB_CONFIG)


# ---------- BMI (arithmetic operators) ----------
def calculate_bmi(weight_kg, height_cm):
    height_m = height_cm / 100                       # division
    return round(weight_kg / (height_m ** 2), 1)     # power and division


def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    return "Obese"


# ---------- Pages ----------
@app.route("/")
def home():
    return send_from_directory("Iron Pulse Website", "index.html")


# ---------- Registration form -> MySQL ----------
@app.route("/register", methods=["POST"])
def register():
    # 1. Read the values typed in the form
    full_name = request.form["full_name"].strip()
    email = request.form["email"].strip()
    phone = request.form.get("phone", "").strip() or None
    gender = request.form.get("gender", "") or None
    age = int(request.form["age"])
    height = float(request.form["height_cm"])
    weight = float(request.form["weight_kg"])
    plan = request.form["membership"]

    # 2. Calculate BMI
    bmi = calculate_bmi(weight, height)
    category = bmi_category(bmi)

    # 3. Save into the Members table
    try:
        db = get_db()
        cur = db.cursor()
        cur.execute(
            "INSERT INTO Members (full_name, email, phone, gender, age, height_cm, weight_kg, membership) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (full_name, email, phone, gender, age, height, weight, plan),
        )
        db.commit()
        member_id = cur.lastrowid
        cur.close()
        db.close()
    except mysql.connector.errors.IntegrityError:
        # email already exists (UNIQUE) or a CHECK rule failed
        return redirect("/registration.html?status=duplicate")
    except mysql.connector.Error as error:
        print("Database error:", error)
        return redirect("/registration.html?status=error")

    # 4. Go back to the form and show a success message
    return redirect(f"/registration.html?status=success&id={member_id}&bmi={bmi}&cat={category}")


if __name__ == "__main__":
    app.run(debug=True)
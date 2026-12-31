import os
import random
from datetime import date, timedelta

import mysql.connector
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

# PART 1: CONNECT TO MYSQL
db = mysql.connector.connect(
    host= "127.0.0.1",
    user= "root",
    password= "Enter Your Password",
    database= "fitness_db"
)
cur = db.cursor()
print("Connected to fitness_db")

# PART 2: BMI (arithmetic operators)

def calculate_bmi(weight_kg, height_cm):
    height_m = height_cm / 100                 # division
    return round(weight_kg / (height_m ** 2), 1)   # power and division


def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    return "Obese"

# PART 3: TRACKER FUNCTIONS (save data into MySQL)
def add_member():
    name = input("Full name: ")
    email = input("Email: ")
    height = float(input("Height (cm): "))
    weight = float(input("Weight (kg): "))
    plan = input("Membership (Basic/Pro/Elite): ").capitalize()

    cur.execute(
        "INSERT INTO Members (full_name, email, height_cm, weight_kg, membership) "
        "VALUES (%s, %s, %s, %s, %s)",
        (name, email, height, weight, plan)
    )
    db.commit()
    bmi = calculate_bmi(weight, height)
    print(f"Member added with ID {cur.lastrowid}. BMI = {bmi} ({bmi_category(bmi)})")


def log_workout():
    member_id = int(input("Member ID: "))
    cur.execute("SELECT full_name, height_cm FROM Members WHERE member_id = %s", (member_id,))
    member = cur.fetchone()
    if member is None:
        print("No member with that ID.")
        return
    name, height = member

    cur.execute("SELECT workout_id, workout_name FROM Workouts")
    for wid, wname in cur.fetchall():
        print(f"  {wid}. {wname}")
    workout_id = int(input("Workout ID: "))
    hours = float(input("Hours: "))
    weight = float(input("Today's weight (kg): "))

    cur.execute("SELECT calories_per_hour FROM Workouts WHERE workout_id = %s", (workout_id,))
    calories = int(cur.fetchone()[0] * hours)
    bmi = calculate_bmi(weight, float(height))

    cur.execute(
        "INSERT INTO Progress_Logs (member_id, workout_id, log_date, duration_hours, "
        "calories_burned, weight_kg, bmi) VALUES (%s, %s, CURDATE(), %s, %s, %s, %s)",
        (member_id, workout_id, hours, calories, weight, bmi)
    )
    db.commit()
    print(f"Logged for {name}: {calories} kcal burned, BMI {bmi} ({bmi_category(bmi)})")


def view_progress():
    member_id = int(input("Member ID: "))
    cur.execute(
        "SELECT p.log_date, w.workout_name, p.duration_hours, p.calories_burned, p.bmi "
        "FROM Progress_Logs p JOIN Workouts w ON p.workout_id = w.workout_id "
        "WHERE p.member_id = %s ORDER BY p.log_date", (member_id,)
    )
    rows = cur.fetchall()
    if not rows:
        print("No workouts logged yet.")
        return
    print("\nDate        Workout             Hours  Kcal  BMI")
    for d, w, h, c, b in rows:
        print(f"{d}  {w:<18}  {h:<5}  {c:<4}  {b}")


def add_test_data():
    """Adds 12 weeks of random workouts for every member so the AI has data."""
    cur.execute("SELECT member_id, height_cm, weight_kg FROM Members")
    members = cur.fetchall()
    if not members:
        print("Add a member first (option 1).")
        return
    start = date.today() - timedelta(weeks=12)

    for member_id, height, weight in members:
        weight = float(weight)
        for week in range(12):
            for _ in range(random.randint(1, 5)):
                day = start + timedelta(weeks=week, days=random.randint(0, 6))
                workout_id = random.randint(1, 4)
                hours = round(random.uniform(0.5, 2.0), 2)
                cur.execute("SELECT calories_per_hour FROM Workouts WHERE workout_id = %s", (workout_id,))
                calories = int(cur.fetchone()[0] * hours + random.randint(-40, 40))
                weight -= random.uniform(0, 0.15)
                cur.execute(
                    "INSERT INTO Progress_Logs (member_id, workout_id, log_date, duration_hours, "
                    "calories_burned, weight_kg, bmi) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (member_id, workout_id, day, hours, calories, round(weight, 1),
                     calculate_bmi(weight, float(height)))
                )
    db.commit()
    print("Added 12 weeks of test workouts for every member.")


# =========================================================
# PART 4: AI MODEL (Simple Linear Regression)
#   Input  X = weekly workout hours
#   Output y = weekly calories burned
# =========================================================
def run_ai_model():
    # 1. Weekly totals from MySQL
    cur.execute(
        "SELECT SUM(duration_hours), SUM(calories_burned) FROM Progress_Logs "
        "GROUP BY member_id, YEARWEEK(log_date, 1)"
    )
    rows = cur.fetchall()
    if len(rows) < 5:
        print("Not enough data. Run option 4 (Add test data) first.")
        return

    X = np.array([float(r[0]) for r in rows]).reshape(-1, 1)   # must be 2D
    y = np.array([float(r[1]) for r in rows])

    # 2. Train the model
    model = LinearRegression()
    model.fit(X, y)
    print(f"\nWeeks of data used: {len(rows)}")
    print(f"Slope: {model.coef_[0]:.1f} extra calories per extra hour")
    print(f"Intercept: {model.intercept_:.1f}")
    print(f"R2 score (fit quality): {model.score(X, y):.2f}")

    # 3. Predict for a new value
    new_hours = float(input("Enter weekly workout hours to predict: "))
    predicted = model.predict([[new_hours]])[0]
    print(f"Predicted calories burned: {predicted:.0f} kcal")

    # 4. Plot with Matplotlib and save as an image for the report
    line_x = np.linspace(X.min(), max(X.max(), new_hours), 50).reshape(-1, 1)
    plt.scatter(X, y, color="blue", label="Actual data")
    plt.plot(line_x, model.predict(line_x), color="red", label="Regression line")
    plt.scatter(new_hours, predicted, color="green", s=120, label="Your prediction")
    plt.xlabel("Weekly workout hours")
    plt.ylabel("Calories burned per week")
    plt.title("IronPulse: Calories Burned vs Workout Hours")
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "calories_graph.png"))
    print("Graph saved as calories_graph.png")
    plt.show()


# =========================================================
# PART 5: MENU
# =========================================================
while True:
    print("\n=== IronPulse Fitness ===")
    print("1. Add member")
    print("2. Log workout")
    print("3. View progress")
    print("4. Add test data (for AI)")
    print("5. Run AI model + graph")
    print("6. Exit")
    choice = input("Choose: ")

    if choice == "1":
        add_member()
    elif choice == "2":
        log_workout()
    elif choice == "3":
        view_progress()
    elif choice == "4":
        add_test_data()
    elif choice == "5":
        run_ai_model()
    elif choice == "6":
        break
    else:
        print("Please choose 1-6.")

cur.close()
db.close()
print("Goodbye!")
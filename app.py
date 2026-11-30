from model import Student, Driver
from flask import Flask, render_template, request, redirect, url_for, session
from campusride import RideManager

app = Flask(__name__)
app.secret_key = "campusride-secret-key"

manager = RideManager()


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/student", methods=["GET", "POST"])
def student():
    if request.method == "POST":
        student_id = request.form.get("student_id").strip().upper()
        student = manager.find_student(student_id)
        if student:
            session["student_id"] = student.student_id
            return redirect(url_for("student_dashboard"))
        else:
            return render_template("student_register.html", student_id=student_id)
    return render_template("student_login.html")

@app.route("/student/register", methods=["POST"])
def student_register():

    student_id = request.form.get("student_id").strip().upper()
    name = request.form.get("name").strip()
    department = request.form.get("department").strip()
    level = request.form.get("level").strip()

    level = int(level)

    student = Student(name, student_id, department, level)

    manager.add_student(student)

    session["student_id"] = student.student_id
    return redirect(url_for("student_dashboard"))

@app.route("/student/dashboard")
def student_dashboard():

    student_id = session.get("student_id")

    if not student_id:
        return redirect(url_for("student"))

    student = manager.find_student(student_id)

    if not student:
        return redirect(url_for("student"))

    return render_template("student_dashboard.html", student=student)

@app.route("/student/request-ride", methods=["GET", "POST"])
def request_ride():

    student_id = session.get("student_id")

    if not student_id:
        return redirect(url_for("student"))

    student = manager.find_student(student_id)

    if request.method == "POST":

        pickup = request.form.get("pickup").strip()
        destination = request.form.get("destination").strip()

        ride = manager.request_ride(student, pickup, destination)

        return redirect(url_for("ride_tracking", ride_id=ride.ride_id))
    return render_template("request_ride.html")

@app.route("/student/ride/<ride_id>")
def ride_tracking(ride_id):

    student_id = session.get("student_id")

    if not student_id:
        return redirect(url_for("student"))

    student = manager.find_student(student_id)
    ride = manager.find_ride(ride_id)

    if not ride or ride.student != student:
        return redirect(url_for("student_dashboard"))

    return render_template("ride_tracking.html", ride=ride)

@app.route("/student/history")
def ride_history():
    student_id = session.get("student_id")

    if not student_id:
        return redirect(url_for("student"))

    student = manager.find_student(student_id)

    if not student:
        return redirect(url_for("student"))

    rides = [
        ride for ride in manager.rides
        if ride.student == student
    ]

    return render_template("ride_history.html", rides=rides)


@app.route("/student/ride/<ride_id>/cancel", methods=["POST"])
def cancel_ride(ride_id):
    student_id = session.get("student_id")

    if not student_id:
        return redirect(url_for("student"))

    student = manager.find_student(student_id)

    if not student:
        return redirect(url_for("student"))

    ride = manager.find_ride(ride_id)

    if not ride or ride.student != student:
        return redirect(url_for("ride_history"))

    if ride.status not in ["REQUESTED", "ACCEPTED"]:
        return redirect(url_for("ride_history"))

    manager.cancel_ride(ride, student)

    return redirect(url_for("ride_history"))

@app.route("/driver", methods=["GET", "POST"])
def driver():
    if request.method == "POST":
        driver_id = request.form.get("driver_id", "").strip().upper()

        if not driver_id:
            return render_template(
                "driver_login.html",
                error="Please enter your Driver ID."
            )

        driver = manager.find_driver(driver_id)

        if driver:
            session["driver_id"] = driver.driver_id
            return redirect(url_for("driver_dashboard"))

        # Driver does not exist, so proceed to registration.
        return render_template(
            "driver_register.html",
            driver_id=driver_id
        )

    return render_template("driver_login.html")


@app.route("/driver/register", methods=["POST"])
def driver_register():
    driver_id = request.form.get("driver_id", "").strip().upper()
    name = request.form.get("name", "").strip()
    license_number = request.form.get("license_number", "").strip()

    # Basic Driver ID validation
    if (
        len(driver_id) < 4
        or driver_id[0] != "D"
        or not driver_id[1:].isdigit()
    ):
        return render_template(
            "driver_login.html",
            error="Invalid Driver ID. Use a format like D001."
        )

    # Prevent duplicate registration
    if manager.find_driver(driver_id):
        return render_template(
            "driver_login.html",
            error="This Driver ID is already registered. Please log in."
        )

    if not name or not license_number:
        return render_template(
            "driver_register.html",
            driver_id=driver_id,
            error="Please complete all fields."
        )

    driver = Driver(name, driver_id, license_number)

    manager.add_driver(driver)

    session["driver_id"] = driver.driver_id

    return redirect(url_for("driver_dashboard"))

@app.route("/driver/dashboard")
def driver_dashboard():
    driver_id = session.get("driver_id")

    if not driver_id:
        return redirect(url_for("driver"))

    driver = manager.find_driver(driver_id)

    if not driver:
        session.pop("driver_id", None)
        return redirect(url_for("driver"))

    available_count = sum(
        1 for ride in manager.rides
        if ride.status == "REQUESTED"
    )

    my_rides = [
        ride for ride in manager.rides
        if ride.driver == driver
    ]

    return render_template(
        "driver_dashboard.html",
        driver=driver,
        available_count=available_count,
        my_rides_count=len(my_rides)
    )

@app.route("/driver/available-rides")
def available_rides():
    driver_id = session.get("driver_id")

    if not driver_id:
        return redirect(url_for("driver"))

    driver = manager.find_driver(driver_id)

    if not driver:
        return redirect(url_for("driver"))

    rides = [
        ride for ride in manager.rides
        if ride.status == "REQUESTED"
    ]

    return render_template(
        "available_rides.html",
        driver=driver,
        rides=rides
    )

@app.route("/driver/my-rides")
def my_rides():
    driver_id = session.get("driver_id")

    if not driver_id:
        return redirect(url_for("driver"))

    driver = manager.find_driver(driver_id)

    if not driver:
        return redirect(url_for("driver"))

    rides = [
        ride for ride in manager.rides
        if ride.driver == driver
    ]

    return render_template(
        "driver_my_rides.html",
        driver=driver,
        rides=rides
    )

@app.route("/driver/ride/<ride_id>/accept", methods=["POST"])
def driver_accept_ride(ride_id):
    driver_id = session.get("driver_id")

    if not driver_id:
        return redirect(url_for("driver"))

    driver = manager.find_driver(driver_id)
    ride = manager.find_ride(ride_id)

    if not driver or not ride:
        return redirect(url_for("available_rides"))

    if ride.status == "REQUESTED" and driver.status == "AVAILABLE":
        manager.accept_ride(ride, driver)

    return redirect(url_for("available_rides"))

@app.route("/driver/ride/<ride_id>/start", methods=["POST"])
def driver_start_ride(ride_id):
    driver_id = session.get("driver_id")

    if not driver_id:
        return redirect(url_for("driver"))

    driver = manager.find_driver(driver_id)
    ride = manager.find_ride(ride_id)

    if not driver or not ride:
        return redirect(url_for("my_rides"))

    if ride.driver == driver and ride.status == "ACCEPTED":
        manager.start_ride(ride)

    return redirect(url_for("my_rides"))

@app.route("/driver/ride/<ride_id>/complete", methods=["POST"])
def driver_complete_ride(ride_id):
    driver_id = session.get("driver_id")

    if not driver_id:
        return redirect(url_for("driver"))

    driver = manager.find_driver(driver_id)
    ride = manager.find_ride(ride_id)

    if not driver or not ride:
        return redirect(url_for("my_rides"))

    if ride.driver == driver and ride.status == "IN-PROGRESS":
        manager.complete_ride(ride, driver)

    return redirect(url_for("my_rides"))

@app.route("/driver/logout")
def driver_logout():
    session.pop("driver_id", None)
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)

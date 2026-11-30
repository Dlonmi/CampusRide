import sqlite3
from model import Student, Driver, Ride
conn = sqlite3.connect("campusride.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute(
    '''CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY,
    name TEXT,
    student_id TEXT UNIQUE NOT NULL,
    department TEXT,
    level INTEGER)'''
)

cursor.execute(
    '''CREATE TABLE IF NOT EXISTS drivers (
    id INTEGER PRIMARY KEY,
    name TEXT,
    driver_id TEXT UNIQUE NOT NULL,
    license_number TEXT,
    status TEXT)'''
)

cursor.execute(
    '''CREATE TABLE IF NOT EXISTS rides (
    id INTEGER PRIMARY KEY,
    ride_id TEXT UNIQUE NOT NULL,
    pickup TEXT,
    destination TEXT,
    student_id TEXT,
    status TEXT,
    driver_id TEXT,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (driver_id) REFERENCES drivers(driver_id))'''
)
def add_student(name, student_id, department, level):
    cursor.execute('''
    INSERT INTO students(name, student_id, department, level)
    VALUES(?, ?, ?, ?)''', (name, student_id, department, level)
    )
    conn.commit()
def add_driver(name, driver_id, license_number, status):
    cursor.execute(
    '''INSERT INTO drivers (name, driver_id, license_number, status)
    VALUES (?, ?, ?, ?)''', (name, driver_id, license_number, status)
    )
    conn.commit()

def add_ride(ride_id, pickup, destination, student_id):
    cursor.execute(
        '''INSERT INTO rides (ride_id, pickup, destination, student_id, status, driver_id)
        VALUES (?, ?, ?, ?, ?, ?)''', (ride_id, pickup, destination, student_id, 'REQUESTED', None)
    )
    conn.commit()

def generate_ride_id():
    cursor.execute(
        '''SELECT ride_id FROM rides
        ORDER BY id DESC
        LIMIT 1'''
    )

    ride = cursor.fetchone()

    if ride is None:
        return 'R001'

    number = int(ride[0][1:]) + 1
    return f'R{number:03d}'

def assign_driver(ride_id, driver_id):
    cursor.execute(
        '''UPDATE rides
        SET status = 'ACCEPTED', driver_id = ?
        WHERE ride_id = ?''', (driver_id, ride_id)
    )
    conn.commit()
def update_driver_status(driver_id, status):
    cursor.execute(
        '''UPDATE drivers
        SET status = ?
        WHERE driver_id = ?''', (status, driver_id)
    )
    conn.commit()


def accept_ride(ride_id, driver_id):
    try:
        cursor.execute("BEGIN")

        cursor.execute('''
            UPDATE rides
            SET status = 'ACCEPTED', driver_id = ?
            WHERE ride_id = ? AND status = 'REQUESTED'
            AND driver_id IS NULL
        ''', (driver_id, ride_id))

        # Check whether the ride was actually updated
        if cursor.rowcount != 1:
            conn.rollback()
            return False

        cursor.execute('''
            UPDATE drivers
            SET status = 'UNAVAILABLE'
            WHERE driver_id = ? AND status = 'AVAILABLE'
        ''', (driver_id,))

        # Check whether the driver was actually updated
        if cursor.rowcount != 1:
            conn.rollback()
            return False

        conn.commit()
        return True

    except sqlite3.Error:
        conn.rollback()
        raise


def start_ride(ride_id):
    cursor.execute(
        '''UPDATE rides SET status = 'IN-PROGRESS' 
        WHERE ride_id = ?''', (ride_id,)
    )
    conn.commit()
def complete_ride(ride_id):
    cursor.execute(
        '''UPDATE rides SET status = 'COMPLETED' 
        WHERE ride_id = ?''', (ride_id,)
    )
    conn.commit()
def cancel_ride(ride_id):
    cursor.execute(
        '''UPDATE rides SET status = 'CANCELLED' 
        WHERE ride_id = ?''', (ride_id,)
    )
    conn.commit()

def load_students():
    cursor.execute(
        '''SELECT * FROM students'''
    )
    student_data = cursor.fetchall()
    student_objects = []
    for data in student_data:
        student = Student(data[1], data[2], data[3], data[4])
        student_objects.append(student)
    return student_objects
def load_drivers():
    cursor.execute(
        '''SELECT * FROM drivers'''
    )
    driver_data = cursor.fetchall()
    driver_objects = []
    for data in driver_data:
        driver = Driver(data[1], data[2], data[3])
        driver.status = data[4]
        driver_objects.append(driver)
    return driver_objects
def load_rides(students, drivers):
    cursor.execute(
        '''SELECT * FROM rides'''
    )
    ride_data = cursor.fetchall()
    ride_objects = []
    for data in ride_data:
        for student in students:
            if student.student_id == data[4]:
                ride_student = student
        ride = Ride(data[1], data[2], data[3], ride_student, data[5])
        if data[6]:
            for driver in drivers:
                if driver.driver_id == data[6]:
                    ride.driver = driver
        ride_objects.append(ride)
    return ride_objects
#complete_ride('R002')
#update_driver_status("D101", "AVAILABLE")
#def complete_ride(driver_id):
    #cursor.execute(
    #    '''SELECT ride_id FROM rides WHERE status = 'IN-PROGRESS' AND driver_id = ?''', (driver_id,)
    #)
    #ride_data = cursor.fetchone()
    #if ride_data is None:
    #    print("No active ride!")
    #    return
    #ride_id = ride_data[0]
    #cursor.execute(
    #    '''UPDATE rides SET status = 'COMPLETED' 
    #    WHERE ride_id = ?''', (ride_id,)
    #)
    #conn.commit()
    #update_driver_status(driver_id, 'AVAILABLE')
# def find_student(student_id):
#     cursor.execute(
#         '''SELECT * FROM students
#         WHERE student_id = ?''', (student_id,)
#     )
#     student = cursor.fetchone()
#     if student is None:
#         return None
#     student = Student(student[1], student[2], student[3], student[4])
#     return student
# def find_driver(driver_id):
#     cursor.execute(
#         '''SELECT * FROM drivers
#         WHERE driver_id = ?''', (driver_id,)
#     )
#     driver = cursor.fetchone()
#     if driver is None:
#         return None
#     driver = Driver(driver[1], driver[2], driver[3])
#     return driver
# def find_ride(ride_id):
#     cursor.execute(
#         '''SELECT * FROM rides 
#         WHERE ride_id = ?''', (ride_id,)
#     )
#     ride_data = cursor.fetchone()
#     if ride_data is None:
#         return None
#     student = find_student(ride_data[4])
#     ride = Ride(ride_data[1], ride_data[2], ride_data[3], student, ride_data[5])
#     if ride_data[6]:
#         ride.driver = find_driver(ride_data[6])
#     return ride
# def get_all_rides():
#     cursor.execute(
#         '''SELECT rides.ride_id, rides.pickup, rides.destination, students.name, rides.status, drivers.name FROM rides 
#         JOIN students ON rides.student_id = students.student_id 
#         LEFT JOIN drivers ON rides.driver_id = drivers.driver_id'''
#     )
#     rides = cursor.fetchall()
#     for ride in rides:
#         print(f'Ride ID: {ride[0]}\nFrom: {ride[1]}\nTo: {ride[2]}\nStudent: {ride[3]}\nStatus: {ride[4]}')
#         if ride[5] is None:
#             print('Driver: Not assigned\n')
#         else:
#             print(f'Driver: {ride[5]}\n')
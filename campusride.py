# CampusRide - University Ride Management System
# Driver ratings, reviews and feedback
# Testing Pull request

import database_test
from model import Student, Driver, Ride
class RideManager:
    def __init__(self):
        self.drivers = database_test.load_drivers()
        self.students = database_test.load_students()
        self.rides = database_test.load_rides(self.students, self.drivers)
    def add_ride(self, ride):
        self.rides.append(ride)
        database_test.add_ride(ride.ride_id, ride.pickup, ride.destination, ride.student.student_id)
    def add_student(self, student):
        self.students.append(student)
        database_test.add_student(student.name, student.student_id, student.department, student.level)
    def add_driver(self, driver):
        self.drivers.append(driver)
        database_test.add_driver(driver.name, driver.driver_id, driver.license_number, driver.status)
    def display_rides(self):
        if not self.rides:
            return "There's no ride available"
        for ride in self.rides:
            print(f'Ride ID: {ride.ride_id}\nFrom: {ride.pickup}\nTo: {ride.destination}\nStudent: {ride.student.name}\nStatus: {ride.status}')
            if ride.driver is None:
                print('Driver: Not assigned')
            else:
                print(f'Driver: {ride.driver.name}')
    def view_student_history(self, student):
        output = 'My ride history\n\n'
        count = 0
        for ride in self.rides:
            if ride.student == student:
                output += f'{ride.ride_id} | {ride.pickup} -> {ride.destination} | {ride.status}'
                if ride.driver is None:
                    output += ' | None\n'
                else:
                    output += f' | {ride.driver.name}\n'
                count += 1
        if count == 0:
            output += 'No rides taken yet.'
        print(output)
    def view_driver_history(self, driver):
        count = 0
        output = 'Ride History\n\n'
        for ride in self.rides:
            if ride.driver == driver:
                output += f'{ride.ride_id} | {ride.pickup} -> {ride.destination} | {ride.status} | {ride.student.name}\n'
                count += 1
        if count == 0:
            output += 'No rides taken yet.'
        print(output)
    def find_driver(self, driver_id):
        for driver in self.drivers:
            if driver.driver_id == driver_id:
                return driver
        return None
    def find_student(self, student_id):
        for student in self.students:
            if student.student_id == student_id:
                return student
        return None
    def find_ride(self, ride_id):
        for ride in self.rides:
            if ride.ride_id == ride_id:
                return ride
        return None
    #def generate_id(self):
        #number = len(self.rides) + 1
        #ride_id = f'R{number:03d}'
        #return ride_id
    def accept_ride(self, ride, driver):
        if ride.status == 'REQUESTED' and driver.status == 'AVAILABLE':
    
            success = database_test.accept_ride(
                ride.ride_id, driver.driver_id
            )
    
            if success:
                ride.driver = driver
                ride.status = 'ACCEPTED'
                driver.status = 'UNAVAILABLE'
                print("Ride accepted successfully!")
            else:
                print("Unable to accept ride. Please try again.")
            
        else:
            print("Invalid Ride or Driver unavailable.")
            
    def request_ride(self, student, pickup, destination):
        ride_id = database_test.generate_ride_id()
        ride = Ride(ride_id, pickup, destination, student, status='REQUESTED')
        self.add_ride(ride)
        return ride
    def start_ride(self, ride):
        ride.status = 'IN-PROGRESS'
        database_test.start_ride(ride.ride_id)
    def complete_ride(self, ride, driver):
        ride.status = 'COMPLETED'
        driver.status = 'AVAILABLE'
        database_test.complete_ride(ride.ride_id)
        database_test.update_driver_status(driver.driver_id, 'AVAILABLE')
    def cancel_ride(self, ride, student):
        if ride.student == student:
            if ride.status == 'REQUESTED':
                ride.status = 'CANCELLED'
                database_test.cancel_ride(ride.ride_id)
            elif ride.status == 'ACCEPTED':
                ride.status = 'CANCELLED'
                ride.driver.status = 'AVAILABLE'
                database_test.cancel_ride(ride.ride_id)
                database_test.update_driver_status(ride.driver.driver_id, 'AVAILABLE')
            else:
                print('Ride cannot be cancelled')
        else: 
            print("This is not your ride")


def get_valid_input(prompt, data_type):
    while True:
        try:
            value = data_type(input(prompt))
            if data_type == str:
                if not value:
                    print("You need to fill this field")
                    continue
            if data_type == int:
                if value < 100 or value > 500:
                    print("Please level must be 100-500")
                    continue
            return value
        except ValueError:
            print("Enter a valid input!")
            continue
def get_valid_id(prompt, id_type):
    while True: 
        value = input(prompt)
        if not value:
            print("You need to fill this field")
            continue
        if value[0].upper() == id_type and len(value[1:]) >= 3 and value[1:].isdigit():
            return value.upper()
        else: 
            print("Enter a valid id!")
            continue


def login_system(manager):
    width = 40
    while True:
        print('=' * width)
        print('CAMPUSRIDE'.center(width))
        print('=' * width)
        print('\n1. Student\n2. Driver\n3. Exit')
        try:
            option = int(input("Enter your option: "))
        except ValueError:
            print("Enter a valid number!")
            continue
        if option == 1:
            student = student_login(manager)
            student_dashboard(student, manager)
        elif option == 2:
            driver = driver_login(manager)
            driver_dashboard(driver, manager)
        elif option == 3:
            return
        else:
            print("Invalid choice.")
def student_login(manager):
    student_id = get_valid_id("Enter your student_id: ", 'S')
    student = manager.find_student(student_id)
    if student:
        #print(f'Welcome Back {student.name}!')
        return student
    else:
        name = get_valid_input("Enter your name: ", str)
        department = get_valid_input("Enter your department: ", str)
        level = get_valid_input("Enter your level: ", int)
        #Create the student object
        student = Student(name, student_id, department, level)
        manager.add_student(student)
        return student

def student_dashboard(student, manager):
    width = 40
    while True:
        print("=" * width)
        print("CAMPUSRIDE".center(width))
        print("STUDENT DASHBOARD".center(width))
        print("=" * width)
        print(f'Welcome, {student.name}!\n\n1. Request a ride\n2. View my rides\n3. Cancel a ride\n4. Logout')
        try:
            option = int(input("Enter your option: "))
        except ValueError:
            print("Enter valid input")
            continue
        if option == 1:
            print("Requesting ride...")
            pickup = get_valid_input("From? ", str)
            destination = get_valid_input("Where are you heading to? ", str)
            ride = manager.request_ride(student, pickup, destination)  
            print(f"Ride {ride.ride_id} requested successfully!") 
        elif option == 2:
            manager.view_student_history(student)
        elif option == 3:
            ride_id = get_valid_input("Enter the ride_id: ", str)
            ride = manager.find_ride(ride_id)
            if ride:
                manager.cancel_ride(ride, student)
            else:
                print("Ride not Found")
        elif option == 4:
            return
        else:
            print("Invalid choice.")

def driver_login(manager):
    driver_id = get_valid_id("Enter your driver id: ", "D")
    driver = manager.find_driver(driver_id)
    if driver: 
        return driver
    else:
        name = get_valid_input("Enter your name: ", str)
        license_number = get_valid_input("Enter your car license: ", str)
        driver = Driver(name, driver_id, license_number)
        manager.add_driver(driver)
        return driver
def driver_dashboard(driver, manager):
    width = 40
    while True:
        print("=" * width)
        print("CAMPUSRIDE".center(width))
        print("DRIVER DASHBOARD".center(width))
        print("=" * width)
        print(f'Welcome {driver.name}!\n\n1. View available rides\n2. Accept a ride\n3. Start a ride\n4. Complete my ride\n5. View my rides\n6. Logout')
        try:
            option = int(input("Enter your option: "))
        except ValueError:
            print("Enter valid input!")
            continue
        if option == 1:
            count = 0
            print("---Available rides---")
            for ride in manager.rides:
                if ride.status == 'REQUESTED':
                    print(f"{ride.ride_id}")
                    print(f"{ride.pickup}")
                    print(f"{ride.destination}\n")
                    count +=1
            if count == 0:
                print("There is no available ride.")
        elif option == 2:
            ride_id = get_valid_input("Enter ride id: ", str)
            ride = manager.find_ride(ride_id)
            if ride:
                manager.accept_ride(ride, driver)
            else:
                print("Ride not found")
        elif option == 3:
            target_ride = None
            for ride in manager.rides:
                if ride.status == 'ACCEPTED' and ride.driver == driver:
                    target_ride = ride
                    break
            if target_ride:
                manager.start_ride(target_ride)
            else:
                print("No Active Ride!")
        elif option == 4:
            target_ride = None
            for ride in manager.rides:
                if ride.status == 'IN-PROGRESS' and ride.driver == driver:
                    target_ride = ride
                    break
            if target_ride:
                manager.complete_ride(target_ride, driver)
            else:
                print("No Ride in progress!")
        elif option == 5:
            manager.view_driver_history(driver)
        elif option == 6:
            return
        else:
            print("Invalid choice")

if __name__ == "__main__":
    manager = RideManager()
    login_system(manager)

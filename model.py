class Ride:
    def __init__(self, ride_id, pickup, destination, student, status):
        self.ride_id = ride_id
        self.pickup = pickup
        self.destination = destination
        self.student = student
        self.status = status
        self.driver = None

class Student:
    def __init__(self, name, student_id, department, level):
        self.name = name
        self.student_id = student_id
        self.department = department
        self.level = level 
class Driver:
    def __init__(self, name, driver_id, license_number):
        self.name = name
        self.driver_id = driver_id
        self.license_number = license_number
        self.status = 'AVAILABLE'

class Vehicle:
    def __init__(self, model, plate_no, vehicle_type):
        self.model = model
        self.plate_no = plate_no
        self.vehicle_type = vehicle_type


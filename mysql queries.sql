CREATE DATABASE hospital_db;

USE hospital_db;

SHOW TABLES;
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'doctor', 'patient') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE departments (
    department_id INT AUTO_INCREMENT PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);
select * from users;
select * from departments;


CREATE TABLE doctors (
    doctor_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE,
    department_id INT NOT NULL,
    doctor_name VARCHAR(100) NOT NULL,
    specialization VARCHAR(100),
    phone VARCHAR(20),
    consultation_fee DECIMAL(10,2),

    FOREIGN KEY (user_id)
        REFERENCES users(user_id),

    FOREIGN KEY (department_id)
        REFERENCES departments(department_id)
);
CREATE TABLE patients (
    patient_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE,
    patient_name VARCHAR(100) NOT NULL,
    gender ENUM('Male', 'Female', 'Other'),
    date_of_birth DATE,
    phone VARCHAR(20),
    email VARCHAR(255),

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
);
SHOW TABLES;
CREATE TABLE appointments (
    appointment_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    appointment_date DATETIME NOT NULL,

    status ENUM(
        'Pending',
        'Confirmed',
        'Completed',
        'Cancelled'
    ) DEFAULT 'Pending',

    reason TEXT,

    FOREIGN KEY (patient_id)
        REFERENCES patients(patient_id),

    FOREIGN KEY (doctor_id)
        REFERENCES doctors(doctor_id)
);
describe appointments;
show tables;
CREATE TABLE prescriptions (
    prescription_id INT AUTO_INCREMENT PRIMARY KEY,
    appointment_id INT NOT NULL UNIQUE,
    diagnosis TEXT NOT NULL,
    notes TEXT,
    prescription_date TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (appointment_id)
        REFERENCES appointments(appointment_id)
);
describe prescriptions;
show tables;
CREATE TABLE medicines (
    medicine_id INT AUTO_INCREMENT PRIMARY KEY,
    medicine_name VARCHAR(100) NOT NULL,
    manufacturer VARCHAR(100),
    price DECIMAL(10,2) NOT NULL,
    stock_quantity INT DEFAULT 0,
    expiry_date DATE
);
describe medicines;
CREATE TABLE prescription_details (
    detail_id INT AUTO_INCREMENT PRIMARY KEY,

    prescription_id INT NOT NULL,
    medicine_id INT NOT NULL,

    dosage VARCHAR(100),
    frequency VARCHAR(100),
    duration VARCHAR(50),

    FOREIGN KEY (prescription_id)
        REFERENCES prescriptions(prescription_id),

    FOREIGN KEY (medicine_id)
        REFERENCES medicines(medicine_id),

    UNIQUE (prescription_id, medicine_id)
);
describe prescription_details;

CREATE TABLE bills (
    bill_id INT AUTO_INCREMENT PRIMARY KEY,

    appointment_id INT NOT NULL UNIQUE,

    consultation_fee DECIMAL(10,2) DEFAULT 0,
    medicine_charge DECIMAL(10,2) DEFAULT 0,
    other_charge DECIMAL(10,2) DEFAULT 0,

    total_amount DECIMAL(10,2) NOT NULL,

    payment_status ENUM(
        'Unpaid',
        'Partial',
        'Paid'
    ) DEFAULT 'Unpaid',

    FOREIGN KEY (appointment_id)
        REFERENCES appointments(appointment_id)
);
describe bills;
CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,

    bill_id INT NOT NULL,

    amount DECIMAL(10,2) NOT NULL,

    payment_method ENUM(
        'Cash',
        'Card',
        'Mobile Banking'
    ),

    payment_date TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (bill_id)
        REFERENCES bills(bill_id)
);
describe payments;

INSERT INTO departments
(department_name, description)
VALUES
('Cardiology', 'Heart and cardiovascular treatment'),
('Neurology', 'Brain and nervous system treatment'),
('Orthopedics', 'Bone and joint treatment'),
('Dermatology', 'Skin related treatment'),
('Pediatrics', 'Medical care for children'),
('General Medicine', 'General health consultation');
select * from departments;

INSERT INTO users
(username, password_hash, role)
VALUES
('admin01', 'demo_hash_admin', 'admin'),
('doctor01', 'demo_hash_doctor1', 'doctor'),
('doctor02', 'demo_hash_doctor2', 'doctor'),
('patient01', 'demo_hash_patient1', 'patient'),
('patient02', 'demo_hash_patient2', 'patient');
select * from users;
INSERT INTO doctors
(user_id, department_id, doctor_name,
specialization, phone, consultation_fee)
VALUES
(2, 1, 'Dr. Rahim Ahmed',
'Cardiologist', '01711111111', 1000.00),

(3, 2, 'Dr. Karim Hasan',
'Neurologist', '01822222222', 1200.00);
select * from doctors;
INSERT INTO patients
(user_id, patient_name, gender,
date_of_birth, phone, address)
VALUES
(4, 'Abdullah Khan', 'Male',
'2000-05-15', '01933333333', 'Savar, Dhaka'),

(5, 'Nusrat Jahan', 'Female',
'2002-08-20', '01644444444', 'Dhanmondi, Dhaka');
INSERT INTO medicines
(medicine_name, manufacturer, price,
stock_quantity, expiry_date)
VALUES
('Napa', 'Beximco', 2.00, 500, '2027-12-31'),

('Seclo', 'Square', 6.00, 300, '2027-10-31'),

('Napa Extend', 'Beximco', 5.00, 200, '2027-09-30'),

('Ace', 'Square', 2.00, 400, '2027-11-30'),

('Monas', 'Square', 10.00, 150, '2027-08-31');

INSERT INTO appointments
(patient_id, doctor_id, appointment_date,
status, reason)
VALUES
(1, 1, '2026-11-10 10:00:00',
'Completed', 'Chest pain'),

(2, 2, '2026-11-11 11:30:00',
'Completed', 'Frequent headache');
INSERT INTO prescriptions
(appointment_id, diagnosis, notes)
VALUES
(1, 'Mild cardiac condition',
'Regular checkup recommended'),

(2, 'Migraine',
'Avoid excessive stress and maintain sleep schedule');
INSERT INTO prescription_details
(prescription_id, medicine_id,
dosage, frequency, duration)
VALUES
(1, 1, '1 Tablet', 'Twice daily', '5 Days'),

(1, 2, '1 Capsule', 'Once daily', '7 Days'),

(2, 3, '1 Tablet', 'Twice daily', '5 Days'),

(2, 5, '1 Tablet', 'Once daily', '3 Days');

INSERT INTO bills
(appointment_id, consultation_fee,
medicine_charge, other_charge,
total_amount, payment_status)
VALUES
(1, 1000.00, 100.00, 50.00,
1150.00, 'Paid'),

(2, 1200.00, 150.00, 50.00,
1400.00, 'Partial');

INSERT INTO payments
(bill_id, amount, payment_method)
VALUES
(1, 1150.00, 'Cash'),

(2, 700.00, 'Mobile Banking');
select * from appointments;
describe appointments;
select * from doctors;
select * from  patients;
select doctor_name, specialization
from doctors;
SELECT *
FROM doctors
WHERE consultation_fee > 1000;
SELECT *
FROM appointments
ORDER BY appointment_date DESC;
SELECT
    p.patient_name,
    a.appointment_date,
    a.status
FROM patients p
INNER JOIN appointments a
ON p.patient_id = a.patient_id;

SELECT
    d.doctor_name,
    dep.department_name
FROM doctors d
INNER JOIN departments dep
ON d.department_id = dep.department_id;

SELECT
    dep.department_name,
    COUNT(d.doctor_id) AS total_doctors
FROM departments dep
LEFT JOIN doctors d
ON dep.department_id = d.department_id
GROUP BY dep.department_id, dep.department_name;

SELECT
    p.patient_name,
    d.doctor_name,
    a.appointment_date,
    a.status
FROM appointments a
INNER JOIN patients p
ON a.patient_id = p.patient_id
INNER JOIN doctors d
ON a.doctor_id = d.doctor_id;
SELECT SUM(amount) AS total_payment
FROM payments;

SELECT
    dep.department_name,
    COUNT(d.doctor_id) AS total_doctors
FROM departments dep
LEFT JOIN doctors d
ON dep.department_id = d.department_id
GROUP BY dep.department_id, dep.department_name
HAVING COUNT(d.doctor_id) > 0;

SELECT
    payment_method,
    SUM(amount) AS total_amount
FROM payments
GROUP BY payment_method;

SELECT
    p.patient_name,
    COUNT(a.appointment_id) AS total_appointments
FROM patients p
LEFT JOIN appointments a
ON p.patient_id = a.patient_id
GROUP BY p.patient_id, p.patient_name;

SELECT doctor_name, consultation_fee
FROM doctors
WHERE consultation_fee > (
    SELECT AVG(consultation_fee)
    FROM doctors
);
CREATE VIEW patient_appointment_report AS
SELECT
    p.patient_name,
    d.doctor_name,
    a.appointment_date,
    a.status
FROM appointments a
JOIN patients p ON a.patient_id = p.patient_id
JOIN doctors d ON a.doctor_id = d.doctor_id;
SELECT * FROM patient_appointment_report;

DELIMITER //

CREATE PROCEDURE GetAllPatients()
BEGIN
    SELECT * FROM patients;
END //

DELIMITER ;
CALL GetAllPatients();
DELIMITER //

CREATE TRIGGER reduce_medicine_stock
AFTER INSERT ON prescription_details
FOR EACH ROW
BEGIN
    UPDATE medicines
    SET stock_quantity = stock_quantity - 1
    WHERE medicine_id = NEW.medicine_id;
END //

DELIMITER ;
use hospital_db;
select * from patients;
USE hospital_db;

ALTER TABLE patients
ADD COLUMN email VARCHAR(100) UNIQUE AFTER phone;
DELETE FROM patients
WHERE patient_id = 3;
select * from patients;
update patients
set patient_id=3
where patient_id=4;
select * from patients;
describe doctors;
select * from doctors;
describe departments;
describe appointments;
use hospital_db;
update patients
set patient_id=4
where patient_id=5;
describe users;
SELECT user_id, username, role
FROM users;
SELECT username,
       LEFT(password_hash, 20) AS hash_preview
FROM users;
UPDATE users
SET password_hash = 'scrypt:32768:8:1$gY9ZRzy8rnWvEf5P$a5c42a5237c36f9df1098084ba0e2d958e09985a6e2fee03f7583e58fa97bd30b23745529059707692168e2e10c3dfa9cef5ffa3457484186e93af976821f7cd'
WHERE username = 'admin01';
SELECT user_id, username, role
FROM users
WHERE username = 'admin01';
describe departments;
select * from departments;
select * from appointments;
DESCRIBE prescriptions;
DESCRIBE medicines;
DESCRIBE bills;
select * from patients;

set sql_safe_updates =0;
update patients
set patient_name='rasel'
where patient_name='mamun';
DESCRIBE prescription_details;
use hospital_db;
select * from patients;
SELECT user_id, username, role
FROM users;
UPDATE users
SET username = 'Mamun'
WHERE username = 'admin01'
AND role = 'admin';
SELECT user_id, username, role
FROM users
WHERE role = 'admin';
select * from departments;
update departments
set department_name="Kideney and Neffron"
where department_name="General Medicine";
ALTER TABLE doctors
ADD COLUMN image_filename VARCHAR(255) NULL;
USE hospital_db;

DESCRIBE patients;
ALTER TABLE patients
ADD COLUMN address VARCHAR(255);
DESCRIBE patients;
insert INTO patients
(user_id, patient_name, gender, date_of_birth, phone, address)
VALUES
(4, 'Abdullah Khan', 'Male', '2000-05-15', '01933333333', 'Savar, Dhaka'),
(5, 'Nusrat Jahan', 'Female', '2002-08-20', '01644444444', 'Dhanmondi, Dhaka');
SELECT * FROM users;
USE hospital_db;

ALTER TABLE doctors
ADD COLUMN image_filename VARCHAR(255) NULL;

USE hospital_db;

SHOW CREATE TABLE appointments;
SHOW COLUMNS FROM appointments;
SHOW CREATE TABLE appointments;
USE hospital_db;

SELECT * FROM patients;

SELECT * FROM doctors;

SELECT * FROM appointments;

SELECT * FROM prescriptions;

SELECT * FROM bills;
USE hospital_db;

DESCRIBE bills;
DESCRIBE appointments;
DESCRIBE medicines;

SELECT * FROM bills;
SELECT COUNT(*) AS total_appointments FROM appointments;
SELECT COUNT(*) AS total_medicines FROM medicines;
SELECT * FROM appointments;
SELECT * FROM bills;
USE hospital_db;

SHOW TABLES;

SELECT
    (SELECT COUNT(*) FROM patients) AS patients,
    (SELECT COUNT(*) FROM doctors) AS doctors,
    (SELECT COUNT(*) FROM appointments) AS appointments,
    (SELECT COUNT(*) FROM medicines) AS medicines,
    (SELECT COUNT(*) FROM bills) AS bills;
    SELECT * FROM appointments;
   
   SELECT patient_id, patient_name FROM patients;

SELECT doctor_id, doctor_name FROM doctors;
USE hospital_db;

INSERT INTO appointments
(patient_id, doctor_id, appointment_date, status, reason)
VALUES
(1, 1, '2026-11-29 10:00:00', 'Confirmed', 'Regular health checkup'),
(2, 2, '2026-11-29 11:30:00', 'Pending', 'Frequent headache');

use hospital_db;

SELECT * FROM appointments;
SELECT * FROM patients;
select  * from bills;
select * from departments;
select *  from doctors;
select * from medicines;
select * from payments;
select * from prescription_details;
select * from prescriptions;
select * from users;
select * from medicines;
describe medicines;
insert into medicines
values 
(2,'xphin','Delta',100,10,'2028-10-10');
use hospital_db;
select * from patients;
delete from patients
where patient_id=1;
insert into patients
values
(4,"abu","Male",'2002-12-12',01710073950,'abu40@gmail.com','savar');
select * from users;
ALTER TABLE patients
DROP FOREIGN KEY patients_ibfk_1;
DESC patients;
INSERT INTO patients
(user_id, patient_name, gender, date_of_birth, phone, email)
VALUES
(NULL, 'Abu', 'Male', '2002-12-12',
'01710073950', 'abu40@gmail.com');

where patient_name='Abu';
set sql_safe_updates=0;
delete from patients
where patient_name='Abu';
select * from doctors;
update patients
set gender='female'
where patient_id=1;
insert into patients(user_id,patient_name,gender,date_of_birth,phone,email)
values
(Null,'rabbi','male','2002-12-12','017100940','rabbi70@gamil.com');
desc patients;
DESC users;
SHOW CREATE TABLE patients;
desc doctors;

insert into doctors(user_id,department_id,doctor_name,specialization,phone,consultation_fee,image_filename)
values
(null,2,'Dr.Hasan','Neurologist','01020233',1200,'null');
select * from appointments;
select * from bills;
delete from appointments
where doctor_id=2;
delete from doctors
where doctor_name='Dr. Karim Hasan';
select * from doctors;
use hospital_db;
select * from appointments;
select * from bills;

insert into bills
select * from departments;
select * from doctors;
desc doctors;

select * from medicines;
select * from patients;
select * from payments;
select * from prescriptions;
select * from users;
insert into doctors(department_id,doctor_name,specialization,phone,consultation_fee,image_filename)
values
(1,'Dr.Matul','cardiologist','01710079299',1200,'null');
 insert into doctors(department_id,doctor_name,specialization,phone,consultation_fee,image_filename)
values
(2,'Dr.karim','neurologist','01710079298',1200,'null');
set sql_safe_updates=0;

update doctors
set consultation_fee = 1300
where doctor_name='Dr.Matul';
 delete from doctors
 where doctor_id =5;
 delete from appointments
 where appointment_id=7;
 delete from bills
 where bill_id=2;
 select patient_name ,date_of_birth
 from patients
 order by patient_name;
 insert into medicines(medicine_name,manufacturer,price,stock_quantity,expiry_date)
 values
 ('algin','Square',100.00,100,'2029-11-11' );
delete from medicines
where medicine_id=1;
use hospital_db;
SELECT * FROM appointments;
SELECT * FROM patients;
select  * from bills;
select * from departments;
select *  from doctors;
select * from medicines;
select * from payments;
select * from prescription_details;
select * from prescriptions;
select * from users;
select * from medicines;
insert into doctors(department_id,doctor_name,specialization,phone,consultation_fee,image_filename)
values
(1,'Dr.Hasan','cardiologist','0192838474',1200,'null');
use hospital_db;
insert into doctors(department_id,doctor_name,specialization,phone,consultation_fee,image_filename)
values
(2,'Dr.Matul','neurologist','0192838474',1200,'null');
update doctors
set phone='0192388588'
where doctor_id=7;
delete from doctors
where doctor_id=7;
delete from appointments
where appointment_id=8;
delete from prescriptions
where prescription_id=1;
select * from doctors;
insert into doctors(department_id,doctor_name,specialization,phone,consultation_fee,image_filename)
values
(2,'Dr.sajib','neurologist','01828383884',1200,'null');
insert into doctors(department_id,doctor_name,specialization,phone,consultation_fee,image_filename)
values
(2,'Dr.jannatul','neurologist','01919199292',1200,'null');
select * from appointments;

insert into appointments(patient_id,doctor_id,appointment_date, status ,reason)
values
(2,9,'2026-12-12','pending','headeche');
use hospital_db;
SELECT * FROM appointments;
SELECT * FROM patients;
select  * from bills;
select * from departments;
select *  from doctors;
select * from medicines;
select * from payments;
select * from prescription_details;
select * from prescriptions;

select * from users;
select * from medicines;
insert into prescriptions(appointment_id,diagnosis,notes,prescription_date)
values
(9,'little damage in brain nerve','take rest ','2026-12-23');
delete from appointments
where appointment_id=9;
use hospital_db;
insert into patients(patient_name,gender,date_of_birth,phone,email,address)
values
('tonmoy','male','2002-12-12','013202002','tonmoy@gmail.com','savar');
delete from patients
where patient_id=6;

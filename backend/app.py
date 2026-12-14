import os
import uuid

from flask import Flask, jsonify, request, render_template, redirect, url_for, session
from database import get_connection
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
DOCTOR_UPLOAD_FOLDER = os.path.join(
    app.root_path, 'static', 'uploads', 'doctors'
)

ALLOWED_DOCTOR_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

os.makedirs(DOCTOR_UPLOAD_FOLDER, exist_ok=True)


def allowed_doctor_image(filename):
    return (
        '.' in filename
        and filename.rsplit('.', 1)[1].lower()
        in ALLOWED_DOCTOR_EXTENSIONS
    )


def save_doctor_image(file):
    if not file or not file.filename:
        return None

    original_name = secure_filename(file.filename)

    if not allowed_doctor_image(original_name):
        raise ValueError("Only PNG, JPG, JPEG and WEBP images are allowed.")

    extension = original_name.rsplit('.', 1)[1].lower()
    new_filename = f"{uuid.uuid4().hex}.{extension}"

    file.save(os.path.join(DOCTOR_UPLOAD_FOLDER, new_filename))

    return new_filename


def remove_doctor_image(filename):
    if not filename:
        return

    safe_name = os.path.basename(filename)
    image_path = os.path.join(DOCTOR_UPLOAD_FOLDER, safe_name)

    if os.path.isfile(image_path):
        os.remove(image_path)

app.secret_key = 'medicare_hospital_secret_key_2026'

# Home Page
@app.route('/')
def home():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    connection = None
    cursor = None

    try:
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            return render_template(
                'login.html',
                error="Please enter username and password."
            )

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT user_id, username, password_hash, role
            FROM users
            WHERE username = %s OR user_id = %s
        """

        cursor.execute(query, (username, username))
        user = cursor.fetchone()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['role'] = user['role']

            return redirect(url_for('dashboard'))

        return render_template(
            'login.html',
            error="Invalid username or password!"
        )

    except Exception as e:
        return render_template(
            'login.html',
            error=f"Login error: {str(e)}"
        )

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


# Test Database Connection
@app.route('/test-db')
def test_database():
    try:
        connection = get_connection()

        if connection.is_connected():
            connection.close()

            return jsonify({
                "message": "Database Connected Successfully!"
            })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


# Get All Patients
@app.route('/api/patients', methods=['GET'])
def get_patients():
    connection = None
    cursor = None

    try:
        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        query = "SELECT * FROM patients"

        cursor.execute(query)

        patients = cursor.fetchall()

        return jsonify({
            "message": "Patients retrieved successfully!",
            "total_patients": len(patients),
            "patients": patients
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
   
# Add New Patient

# Add New Patient
@app.route('/patients', methods=['POST'])
def add_patient():
    connection = None
    cursor = None

    try:
        data = request.get_json()

        if not data or not data.get('patient_name'):
            return jsonify({
                "error": "Patient name is required!"
            }), 400

        connection = get_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO patients
            (patient_name, gender, date_of_birth, phone, email, address)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            data.get('patient_name'),
            data.get('gender'),
            data.get('date_of_birth') or None,
            data.get('phone'),
            data.get('email') or None,
            data.get('address')
        )

        cursor.execute(query, values)
        connection.commit()

        new_patient_id = cursor.lastrowid

        return jsonify({
            "message": "Patient added successfully!",
            "patient_id": new_patient_id
        }), 201

    except Exception as e:
        if connection:
            connection.rollback()

        return jsonify({
            "error": str(e)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

         # Get All Doctors with Department Name
         # ===============================
# UPDATE PATIENT
# ===============================
@app.route("/api/patients/<int:patient_id>", methods=["PUT"])
def update_patient(patient_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        data = request.get_json(silent=True) or {}

        patient_name = data.get("patient_name", "").strip()
        gender = data.get("gender", "").strip()

        if not patient_name or not gender:
            return jsonify({"error": "Patient name and gender are required."}), 400

        cursor.execute(
            "SELECT patient_id FROM patients WHERE patient_id = %s",
            (patient_id,)
        )

        if not cursor.fetchone():
            return jsonify({"error": "Patient not found."}), 404

        cursor.execute("""
            UPDATE patients
            SET patient_name = %s,
                gender = %s,
                date_of_birth = %s,
                phone = %s,
                email = %s,
                address = %s
            WHERE patient_id = %s
        """, (
            patient_name,
            gender,
            data.get("date_of_birth") or None,
            data.get("phone") or None,
            data.get("email") or None,
            data.get("address") or None,
            patient_id
        ))

        conn.commit()

        return jsonify({"message": "Patient updated successfully!"}), 200

    except Exception as e:
        conn.rollback()
        print("Update patient error:", e)
        return jsonify({"error": "Could not update patient."}), 500

    finally:
        cursor.close()
        conn.close()


# ===============================
# DELETE PATIENT
# ===============================
@app.route("/api/patients/<int:patient_id>", methods=["DELETE"])
def delete_patient(patient_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT patient_id FROM patients WHERE patient_id = %s",
            (patient_id,)
        )

        if not cursor.fetchone():
            return jsonify({"error": "Patient not found."}), 404

        # Do not delete a patient who has appointment records
        cursor.execute(
            "SELECT appointment_id FROM appointments WHERE patient_id = %s LIMIT 1",
            (patient_id,)
        )

        if cursor.fetchone():
            return jsonify({
                "error": "This patient has appointment records. You cannot delete this patient."
            }), 409

        cursor.execute(
            "DELETE FROM patients WHERE patient_id = %s",
            (patient_id,)
        )

        conn.commit()

        return jsonify({"message": "Patient deleted successfully!"}), 200

    except Exception as e:
        conn.rollback()
        print("Delete patient error:", e)
        return jsonify({
            "error": "Could not delete patient. This record may be linked to other hospital records."
        }), 500

    finally:
        cursor.close()
        conn.close()

# Get All Doctors
@app.route('/api/doctors', methods=['GET'])
def get_doctors():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        search = request.args.get('search', '').strip()
        department_id = request.args.get('department_id', '').strip()

        keyword = f"%{search}%"

        query = """
            SELECT
                d.doctor_id,
                d.user_id,
                d.department_id,
                d.doctor_name,
                d.specialization,
                d.phone,
                d.consultation_fee,
                d.image_filename,
                dp.department_name
            FROM doctors d
            INNER JOIN departments dp
                ON d.department_id = dp.department_id
            WHERE (
                d.doctor_name LIKE %s
                OR d.specialization LIKE %s
                OR dp.department_name LIKE %s
            )
        """

        values = [keyword, keyword, keyword]

        if department_id:
            query += " AND d.department_id = %s"
            values.append(department_id)

        query += " ORDER BY d.doctor_id DESC"

        cursor.execute(query, tuple(values))
        doctors = cursor.fetchall()

        return jsonify({
            "message": "Doctors retrieved successfully!",
            "total_doctors": len(doctors),
            "doctors": doctors
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


# Add New Doctor
@app.route('/api/doctors', methods=['POST'])
def add_doctor():
    connection = None
    cursor = None
    uploaded_image = None

    try:
        data = request.form

        if not data.get('doctor_name') or not data.get('department_id'):
            return jsonify({
                "error": "Doctor name and department are required!"
            }), 400

        image_file = request.files.get('doctor_image')

        if image_file and image_file.filename:
            uploaded_image = save_doctor_image(image_file)

        connection = get_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO doctors
            (
                user_id,
                department_id,
                doctor_name,
                specialization,
                phone,
                consultation_fee,
                image_filename
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            data.get('user_id') or None,
            data.get('department_id'),
            data.get('doctor_name'),
            data.get('specialization') or None,
            data.get('phone') or None,
            data.get('consultation_fee') or None,
            uploaded_image
        )

        cursor.execute(query, values)
        doctor_id = cursor.lastrowid

        connection.commit()

        return jsonify({
            "message": "Doctor added successfully!",
            "doctor_id": doctor_id
        }), 201

    except ValueError as e:
        if uploaded_image:
            remove_doctor_image(uploaded_image)
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        if connection:
            connection.rollback()

        if uploaded_image:
            remove_doctor_image(uploaded_image)

        return jsonify({"error": str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


# Update Doctor
@app.route('/api/doctors/<int:doctor_id>', methods=['PUT'])
def update_doctor(doctor_id):
    connection = None
    cursor = None
    uploaded_image = None
    update_committed = False

    try:
        data = request.form

        if not data.get('doctor_name') or not data.get('department_id'):
            return jsonify({
                "error": "Doctor name and department are required!"
            }), 400

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT image_filename FROM doctors WHERE doctor_id = %s",
            (doctor_id,)
        )

        existing_doctor = cursor.fetchone()

        if not existing_doctor:
            return jsonify({"error": "Doctor not found!"}), 404

        old_image = existing_doctor.get('image_filename')

        image_file = request.files.get('doctor_image')

        if image_file and image_file.filename:
            uploaded_image = save_doctor_image(image_file)
            image_filename = uploaded_image
        else:
            image_filename = old_image

        query = """
            UPDATE doctors
            SET
                user_id = %s,
                department_id = %s,
                doctor_name = %s,
                specialization = %s,
                phone = %s,
                consultation_fee = %s,
                image_filename = %s
            WHERE doctor_id = %s
        """

        values = (
            data.get('user_id') or None,
            data.get('department_id'),
            data.get('doctor_name'),
            data.get('specialization') or None,
            data.get('phone') or None,
            data.get('consultation_fee') or None,
            image_filename,
            doctor_id
        )

        cursor.execute(query, values)
        connection.commit()
        update_committed = True

        if uploaded_image and old_image:
            remove_doctor_image(old_image)

        return jsonify({
            "message": "Doctor updated successfully!"
        })

    except ValueError as e:
        if uploaded_image:
            remove_doctor_image(uploaded_image)
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        if connection and not update_committed:
            connection.rollback()

        if uploaded_image and not update_committed:
            remove_doctor_image(uploaded_image)

        return jsonify({"error": str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()



# Delete Doctor
@app.route('/api/doctors/<int:doctor_id>', methods=['DELETE'])
def delete_doctor(doctor_id):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT image_filename FROM doctors WHERE doctor_id = %s",
            (doctor_id,)
        )

        doctor = cursor.fetchone()

        if not doctor:
            return jsonify({"error": "Doctor not found!"}), 404

        # Check whether doctor has appointments
        cursor.execute(
            "SELECT appointment_id FROM appointments WHERE doctor_id = %s LIMIT 1",
            (doctor_id,)
        )

        if cursor.fetchone():
            return jsonify({
                "error": "This doctor has appointment records. You cannot delete this doctor."
            }), 409

        image_filename = doctor.get('image_filename')

        cursor.execute(
            "DELETE FROM doctors WHERE doctor_id = %s",
            (doctor_id,)
        )

        connection.commit()

        if image_filename:
            remove_doctor_image(image_filename)

        return jsonify({
            "message": "Doctor deleted successfully!"
        }), 200

    except Exception as e:
        if connection:
            connection.rollback()

        return jsonify({"error": str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route('/dashboard')
def dashboard():
    

    if 'user_id' not in session:
        return redirect(url_for('home'))

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        # Total Patients
        cursor.execute("SELECT COUNT(*) AS total FROM patients")
        patients = cursor.fetchone()['total']

        # Total Doctors
        cursor.execute("SELECT COUNT(*) AS total FROM doctors")
        doctors = cursor.fetchone()['total']

        # Total Appointments
        cursor.execute("SELECT COUNT(*) AS total FROM appointments")
        appointments = cursor.fetchone()['total']

        # Total Medicines
        cursor.execute("SELECT COUNT(*) AS total FROM medicines")
        medicines = cursor.fetchone()['total']

        # Payment Overview from bills table
        cursor.execute("""
            SELECT
                COALESCE(SUM(total_amount), 0) AS total_billed,

                COALESCE(SUM(
                    CASE
                        WHEN payment_status = 'Paid'
                        THEN total_amount ELSE 0
                    END
                ), 0) AS paid_amount,

                COALESCE(SUM(
                    CASE
                        WHEN payment_status = 'Unpaid'
                        THEN total_amount ELSE 0
                    END
                ), 0) AS unpaid_amount,

                COALESCE(SUM(
                    CASE
                        WHEN payment_status = 'Partial'
                        THEN total_amount ELSE 0
                    END
                ), 0) AS partial_amount

            FROM bills
        """)

        payment = cursor.fetchone()

        total_billed = float(payment['total_billed'])
        paid_amount = float(payment['paid_amount'])
        unpaid_amount = float(payment['unpaid_amount'])
        partial_amount = float(payment['partial_amount'])

        # Revenue = fully paid bill amount
        revenue = paid_amount

        return render_template(
            'dashboard.html',
            patients=patients,
            doctors=doctors,
            appointments=appointments,
            medicines=medicines,
            revenue=revenue,
            total_billed=total_billed,
            paid_amount=paid_amount,
            unpaid_amount=unpaid_amount,
            partial_amount=partial_amount
        )

    except Exception as e:
        return f"Dashboard Error: {str(e)}", 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()



@app.route('/doctors')
def doctors_page():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                d.doctor_id,
                d.user_id,
                d.department_id,
                d.doctor_name,
                d.specialization,
                d.phone,
                d.consultation_fee,
                dp.department_name
            FROM doctors d
            INNER JOIN departments dp
            ON d.department_id = dp.department_id
            ORDER BY d.doctor_id DESC
        """)

        doctors = cursor.fetchall()

        cursor.execute("""
            SELECT department_id, department_name
            FROM departments
            ORDER BY department_name
        """)

        departments = cursor.fetchall()

        return render_template(
            'doctors.html',
            doctors=doctors,
            departments=departments
        )

    except Exception as e:
        return f"Doctor Page Error: {str(e)}", 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()




@app.route('/appointments')
def appointments_page():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        # Load Patients
        cursor.execute("""
            SELECT patient_id, patient_name
            FROM patients
            ORDER BY patient_name
        """)
        patients = cursor.fetchall()

        # Load Departments
        cursor.execute("""
            SELECT department_id, department_name
            FROM departments
            ORDER BY department_name
        """)
        departments = cursor.fetchall()

        # Load Doctors with Department Information
        cursor.execute("""
            SELECT
                d.doctor_id,
                d.doctor_name,
                d.department_id,
                dep.department_name
            FROM doctors d
            JOIN departments dep
                ON d.department_id = dep.department_id
            ORDER BY d.doctor_name
        """)
        doctors = cursor.fetchall()

        return render_template(
            'appointments.html',
            patients=patients,
            doctors=doctors,
            departments=departments
        )

    except Exception as e:
        return f"Appointment Page Error: {str(e)}", 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route('/api/appointments', methods=['GET'])
def get_appointments():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        search = request.args.get('search', '').strip()
        keyword = f"%{search}%"

        query = """
            SELECT
                a.appointment_id,
                a.patient_id,
                a.doctor_id,
                a.appointment_date,
                a.status,
                a.reason,
                p.patient_name,
                d.doctor_name
            FROM appointments a
            INNER JOIN patients p
                ON a.patient_id = p.patient_id
            INNER JOIN doctors d
                ON a.doctor_id = d.doctor_id
            WHERE p.patient_name LIKE %s
               OR d.doctor_name LIKE %s
               OR a.status LIKE %s
               OR a.reason LIKE %s
            ORDER BY a.appointment_date DESC
        """

        cursor.execute(query, (keyword, keyword, keyword, keyword))
        appointments = cursor.fetchall()

        for appointment in appointments:
            appointment['appointment_date'] = appointment['appointment_date'].strftime('%Y-%m-%dT%H:%M')

        return jsonify({
            "total_appointments": len(appointments),
            "appointments": appointments
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route('/api/appointments', methods=['POST'])
def add_appointment():

    connection = None
    cursor = None

    try:
        data = request.get_json()

        patient_id = data.get('patient_id')
        doctor_id = data.get('doctor_id')
        appointment_date = data.get('appointment_date')
        status = data.get('status', 'Pending')
        reason = data.get('reason', '')

        if not patient_id or not doctor_id or not appointment_date:
            return jsonify({
                "error": "Patient, Doctor and Appointment Date are required."
            }), 400

        connection = get_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO appointments
            (patient_id, doctor_id, appointment_date, status, reason)
            VALUES (%s, %s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                int(patient_id),
                int(doctor_id),
                appointment_date.replace('T', ' '),
                status,
                reason
            )
        )

        connection.commit()

        return jsonify({
            "message": "Appointment added successfully!",
            "appointment_id": cursor.lastrowid
        }), 201

    except Exception as e:
        if connection:
            connection.rollback()

        return jsonify({"error": str(e)}), 500
    

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

@app.route('/api/appointments/<int:appointment_id>', methods=['PUT'])
def update_appointment(appointment_id):
    connection = None
    cursor = None
    try:
        data = request.get_json()

        connection = get_connection()
        cursor = connection.cursor()

        query = """
            UPDATE appointments
            SET patient_id = %s,
                doctor_id = %s,
                appointment_date = %s,
                status = %s,
                reason = %s
            WHERE appointment_id = %s
        """

        cursor.execute(query, (
            int(data['patient_id']),
            int(data['doctor_id']),
            data['appointment_date'].replace('T', ' '),
            data['status'],
            data.get('reason', ''),
            appointment_id
        ))

        connection.commit()

        return jsonify({"message": "Appointment updated successfully!"})

    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()

@app.route('/api/appointments/<int:appointment_id>', methods=['DELETE'])
def delete_appointment(appointment_id):
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM appointments WHERE appointment_id = %s",
            (appointment_id,)
        )

        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({"error": "Appointment not found"}), 404

        return jsonify({"message": "Appointment deleted successfully!"})

    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()





@app.route('/prescriptions')
def prescriptions_page():
    return render_template('prescriptions.html')


@app.route('/api/prescriptions', methods=['GET'])
def get_prescriptions():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                p.prescription_id,
                p.appointment_id,
                p.diagnosis,
                p.notes,
                p.prescription_date,
                a.patient_id,
                pt.patient_name,
                a.doctor_id,
                d.doctor_name
            FROM prescriptions p
            JOIN appointments a
                ON p.appointment_id = a.appointment_id
            JOIN patients pt
                ON a.patient_id = pt.patient_id
            JOIN doctors d
                ON a.doctor_id = d.doctor_id
            ORDER BY p.prescription_id DESC
        """)

        prescriptions = cursor.fetchall()

        for item in prescriptions:
            if item.get('prescription_date'):
                item['prescription_date'] = item['prescription_date'].strftime('%Y-%m-%d %H:%M:%S')

        return jsonify(prescriptions)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route('/api/prescriptions', methods=['POST'])
def add_prescription():
    data = request.get_json()

    connection = None
    cursor = None

    try:
        appointment_id = data.get('appointment_id')
        diagnosis = data.get('diagnosis', '').strip()
        notes = data.get('notes', '').strip()

        if not appointment_id or not diagnosis:
            return jsonify({'error': 'Appointment and diagnosis are required'}), 400

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO prescriptions
            (appointment_id, diagnosis, notes)
            VALUES (%s, %s, %s)
        """, (appointment_id, diagnosis, notes or None))

        connection.commit()

        return jsonify({'message': 'Prescription added successfully'}), 201

    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({'error': str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
            
@app.route('/medicines')
def medicines_page():
    return render_template('medicines.html')

@app.route('/api/prescriptions/<int:prescription_id>', methods=['PUT', 'DELETE'])
def manage_prescription(prescription_id):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        if request.method == 'PUT':
            data = request.get_json()

            diagnosis = data.get('diagnosis', '').strip()
            notes = data.get('notes', '').strip()

            if not diagnosis:
                return jsonify({'error': 'Diagnosis is required'}), 400

            cursor.execute("""
                UPDATE prescriptions
                SET diagnosis = %s, notes = %s
                WHERE prescription_id = %s
            """, (diagnosis, notes or None, prescription_id))

            connection.commit()

            return jsonify({'message': 'Prescription updated successfully'})

               # First delete child records
        cursor.execute("""
            DELETE FROM prescription_details
            WHERE prescription_id = %s
        """, (prescription_id,))

        # Then delete parent record
        cursor.execute("""
            DELETE FROM prescriptions
            WHERE prescription_id = %s
        """, (prescription_id,))

        connection.commit()

        return jsonify({
            'message': 'Prescription deleted successfully'
        })


    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({'error': str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route('/api/medicines', methods=['GET'])
def get_medicines():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT medicine_id, medicine_name, manufacturer,
                   price, stock_quantity, expiry_date
            FROM medicines
            ORDER BY medicine_id DESC
        """)

        medicines = cursor.fetchall()

        for medicine in medicines:
            if medicine.get('expiry_date'):
                medicine['expiry_date'] = medicine['expiry_date'].strftime('%Y-%m-%d')

        for medicine in medicines:
            medicine['price'] = float(medicine['price'])

        return jsonify(medicines)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route('/api/medicines', methods=['POST'])
def add_medicine():
    data = request.get_json()

    connection = None
    cursor = None

    try:
        name = data.get('medicine_name', '').strip()
        manufacturer = data.get('manufacturer', '').strip()
        price = data.get('price')
        stock = data.get('stock_quantity', 0)
        expiry = data.get('expiry_date') or None

        if not name or price is None:
            return jsonify({'error': 'Medicine name and price are required'}), 400

        if float(price) < 0 or int(stock) < 0:
            return jsonify({'error': 'Price and stock cannot be negative'}), 400

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO medicines
            (medicine_name, manufacturer, price, stock_quantity, expiry_date)
            VALUES (%s, %s, %s, %s, %s)
        """, (name, manufacturer or None, price, stock, expiry))

        connection.commit()

        return jsonify({'message': 'Medicine added successfully'}), 201

    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({'error': str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route('/api/medicines/<int:medicine_id>', methods=['PUT', 'DELETE'])
def manage_medicine(medicine_id):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        if request.method == 'PUT':
            data = request.get_json()

            name = data.get('medicine_name', '').strip()
            manufacturer = data.get('manufacturer', '').strip()
            price = data.get('price')
            stock = data.get('stock_quantity', 0)
            expiry = data.get('expiry_date') or None

            if not name or price is None:
                return jsonify({'error': 'Medicine name and price are required'}), 400

            if float(price) < 0 or int(stock) < 0:
                return jsonify({'error': 'Price and stock cannot be negative'}), 400

            cursor.execute("""
                UPDATE medicines
                SET medicine_name=%s,
                    manufacturer=%s,
                    price=%s,
                    stock_quantity=%s,
                    expiry_date=%s
                WHERE medicine_id=%s
            """, (name, manufacturer or None, price, stock, expiry, medicine_id))

            connection.commit()

            return jsonify({'message': 'Medicine updated successfully'})

        cursor.execute("""
            DELETE FROM medicines WHERE medicine_id=%s
        """, (medicine_id,))

        connection.commit()

        return jsonify({'message': 'Medicine deleted successfully'})

    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({'error': str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()



# ================= BILLING PAGE =================

# ================= BILLING PAGE =================


@app.route('/billing')
def billing_page():
    return render_template('billing.html')


# ================= GET ALL / SEARCH BILLS =================

@app.route('/api/billing', methods=['GET'])
def get_billing():
    connection = None
    cursor = None

    try:
        search = request.args.get('search', '').strip()
        keyword = f"%{search}%"

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                b.bill_id,
                b.appointment_id,
                b.consultation_fee,
                b.medicine_charge,
                b.other_charge,
                b.total_amount,
                b.payment_status,
                p.patient_name,
                d.doctor_name
            FROM bills b
            JOIN appointments a
                ON b.appointment_id = a.appointment_id
            JOIN patients p
                ON a.patient_id = p.patient_id
            JOIN doctors d
                ON a.doctor_id = d.doctor_id
            WHERE
                CAST(b.bill_id AS CHAR) LIKE %s
                OR CAST(b.appointment_id AS CHAR) LIKE %s
                OR p.patient_name LIKE %s
                OR d.doctor_name LIKE %s
                OR b.payment_status LIKE %s
            ORDER BY b.bill_id DESC
        """

        cursor.execute(query, (
            keyword, keyword, keyword, keyword, keyword
        ))

        bills_data = cursor.fetchall()

        for bill in bills_data:
            for key in [
                'consultation_fee',
                'medicine_charge',
                'other_charge',
                'total_amount'
            ]:
                bill[key] = float(bill[key] or 0)

        return jsonify(bills_data)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


# ================= CREATE NEW BILL =================

@app.route('/api/billing', methods=['POST'])
def add_bill():
    data = request.get_json(silent=True) or {}

    connection = None
    cursor = None

    try:
        appointment_id = data.get('appointment_id')

        if not appointment_id:
            return jsonify({
                'error': 'Please select an appointment'
            }), 400

        try:
            consultation_fee = float(data.get('consultation_fee') or 0)
            medicine_charge = float(data.get('medicine_charge') or 0)
            other_charge = float(data.get('other_charge') or 0)
        except (ValueError, TypeError):
            return jsonify({
                'error': 'Please enter valid charge amounts'
            }), 400

        payment_status = data.get('payment_status', 'Unpaid')

        if min(consultation_fee, medicine_charge, other_charge) < 0:
            return jsonify({
                'error': 'Charges cannot be negative'
            }), 400

        if payment_status not in ['Unpaid', 'Partial', 'Paid']:
            return jsonify({
                'error': 'Invalid payment status'
            }), 400

        total_amount = (
            consultation_fee + medicine_charge + other_charge
        )

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO bills (
                appointment_id,
                consultation_fee,
                medicine_charge,
                other_charge,
                total_amount,
                payment_status
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            appointment_id,
            consultation_fee,
            medicine_charge,
            other_charge,
            total_amount,
            payment_status
        ))

        connection.commit()

        return jsonify({
            'message': 'Bill created successfully'
        }), 201

    except Exception as e:
        if connection:
            connection.rollback()

        return jsonify({'error': str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


# ================= UPDATE / DELETE BILL =================

@app.route('/api/billing/<int:bill_id>', methods=['PUT', 'DELETE'])
def manage_bill(bill_id):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        if request.method == 'PUT':
            data = request.get_json(silent=True) or {}

            try:
                consultation_fee = float(data.get('consultation_fee') or 0)
                medicine_charge = float(data.get('medicine_charge') or 0)
                other_charge = float(data.get('other_charge') or 0)
            except (ValueError, TypeError):
                return jsonify({
                    'error': 'Please enter valid charge amounts'
                }), 400

            payment_status = data.get('payment_status')

            if min(consultation_fee, medicine_charge, other_charge) < 0:
                return jsonify({
                    'error': 'Charges cannot be negative'
                }), 400

            if payment_status not in ['Unpaid', 'Partial', 'Paid']:
                return jsonify({
                    'error': 'Invalid payment status'
                }), 400

            total_amount = (
                consultation_fee + medicine_charge + other_charge
            )

            cursor.execute("""
                UPDATE bills
                SET
                    consultation_fee = %s,
                    medicine_charge = %s,
                    other_charge = %s,
                    total_amount = %s,
                    payment_status = %s
                WHERE bill_id = %s
            """, (
                consultation_fee,
                medicine_charge,
                other_charge,
                total_amount,
                payment_status,
                bill_id
            ))

            connection.commit()

            return jsonify({
                'message': 'Bill updated successfully'
            })

        cursor.execute("""
            DELETE FROM bills
            WHERE bill_id = %s
        """, (bill_id,))

        connection.commit()

        return jsonify({
            'message': 'Bill deleted successfully'
        })

    except Exception as e:
        if connection:
            connection.rollback()

        return jsonify({'error': str(e)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route('/patients')
def patients_page():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM patients")
        patients = cursor.fetchall()

        return render_template(
            'patients.html',
            patients=patients
        )

    except Exception as e:
        return f"Patient Page Error: {str(e)}", 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

if __name__ == '__main__':
    app.run(debug=True)

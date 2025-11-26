from model.database import create_connection
import sqlite3

class PrescriptionModel:
    def __init__(self):
        self.conn = create_connection()
        self.cursor = self.conn.cursor()

    # Header
    def tao_don(self, patient_id, doctor, diagnosis, note):
        self.cursor.execute(
            "INSERT INTO Prescriptions (patient_id, doctor, diagnosis, note) VALUES (?, ?, ?, ?)",
            (patient_id, doctor, diagnosis, note)
        )
        self.conn.commit()
        return self.cursor.lastrowid

    def danh_sach(self):
        self.cursor.execute(
            """
            SELECT p.id, pt.name as patient_name, p.doctor, p.diagnosis, p.note, p.created_at
            FROM Prescriptions p
            LEFT JOIN Patients pt ON pt.id = p.patient_id
            ORDER BY p.id DESC
            """
        )
        return self.cursor.fetchall()

    def danh_sach_theo_benh_nhan(self, patient_id):
        self.cursor.execute(
            """
            SELECT p.id, pt.name as patient_name, p.doctor, p.diagnosis, p.note, p.created_at
            FROM Prescriptions p
            LEFT JOIN Patients pt ON pt.id = p.patient_id
            WHERE p.patient_id=?
            ORDER BY p.id DESC
            """,
            (patient_id,)
        )
        return self.cursor.fetchall()

    def xoa_don(self, id):
        self.cursor.execute("DELETE FROM PrescriptionItems WHERE prescription_id=?", (id,))
        self.cursor.execute("DELETE FROM Prescriptions WHERE id=?", (id,))
        self.conn.commit()

    # Items
    def them_dong(self, prescription_id, drug_id, dosage, quantity, instruction):
        self.cursor.execute(
            "INSERT INTO PrescriptionItems (prescription_id, drug_id, dosage, quantity, instruction) VALUES (?, ?, ?, ?, ?)",
            (prescription_id, drug_id, dosage, quantity, instruction)
        )
        self.conn.commit()

    def danh_sach_dong(self, prescription_id):
        self.cursor.execute(
            """
            SELECT it.id, it.drug_id, t.ten_thuoc, it.dosage, it.quantity, it.instruction
            FROM PrescriptionItems it
            LEFT JOIN Thuoc t ON t.id = it.drug_id
            WHERE it.prescription_id=?
            ORDER BY it.id ASC
            """,
            (prescription_id,)
        )
        return self.cursor.fetchall()

    def xoa_dong(self, id):
        self.cursor.execute("DELETE FROM PrescriptionItems WHERE id=?", (id,))
        self.conn.commit()

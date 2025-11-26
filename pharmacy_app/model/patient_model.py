from model.database import create_connection
import sqlite3

class PatientModel:
    def __init__(self):
        self.conn = create_connection()
        self.cursor = self.conn.cursor()

    def them(self, name, dob, gender, phone, address):
        self.cursor.execute(
            "INSERT INTO Patients (name, dob, gender, phone, address) VALUES (?, ?, ?, ?, ?)",
            (name, dob, gender, phone, address)
        )
        self.conn.commit()

    def lay_tat_ca(self):
        self.cursor.execute("SELECT id, name, dob, gender, phone, address FROM Patients")
        return self.cursor.fetchall()

    def cap_nhat(self, id, name, dob, gender, phone, address):
        self.cursor.execute(
            "UPDATE Patients SET name=?, dob=?, gender=?, phone=?, address=? WHERE id=?",
            (name, dob, gender, phone, address, id)
        )
        self.conn.commit()

    def xoa(self, id):
        self.cursor.execute("DELETE FROM Patients WHERE id=?", (id,))
        self.conn.commit()

    def tim_kiem_theo_ten(self, keyword):
        self.cursor.execute("SELECT id, name, dob, gender, phone, address FROM Patients WHERE name LIKE ?", (f"%{keyword}%",))
        return self.cursor.fetchall()

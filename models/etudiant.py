"""Modèle Élève - Opérations CRUD sur la table eleves."""

from database import get_connection


class EleveModel:

    @staticmethod
    def get_all(search="", classe_id=None):
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            SELECT e.*, c.nom as classe_nom
            FROM eleves e
            LEFT JOIN classes c ON e.classe_id = c.id
            WHERE e.actif = 1
        """
        params = []
        if search:
            query += " AND (e.nom LIKE ? OR e.prenom LIKE ? OR e.matricule LIKE ?)"
            params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
        if classe_id:
            query += " AND e.classe_id = ?"
            params.append(classe_id)
        query += " ORDER BY e.nom, e.prenom"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(eleve_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.*, c.nom as classe_nom
            FROM eleves e
            LEFT JOIN classes c ON e.classe_id = c.id
            WHERE e.id = ?
        """, (eleve_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def create(data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO eleves (matricule, nom, prenom, date_naissance, sexe,
                classe_id, telephone, email, adresse, nom_parent, telephone_parent)
            VALUES (:matricule, :nom, :prenom, :date_naissance, :sexe,
                :classe_id, :telephone, :email, :adresse, :nom_parent, :telephone_parent)
        """, data)
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id

    @staticmethod
    def update(eleve_id, data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        data['id'] = eleve_id
        cursor.execute("""
            UPDATE eleves SET
                matricule=:matricule, nom=:nom, prenom=:prenom,
                date_naissance=:date_naissance, sexe=:sexe, classe_id=:classe_id,
                telephone=:telephone, email=:email, adresse=:adresse,
                nom_parent=:nom_parent, telephone_parent=:telephone_parent
            WHERE id=:id
        """, data)
        conn.commit()
        conn.close()

    @staticmethod
    def delete(eleve_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE eleves SET actif=0 WHERE id=?", (eleve_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def generate_matricule():
        conn = get_connection()
        cursor = conn.cursor()
        from datetime import datetime
        year = datetime.now().year
        cursor.execute("SELECT COUNT(*) FROM eleves WHERE date_inscription LIKE ?", (f"{year}%",))
        count = cursor.fetchone()[0] + 1
        conn.close()
        return f"EL{year}{count:04d}"

    @staticmethod
    def count_by_classe():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.nom, COUNT(e.id) as total
            FROM classes c
            LEFT JOIN eleves e ON e.classe_id = c.id AND e.actif=1
            GROUP BY c.id, c.nom
        """)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

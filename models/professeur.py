"""Modèle Professeur - Opérations CRUD sur la table professeurs."""

from database import get_connection


class ProfesseurModel:

    @staticmethod
    def get_all(search=""):
        conn = get_connection()
        cursor = conn.cursor()
        query = "SELECT * FROM professeurs WHERE actif=1"
        params = []
        if search:
            query += " AND (nom LIKE ? OR prenom LIKE ? OR specialite LIKE ? OR matricule LIKE ?)"
            params.extend([f"%{search}%"] * 4)
        query += " ORDER BY nom, prenom"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(prof_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM professeurs WHERE id=?", (prof_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def get_all_light():
        """Retourne id + nom complet pour les listes déroulantes."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nom || ' ' || prenom as nom_complet FROM professeurs WHERE actif=1 ORDER BY nom")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def create(data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO professeurs (matricule, nom, prenom, specialite, telephone,
                email, adresse, date_embauche, salaire)
            VALUES (:matricule, :nom, :prenom, :specialite, :telephone,
                :email, :adresse, :date_embauche, :salaire)
        """, data)
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id

    @staticmethod
    def update(prof_id, data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        data['id'] = prof_id
        cursor.execute("""
            UPDATE professeurs SET
                matricule=:matricule, nom=:nom, prenom=:prenom,
                specialite=:specialite, telephone=:telephone, email=:email,
                adresse=:adresse, date_embauche=:date_embauche, salaire=:salaire
            WHERE id=:id
        """, data)
        conn.commit()
        conn.close()

    @staticmethod
    def delete(prof_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE professeurs SET actif=0 WHERE id=?", (prof_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def generate_matricule():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM professeurs")
        count = cursor.fetchone()[0] + 1
        conn.close()
        return f"PR{count:04d}"

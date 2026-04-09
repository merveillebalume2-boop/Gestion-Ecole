"""Modèle Matière - Opérations CRUD sur la table matieres."""

from database import get_connection


class MatiereModel:

    @staticmethod
    def get_all(classe_id=None):
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            SELECT m.*, c.nom as classe_nom,
                   p.nom || ' ' || p.prenom as professeur_nom
            FROM matieres m
            LEFT JOIN classes c ON m.classe_id = c.id
            LEFT JOIN professeurs p ON m.professeur_id = p.id
        """
        params = []
        if classe_id:
            query += " WHERE m.classe_id = ?"
            params.append(classe_id)
        query += " ORDER BY m.nom"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(matiere_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM matieres WHERE id=?", (matiere_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def get_by_classe(classe_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT m.*, p.nom || ' ' || p.prenom as professeur_nom
            FROM matieres m
            LEFT JOIN professeurs p ON m.professeur_id = p.id
            WHERE m.classe_id = ?
            ORDER BY m.nom
        """, (classe_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def create(data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO matieres (nom, code, coefficient, classe_id, professeur_id, description)
            VALUES (:nom, :code, :coefficient, :classe_id, :professeur_id, :description)
        """, data)
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id

    @staticmethod
    def update(matiere_id, data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        data['id'] = matiere_id
        cursor.execute("""
            UPDATE matieres SET nom=:nom, code=:code, coefficient=:coefficient,
                classe_id=:classe_id, professeur_id=:professeur_id, description=:description
            WHERE id=:id
        """, data)
        conn.commit()
        conn.close()

    @staticmethod
    def delete(matiere_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM matieres WHERE id=?", (matiere_id,))
        conn.commit()
        conn.close()

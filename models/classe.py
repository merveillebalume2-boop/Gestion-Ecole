"""Modèle Classe - Opérations CRUD sur la table classes."""

from database import get_connection


class ClasseModel:

    @staticmethod
    def get_all():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.*, p.nom || ' ' || p.prenom as professeur_nom,
                   COUNT(e.id) as nb_eleves
            FROM classes c
            LEFT JOIN professeurs p ON c.professeur_principal_id = p.id
            LEFT JOIN eleves e ON e.classe_id = c.id AND e.actif=1
            GROUP BY c.id
            ORDER BY c.niveau, c.nom
        """)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(classe_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM classes WHERE id=?", (classe_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def get_all_light():
        """Retourne id + nom pour les listes déroulantes."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nom FROM classes ORDER BY niveau, nom")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def create(data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO classes (nom, niveau, annee_scolaire, professeur_principal_id, capacite)
            VALUES (:nom, :niveau, :annee_scolaire, :professeur_principal_id, :capacite)
        """, data)
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id

    @staticmethod
    def update(classe_id, data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        data['id'] = classe_id
        cursor.execute("""
            UPDATE classes SET nom=:nom, niveau=:niveau, annee_scolaire=:annee_scolaire,
                professeur_principal_id=:professeur_principal_id, capacite=:capacite
            WHERE id=:id
        """, data)
        conn.commit()
        conn.close()

    @staticmethod
    def delete(classe_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM classes WHERE id=?", (classe_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def get_eleves(classe_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM eleves WHERE classe_id=? AND actif=1
            ORDER BY nom, prenom
        """, (classe_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

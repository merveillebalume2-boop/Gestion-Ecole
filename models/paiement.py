"""Modèle Paiement - Gestion des frais de scolarité."""

from database import get_connection
from datetime import datetime


class PaiementModel:

    @staticmethod
    def get_all(eleve_id=None, search=""):
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            SELECT p.*, e.nom || ' ' || e.prenom as eleve_nom,
                   e.matricule as eleve_matricule, c.nom as classe_nom
            FROM paiements p
            JOIN eleves e ON p.eleve_id = e.id
            LEFT JOIN classes c ON e.classe_id = c.id
        """
        params = []
        conditions = []
        if eleve_id:
            conditions.append("p.eleve_id = ?")
            params.append(eleve_id)
        if search:
            conditions.append("(e.nom LIKE ? OR e.prenom LIKE ? OR e.matricule LIKE ? OR p.recu_numero LIKE ?)")
            params.extend([f"%{search}%"] * 4)
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY p.date_paiement DESC"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(paiement_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.*, e.nom, e.prenom, e.matricule, c.nom as classe_nom
            FROM paiements p
            JOIN eleves e ON p.eleve_id=e.id
            LEFT JOIN classes c ON e.classe_id=c.id
            WHERE p.id=?
        """, (paiement_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def create(data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        # Générer numéro de reçu
        cursor.execute("SELECT COUNT(*) FROM paiements")
        count = cursor.fetchone()[0] + 1
        data['recu_numero'] = f"REC{datetime.now().year}{count:05d}"
        cursor.execute("""
            INSERT INTO paiements (eleve_id, montant, date_paiement, type_frais,
                mode_paiement, reference, commentaire, recu_numero, enregistre_par)
            VALUES (:eleve_id, :montant, :date_paiement, :type_frais,
                :mode_paiement, :reference, :commentaire, :recu_numero, :enregistre_par)
        """, data)
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id, data['recu_numero']

    @staticmethod
    def delete(paiement_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM paiements WHERE id=?", (paiement_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def total_paye_eleve(eleve_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COALESCE(SUM(montant), 0) FROM paiements WHERE eleve_id=?", (eleve_id,))
        total = cursor.fetchone()[0]
        conn.close()
        return total

    @staticmethod
    def impayés_par_classe():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.id, e.nom, e.prenom, e.matricule, c.nom as classe,
                   COALESCE(SUM(p.montant), 0) as total_paye,
                   COALESCE(f.montant, 0) as frais_total,
                   COALESCE(f.montant, 0) - COALESCE(SUM(p.montant), 0) as solde
            FROM eleves e
            LEFT JOIN classes c ON e.classe_id=c.id
            LEFT JOIN paiements p ON p.eleve_id=e.id
            LEFT JOIN frais_scolarite f ON f.classe_id=e.classe_id
            WHERE e.actif=1
            GROUP BY e.id
            HAVING solde > 0
            ORDER BY solde DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def statistiques_mensuelles():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT strftime('%Y-%m', date_paiement) as mois,
                   SUM(montant) as total,
                   COUNT(*) as nb_paiements
            FROM paiements
            GROUP BY mois
            ORDER BY mois DESC
            LIMIT 12
        """)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

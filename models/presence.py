"""Modèle Présence - Gestion de l'appel quotidien."""

from database import get_connection
from datetime import date


class PresenceModel:

    @staticmethod
    def get_by_date(date_str: str, classe_id=None):
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            SELECT p.*, e.nom, e.prenom, e.matricule, c.nom as classe_nom
            FROM presences p
            JOIN eleves e ON p.eleve_id = e.id
            JOIN classes c ON e.classe_id = c.id
            WHERE p.date = ? AND e.actif=1
        """
        params = [date_str]
        if classe_id:
            query += " AND e.classe_id = ?"
            params.append(classe_id)
        query += " ORDER BY e.nom, e.prenom"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_eleve_presences(eleve_id, debut=None, fin=None):
        conn = get_connection()
        cursor = conn.cursor()
        query = "SELECT * FROM presences WHERE eleve_id=?"
        params = [eleve_id]
        if debut:
            query += " AND date >= ?"
            params.append(debut)
        if fin:
            query += " AND date <= ?"
            params.append(fin)
        query += " ORDER BY date DESC"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def enregistrer_appel(appel_data: list, enregistre_par: int):
        """
        appel_data: liste de dicts {eleve_id, date, statut, motif}
        """
        conn = get_connection()
        cursor = conn.cursor()
        for item in appel_data:
            cursor.execute("""
                INSERT OR REPLACE INTO presences
                    (eleve_id, date, statut, motif, enregistre_par)
                VALUES (?, ?, ?, ?, ?)
            """, (item['eleve_id'], item['date'], item['statut'],
                  item.get('motif', ''), enregistre_par))
        conn.commit()
        conn.close()

    @staticmethod
    def justifier(presence_id: int, motif: str):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE presences SET justifie=1, motif=? WHERE id=?
        """, (motif, presence_id))
        conn.commit()
        conn.close()

    @staticmethod
    def statistiques_eleve(eleve_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN statut='present' THEN 1 ELSE 0 END) as presents,
                SUM(CASE WHEN statut='absent' THEN 1 ELSE 0 END) as absents,
                SUM(CASE WHEN statut='retard' THEN 1 ELSE 0 END) as retards,
                SUM(CASE WHEN statut='excuse' THEN 1 ELSE 0 END) as excuses
            FROM presences WHERE eleve_id=?
        """, (eleve_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else {}

    @staticmethod
    def statistiques_classe(classe_id, debut=None, fin=None):
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            SELECT e.nom, e.prenom,
                COUNT(p.id) as total,
                SUM(CASE WHEN p.statut='absent' THEN 1 ELSE 0 END) as absences,
                SUM(CASE WHEN p.statut='retard' THEN 1 ELSE 0 END) as retards
            FROM eleves e
            LEFT JOIN presences p ON p.eleve_id=e.id
            WHERE e.classe_id=? AND e.actif=1
        """
        params = [classe_id]
        if debut:
            query += " AND (p.date >= ? OR p.date IS NULL)"
            params.append(debut)
        if fin:
            query += " AND (p.date <= ? OR p.date IS NULL)"
            params.append(fin)
        query += " GROUP BY e.id, e.nom, e.prenom ORDER BY e.nom"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

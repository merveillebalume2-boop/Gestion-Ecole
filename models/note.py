"""Modèle Note - Saisie et calcul des notes."""

from database import get_connection


class NoteModel:

    @staticmethod
    def get_notes_eleve(eleve_id, trimestre=None):
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            SELECT n.*, m.nom as matiere_nom, m.coefficient
            FROM notes n
            JOIN matieres m ON n.matiere_id = m.id
            WHERE n.eleve_id = ?
        """
        params = [eleve_id]
        if trimestre:
            query += " AND n.trimestre = ?"
            params.append(trimestre)
        query += " ORDER BY m.nom, n.trimestre"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_notes_classe(classe_id, trimestre=None, matiere_id=None):
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            SELECT n.*, e.nom, e.prenom, e.matricule,
                   m.nom as matiere_nom, m.coefficient
            FROM notes n
            JOIN eleves e ON n.eleve_id = e.id
            JOIN matieres m ON n.matiere_id = m.id
            WHERE e.classe_id = ? AND e.actif=1
        """
        params = [classe_id]
        if trimestre:
            query += " AND n.trimestre = ?"
            params.append(trimestre)
        if matiere_id:
            query += " AND n.matiere_id = ?"
            params.append(matiere_id)
        query += " ORDER BY e.nom, e.prenom, m.nom"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def create(data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO notes (eleve_id, matiere_id, trimestre, note, type_note, commentaire, saisi_par)
            VALUES (:eleve_id, :matiere_id, :trimestre, :note, :type_note, :commentaire, :saisi_par)
        """, data)
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id

    @staticmethod
    def update(note_id, data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        data['id'] = note_id
        cursor.execute("""
            UPDATE notes SET note=:note, type_note=:type_note, commentaire=:commentaire
            WHERE id=:id
        """, data)
        conn.commit()
        conn.close()

    @staticmethod
    def delete(note_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM notes WHERE id=?", (note_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def calcul_moyenne_eleve(eleve_id, trimestre=None):
        """Calcule la moyenne pondérée d'un élève."""
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            SELECT n.note, m.coefficient
            FROM notes n
            JOIN matieres m ON n.matiere_id = m.id
            WHERE n.eleve_id = ?
        """
        params = [eleve_id]
        if trimestre:
            query += " AND n.trimestre = ?"
            params.append(trimestre)
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        if not rows:
            return 0.0
        total = sum(r['note'] * r['coefficient'] for r in rows)
        coeff = sum(r['coefficient'] for r in rows)
        return round(total / coeff, 2) if coeff > 0 else 0.0

    @staticmethod
    def get_releve(eleve_id, trimestre):
        """Retourne le relevé complet pour générer le PDF."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.*, c.nom as classe_nom
            FROM eleves e LEFT JOIN classes c ON e.classe_id=c.id
            WHERE e.id=?
        """, (eleve_id,))
        eleve = dict(cursor.fetchone())
        cursor.execute("""
            SELECT m.nom as matiere, m.coefficient,
                   AVG(n.note) as moyenne
            FROM notes n
            JOIN matieres m ON n.matiere_id=m.id
            WHERE n.eleve_id=? AND n.trimestre=?
            GROUP BY m.id, m.nom, m.coefficient
            ORDER BY m.nom
        """, (eleve_id, trimestre))
        notes = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return eleve, notes

    @staticmethod
    def statistiques_classe(classe_id, trimestre):
        """Statistiques des moyennes pour toute la classe."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.id, e.nom, e.prenom,
                   ROUND(SUM(n.note * m.coefficient) / SUM(m.coefficient), 2) as moyenne
            FROM eleves e
            JOIN notes n ON n.eleve_id = e.id
            JOIN matieres m ON n.matiere_id = m.id
            WHERE e.classe_id = ? AND n.trimestre = ? AND e.actif=1
            GROUP BY e.id, e.nom, e.prenom
            ORDER BY moyenne DESC
        """, (classe_id, trimestre))
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

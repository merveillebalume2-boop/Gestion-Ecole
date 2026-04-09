"""
Contrôleur principal - Logique métier et authentification.
Gère la session utilisateur et délègue aux modèles.
"""

from database import get_connection, hash_password
from models.etudiant import EleveModel
from models.professeur import ProfesseurModel
from models.classe import ClasseModel
from models.matiere import MatiereModel
from models.note import NoteModel
from models.presence import PresenceModel
from models.paiement import PaiementModel


class AuthController:
    """Gestion de l'authentification et des sessions."""

    current_user = None  # Utilisateur connecté (dict)

    @classmethod
    def login(cls, nom_utilisateur: str, mot_de_passe: str):
        """Authentifie un utilisateur. Retourne True si succès."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM utilisateurs
            WHERE nom_utilisateur=? AND mot_de_passe=? AND actif=1
        """, (nom_utilisateur, hash_password(mot_de_passe)))
        user = cursor.fetchone()
        conn.close()
        if user:
            cls.current_user = dict(user)
            return True
        return False

    @classmethod
    def logout(cls):
        cls.current_user = None

    @classmethod
    def get_user(cls):
        return cls.current_user

    @classmethod
    def has_role(cls, *roles):
        if not cls.current_user:
            return False
        return cls.current_user.get('role') in roles

    @classmethod
    def is_admin(cls):
        return cls.has_role('admin')

    @classmethod
    def get_all_users(cls):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nom_utilisateur, role, nom, prenom, email, actif FROM utilisateurs ORDER BY nom")
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @classmethod
    def create_user(cls, data: dict):
        conn = get_connection()
        cursor = conn.cursor()
        data['mot_de_passe'] = hash_password(data['mot_de_passe'])
        cursor.execute("""
            INSERT INTO utilisateurs (nom_utilisateur, mot_de_passe, role, nom, prenom, email)
            VALUES (:nom_utilisateur, :mot_de_passe, :role, :nom, :prenom, :email)
        """, data)
        conn.commit()
        conn.close()

    @classmethod
    def change_password(cls, user_id: int, old_pw: str, new_pw: str):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id FROM utilisateurs WHERE id=? AND mot_de_passe=?
        """, (user_id, hash_password(old_pw)))
        if cursor.fetchone():
            cursor.execute("UPDATE utilisateurs SET mot_de_passe=? WHERE id=?",
                           (hash_password(new_pw), user_id))
            conn.commit()
            conn.close()
            return True
        conn.close()
        return False


class EleveController:
    """Délègue vers EleveModel avec validations."""

    @staticmethod
    def get_all(search="", classe_id=None):
        return EleveModel.get_all(search, classe_id)

    @staticmethod
    def get_by_id(eleve_id):
        return EleveModel.get_by_id(eleve_id)

    @staticmethod
    def create(data: dict):
        if not data.get('matricule'):
            data['matricule'] = EleveModel.generate_matricule()
        return EleveModel.create(data)

    @staticmethod
    def update(eleve_id, data: dict):
        return EleveModel.update(eleve_id, data)

    @staticmethod
    def delete(eleve_id):
        return EleveModel.delete(eleve_id)

    @staticmethod
    def count_by_classe():
        return EleveModel.count_by_classe()


class ProfesseurController:
    @staticmethod
    def get_all(search=""):
        return ProfesseurModel.get_all(search)

    @staticmethod
    def get_by_id(prof_id):
        return ProfesseurModel.get_by_id(prof_id)

    @staticmethod
    def get_all_light():
        return ProfesseurModel.get_all_light()

    @staticmethod
    def create(data: dict):
        if not data.get('matricule'):
            data['matricule'] = ProfesseurModel.generate_matricule()
        return ProfesseurModel.create(data)

    @staticmethod
    def update(prof_id, data: dict):
        return ProfesseurModel.update(prof_id, data)

    @staticmethod
    def delete(prof_id):
        return ProfesseurModel.delete(prof_id)


class ClasseController:
    @staticmethod
    def get_all():
        return ClasseModel.get_all()

    @staticmethod
    def get_by_id(classe_id):
        return ClasseModel.get_by_id(classe_id)

    @staticmethod
    def get_all_light():
        return ClasseModel.get_all_light()

    @staticmethod
    def create(data: dict):
        return ClasseModel.create(data)

    @staticmethod
    def update(classe_id, data: dict):
        return ClasseModel.update(classe_id, data)

    @staticmethod
    def delete(classe_id):
        return ClasseModel.delete(classe_id)

    @staticmethod
    def get_eleves(classe_id):
        return ClasseModel.get_eleves(classe_id)


class MatiereController:
    @staticmethod
    def get_all(classe_id=None):
        return MatiereModel.get_all(classe_id)

    @staticmethod
    def get_by_classe(classe_id):
        return MatiereModel.get_by_classe(classe_id)

    @staticmethod
    def create(data: dict):
        return MatiereModel.create(data)

    @staticmethod
    def update(matiere_id, data: dict):
        return MatiereModel.update(matiere_id, data)

    @staticmethod
    def delete(matiere_id):
        return MatiereModel.delete(matiere_id)


class NoteController:
    @staticmethod
    def get_notes_eleve(eleve_id, trimestre=None):
        return NoteModel.get_notes_eleve(eleve_id, trimestre)

    @staticmethod
    def get_notes_classe(classe_id, trimestre=None, matiere_id=None):
        return NoteModel.get_notes_classe(classe_id, trimestre, matiere_id)

    @staticmethod
    def create(data: dict):
        data['saisi_par'] = AuthController.current_user['id'] if AuthController.current_user else None
        return NoteModel.create(data)

    @staticmethod
    def update(note_id, data: dict):
        return NoteModel.update(note_id, data)

    @staticmethod
    def delete(note_id):
        return NoteModel.delete(note_id)

    @staticmethod
    def calcul_moyenne(eleve_id, trimestre=None):
        return NoteModel.calcul_moyenne_eleve(eleve_id, trimestre)

    @staticmethod
    def get_releve(eleve_id, trimestre):
        return NoteModel.get_releve(eleve_id, trimestre)

    @staticmethod
    def statistiques_classe(classe_id, trimestre):
        return NoteModel.statistiques_classe(classe_id, trimestre)


class PresenceController:
    @staticmethod
    def get_by_date(date_str: str, classe_id=None):
        return PresenceModel.get_by_date(date_str, classe_id)

    @staticmethod
    def enregistrer_appel(appel_data: list):
        user_id = AuthController.current_user['id'] if AuthController.current_user else None
        return PresenceModel.enregistrer_appel(appel_data, user_id)

    @staticmethod
    def get_eleve_presences(eleve_id, debut=None, fin=None):
        return PresenceModel.get_eleve_presences(eleve_id, debut, fin)

    @staticmethod
    def justifier(presence_id, motif):
        return PresenceModel.justifier(presence_id, motif)

    @staticmethod
    def statistiques_eleve(eleve_id):
        return PresenceModel.statistiques_eleve(eleve_id)

    @staticmethod
    def statistiques_classe(classe_id, debut=None, fin=None):
        return PresenceModel.statistiques_classe(classe_id, debut, fin)


class PaiementController:
    @staticmethod
    def get_all(eleve_id=None, search=""):
        return PaiementModel.get_all(eleve_id, search)

    @staticmethod
    def get_by_id(paiement_id):
        return PaiementModel.get_by_id(paiement_id)

    @staticmethod
    def create(data: dict):
        data['enregistre_par'] = AuthController.current_user['id'] if AuthController.current_user else None
        return PaiementModel.create(data)

    @staticmethod
    def delete(paiement_id):
        return PaiementModel.delete(paiement_id)

    @staticmethod
    def total_paye_eleve(eleve_id):
        return PaiementModel.total_paye_eleve(eleve_id)

    @staticmethod
    def impayés():
        return PaiementModel.impayés_par_classe()

    @staticmethod
    def statistiques_mensuelles():
        return PaiementModel.statistiques_mensuelles()

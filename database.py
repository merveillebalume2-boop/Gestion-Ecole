"""
Module de gestion de la base de données SQLite
Création et gestion des tables pour l'application de gestion scolaire
"""

import sqlite3
import os
import hashlib
from datetime import datetime

# Chemin de la base de données
DB_PATH = os.path.join(os.path.dirname(__file__), "ecole.db")


def get_connection():
    """Retourne une connexion à la base de données."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Accès aux colonnes par nom
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password: str) -> str:
    """Hache un mot de passe avec SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def create_tables():
    """Crée toutes les tables de la base de données si elles n'existent pas."""
    conn = get_connection()
    cursor = conn.cursor()

    # Table des utilisateurs (authentification)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom_utilisateur TEXT UNIQUE NOT NULL,
            mot_de_passe TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'professeur', 'comptable')),
            nom TEXT,
            prenom TEXT,
            email TEXT,
            actif INTEGER DEFAULT 1,
            date_creation TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Table des classes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT UNIQUE NOT NULL,
            niveau TEXT NOT NULL,
            annee_scolaire TEXT NOT NULL,
            professeur_principal_id INTEGER,
            capacite INTEGER DEFAULT 40,
            FOREIGN KEY (professeur_principal_id) REFERENCES professeurs(id)
        )
    """)

    # Table des professeurs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS professeurs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            matricule TEXT UNIQUE NOT NULL,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            specialite TEXT,
            telephone TEXT,
            email TEXT,
            adresse TEXT,
            date_embauche TEXT,
            salaire REAL DEFAULT 0,
            actif INTEGER DEFAULT 1,
            date_creation TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Table des élèves
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS eleves (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            matricule TEXT UNIQUE NOT NULL,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            date_naissance TEXT,
            sexe TEXT CHECK(sexe IN ('M', 'F')),
            classe_id INTEGER,
            telephone TEXT,
            email TEXT,
            adresse TEXT,
            nom_parent TEXT,
            telephone_parent TEXT,
            photo TEXT,
            actif INTEGER DEFAULT 1,
            date_inscription TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (classe_id) REFERENCES classes(id)
        )
    """)

    # Table des matières
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS matieres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            code TEXT UNIQUE NOT NULL,
            coefficient INTEGER DEFAULT 1,
            classe_id INTEGER,
            professeur_id INTEGER,
            description TEXT,
            FOREIGN KEY (classe_id) REFERENCES classes(id),
            FOREIGN KEY (professeur_id) REFERENCES professeurs(id)
        )
    """)

    # Table des notes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            eleve_id INTEGER NOT NULL,
            matiere_id INTEGER NOT NULL,
            trimestre INTEGER NOT NULL CHECK(trimestre IN (1, 2, 3)),
            note REAL NOT NULL CHECK(note >= 0 AND note <= 20),
            type_note TEXT DEFAULT 'controle',
            commentaire TEXT,
            date_saisie TEXT DEFAULT CURRENT_TIMESTAMP,
            saisi_par INTEGER,
            FOREIGN KEY (eleve_id) REFERENCES eleves(id),
            FOREIGN KEY (matiere_id) REFERENCES matieres(id),
            FOREIGN KEY (saisi_par) REFERENCES utilisateurs(id)
        )
    """)

    # Table des présences
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS presences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            eleve_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            statut TEXT NOT NULL CHECK(statut IN ('present', 'absent', 'retard', 'excuse')),
            motif TEXT,
            matiere_id INTEGER,
            justifie INTEGER DEFAULT 0,
            enregistre_par INTEGER,
            date_enregistrement TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (eleve_id) REFERENCES eleves(id),
            FOREIGN KEY (matiere_id) REFERENCES matieres(id),
            FOREIGN KEY (enregistre_par) REFERENCES utilisateurs(id)
        )
    """)

    # Table des paiements / frais de scolarité
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS paiements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            eleve_id INTEGER NOT NULL,
            montant REAL NOT NULL,
            date_paiement TEXT NOT NULL,
            type_frais TEXT NOT NULL,
            mode_paiement TEXT DEFAULT 'especes',
            reference TEXT,
            commentaire TEXT,
            recu_numero TEXT UNIQUE,
            enregistre_par INTEGER,
            date_creation TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (eleve_id) REFERENCES eleves(id),
            FOREIGN KEY (enregistre_par) REFERENCES utilisateurs(id)
        )
    """)

    # Table des frais attendus
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS frais_scolarite (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            classe_id INTEGER NOT NULL,
            type_frais TEXT NOT NULL,
            montant REAL NOT NULL,
            annee_scolaire TEXT NOT NULL,
            description TEXT,
            FOREIGN KEY (classe_id) REFERENCES classes(id)
        )
    """)

    conn.commit()
    conn.close()


def insert_admin_par_defaut():
    """Insère un compte administrateur par défaut si aucun n'existe."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM utilisateurs WHERE role='admin'")
    count = cursor.fetchone()[0]
    
    if count == 0:
        cursor.execute("""
            INSERT INTO utilisateurs (nom_utilisateur, mot_de_passe, role, nom, prenom, email)
            VALUES (?, ?, ?, ?, ?, ?)
        """, ('admin', hash_password('admin123'), 'admin', 'Administrateur', 'Système', 'admin@ecole.com'))
        conn.commit()
    
    conn.close()


def initialize_database():
    """Initialise la base de données complète."""
    create_tables()
    insert_admin_par_defaut()
    print("✅ Base de données initialisée avec succès.")


if __name__ == "__main__":
    initialize_database()

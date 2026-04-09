"""Fichier de génération de données de démonstration."""

import random
from datetime import datetime, timedelta
from database import initialize_database, get_connection, hash_password

def seed():
    print("🚀 Démarrage du peuplement de la base de données...")
    initialize_database()
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Professeurs
    profs = [
        ('PR0001', 'DIALLO', 'Moussa', 'Mathématiques', '081000001', 'moussa@ecole.com', '2022-09-01'),
        ('PR0002', 'KABORE', 'Aminata', 'Français', '081000002', 'aminata@ecole.com', '2023-01-15'),
        ('PR0003', 'ILUNGA', 'Jean', 'Physique-Chimie', '081000003', 'jean@ecole.com', '2021-10-10'),
        ('PR0004', 'MBOMBO', 'Sarah', 'Anglais', '081000004', 'sarah@ecole.com', '2022-09-01'),
        ('PR0005', 'MUTOMBO', 'Patrice', 'Histoire-Géo', '081000005', 'patrice@ecole.com', '2020-09-01'),
    ]
    cursor.executemany("""
        INSERT INTO professeurs (matricule, nom, prenom, specialite, telephone, email, date_embauche)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, profs)
    
    # Récupérer les ID des profs
    cursor.execute("SELECT id FROM professeurs")
    prof_ids = [r[0] for r in cursor.fetchall()]

    # 2. Classes
    classes = [
        ('3ème A', '3ème', '2024-2025', prof_ids[0]),
        ('3ème B', '3ème', '2024-2025', prof_ids[1]),
        ('Terminale', 'Terminale', '2024-2025', prof_ids[2]),
    ]
    cursor.executemany("""
        INSERT INTO classes (nom, niveau, annee_scolaire, professeur_principal_id)
        VALUES (?, ?, ?, ?)
    """, classes)
    
    # Frais de scolarité par défaut pour ces classes
    cursor.execute("SELECT id FROM classes")
    classe_ids = [r[0] for r in cursor.fetchall()]
    for cid in classe_ids:
        cursor.execute("INSERT INTO frais_scolarite (classe_id, type_frais, montant, annee_scolaire) VALUES (?, ?, ?, ?)",
                       (cid, 'Scolarité', 500000 if cid == classe_ids[2] else 350000, '2024-2025'))

    # 3. Élèves
    noms = ["KASONGO", "TSHIMANGA", "MUKENI", "BWALYA", "NGANDU", "MUTEBA", "KABAMBA", "KAPINGA", "FWAMBA", "LUYINDULA"]
    prenoms = ["David", "Alice", "Robert", "Grace", "Joseph", "Naomie", "Caleb", "Dorcas", "Marc", "Ruth"]
    
    eleves_data = []
    for i in range(20):
        cls_id = random.choice(classe_ids)
        eleves_data.append((
            f"EL2024{i+1:04d}",
            random.choice(noms),
            random.choice(prenoms),
            f"{random.randint(2005, 2012)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
            random.choice(['M', 'F']),
            cls_id,
            f"0990000{i:02d}",
            f"Contact Parent {i}",
            f"0820000{i:02d}"
        ))
    cursor.executemany("""
        INSERT INTO eleves (matricule, nom, prenom, date_naissance, sexe, classe_id, telephone, nom_parent, telephone_parent)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, eleves_data)

    # 4. Matières
    cursor.execute("SELECT id, nom FROM classes")
    cls_list = cursor.fetchall()
    matieres_base = [("Mathématiques", "MATH", 5), ("Français", "FRA", 4), ("Anglais", "ANG", 3)]
    for cid, cname in cls_list:
        for mname, mcode, mcoeff in matieres_base:
            cursor.execute("""
                INSERT INTO matieres (nom, code, coefficient, classe_id, professeur_id)
                VALUES (?, ?, ?, ?, ?)
            """, (f"{mname} {cname}", f"{mcode}_{cid}", mcoeff, cid, random.choice(prof_ids)))

    # 5. Notes aléatoires
    cursor.execute("SELECT id, classe_id FROM eleves")
    eleve_ids = cursor.fetchall()
    cursor.execute("SELECT id, classe_id FROM matieres")
    matiere_ids = cursor.fetchall()

    for eid, cid in eleve_ids:
        # Notes pour les matières de sa classe
        mats_for_cls = [m[0] for m in matiere_ids if m[1] == cid]
        for mid in mats_for_cls:
            cursor.execute("""
                INSERT INTO notes (eleve_id, matiere_id, trimestre, note, type_note)
                VALUES (?, ?, ?, ?, ?)
            """, (eid, mid, 1, random.uniform(8, 19), 'Devoir'))

    # 6. Paiements
    for eid, cid in eleve_ids:
        if random.random() > 0.3: # 70% ont payé un acompte
            cursor.execute("""
                INSERT INTO paiements (eleve_id, montant, date_paiement, type_frais, mode_paiement, recu_numero)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (eid, random.choice([50000, 100000, 150000]), '2024-09-05', 'Scolarité', 'Espèces', f"REC_SEED_{eid}"))

    conn.commit()
    conn.close()
    print("✅ Données de démonstration générées !")

if __name__ == "__main__":
    seed()

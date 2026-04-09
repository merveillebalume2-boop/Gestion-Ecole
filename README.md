# Gestion Scolaire 🏫

Une application desktop moderne de gestion scolaire développée en Python avec **CustomTkinter** et **SQLite**.

## 🚀 Fonctionnalités

- **Authentification Sécurisée** : Rôles Admin, Professeur et Comptable.
- **Gestion des Élèves** : CRUD complet, recherche, filtres par classe.
- **Gestion des Professeurs & Matières** : Assignation et suivi.
- **Notes & Bulletins** : Saisie des notes, calcul automatique des moyennes et génération de relevés PDF.
- **Présences** : Appel quotidien interactif et statistiques d'absentéisme.
- **Finances** : Suivi des frais de scolarité, enregistrement des paiements et génération de reçus PDF.
- **Rapports** : Exportation de listes de classe et résultats vers PDF et Excel.

## 🛠️ Technologies

- **Interface** : CustomTkinter (Thème sombre moderne)
- **Base de données** : SQLite (Locale)
- **PDF** : FPDF2
- **Excel** : openpyxl
- **Graphiques** : Matplotlib

## 📦 Installation

1. **Cloner le projet** ou extraire les fichiers.
2. **Installer les dépendances** :
   ```bash
   pip install -r requirements.txt
   ```
3. **Lancer l'application** :
   ```bash
   python main.py
   ```

## 🧪 Données de Démonstration

Pour tester l'application avec des données pré-remplies (20 élèves, classes, notes, etc.), exécutez :
```bash
python seed_data.py
```

## 🔐 Identifiants par défaut (Admin)
- **Utilisateur** : `admin`
- **Mot de passe** : `admin123`

## 📂 Structure du projet

- `main.py` : Point d'entrée.
- `database.py` : Schéma de la base de données.
- `models/` : Logique d'accès aux données.
- `views/` : Interfaces graphiques.
- `controllers/` : Logique métier.
- `utils/` : Générateurs PDF et Excel.
- `documents/` : Dossier où sont stockés les rapports générés.

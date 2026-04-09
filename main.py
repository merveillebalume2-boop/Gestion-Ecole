"""
Point d'entrée principal de l'application de Gestion Scolaire.
Initialise la base de données et lance l'interface utilisateur.
"""

import customtkinter as ctk
import sys
import os

# Ajout du dossier courant au path pour les imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import initialize_database
from views.login_view import LoginView
from views.main_window import MainWindow


def start_app():
    """Lance la fenêtre principale après authentification."""
    app = MainWindow()
    app.mainloop()


def start():
    """Initialisation et lancement du login."""
    # Création des dossiers nécessaires
    os.makedirs("documents", exist_ok=True)
    
    # 1. Initialiser la DB
    initialize_database()
    
    # 2. Configurer le thème global
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    # 3. Lancer le login (Toplevel invisible au début)
    # On crée une instance app "fantôme" pour porter le mainloop
    root = ctk.CTk()
    root.withdraw() # Masquer la racine
    
    def on_login_success():
        root.destroy() # Quitter le loop temporaire
        start_app()    # Lancer l'app principale

    login = LoginView(on_success_callback=on_login_success)
    
    # Gérer la fermeture de la fenêtre login (quitter l'app)
    def on_closing():
        login.destroy()
        root.destroy()
        sys.exit()
    
    login.protocol("WM_DELETE_WINDOW", on_closing)
    
    root.mainloop()


if __name__ == "__main__":
    start()

"""
Vue de connexion - Interface d'authentification moderne.
"""

import customtkinter as ctk
from controllers.controllers import AuthController


class LoginView(ctk.CTkToplevel):
    """Fenêtre de connexion."""

    def __init__(self, on_success_callback):
        super().__init__()
        self.on_success = on_success_callback
        self.title("Connexion — Gestion Scolaire")
        self.geometry("460x540")
        self.resizable(False, False)
        self.configure(fg_color="#0F1117")
        self._build_ui()
        self.grab_set()
        self.focus()
        self.after(100, self._center)

    def _center(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 460) // 2
        y = (self.winfo_screenheight() - 540) // 2
        self.geometry(f"460x540+{x}+{y}")

    def _build_ui(self):
        # Fond principal
        main = ctk.CTkFrame(self, fg_color="#0F1117", corner_radius=0)
        main.pack(fill="both", expand=True, padx=0, pady=0)

        # Logo / Titre
        ctk.CTkLabel(main, text="🏫", font=("Helvetica", 56)).pack(pady=(50, 8))
        ctk.CTkLabel(main, text="GESTION SCOLAIRE",
                     font=("Helvetica", 22, "bold"),
                     text_color="#4DA3FF").pack()
        ctk.CTkLabel(main, text="Système de gestion intégrée",
                     font=("Helvetica", 12),
                     text_color="#6B7280").pack(pady=(4, 30))

        # Carte formulaire
        card = ctk.CTkFrame(main, fg_color="#1C1F2E", corner_radius=16)
        card.pack(padx=40, fill="x")

        ctk.CTkLabel(card, text="Connexion", font=("Helvetica", 17, "bold"),
                     text_color="#E2E8F0").pack(pady=(24, 20))

        # Champ identifiant
        ctk.CTkLabel(card, text="Identifiant", anchor="w",
                     font=("Helvetica", 12), text_color="#94A3B8").pack(padx=28, fill="x")
        self.entry_user = ctk.CTkEntry(card, placeholder_text="nom_utilisateur",
                                       height=42, corner_radius=8,
                                       fg_color="#252836", border_color="#3B4161",
                                       font=("Helvetica", 13))
        self.entry_user.pack(padx=28, pady=(4, 14), fill="x")

        # Champ mot de passe
        ctk.CTkLabel(card, text="Mot de passe", anchor="w",
                     font=("Helvetica", 12), text_color="#94A3B8").pack(padx=28, fill="x")
        self.entry_pass = ctk.CTkEntry(card, placeholder_text="••••••••",
                                       show="•", height=42, corner_radius=8,
                                       fg_color="#252836", border_color="#3B4161",
                                       font=("Helvetica", 13))
        self.entry_pass.pack(padx=28, pady=(4, 6), fill="x")

        # Message erreur
        self.lbl_error = ctk.CTkLabel(card, text="", text_color="#FF6B6B",
                                       font=("Helvetica", 11))
        self.lbl_error.pack(pady=4)

        # Bouton connexion
        self.btn_login = ctk.CTkButton(card, text="SE CONNECTER", height=44,
                                        corner_radius=8,
                                        fg_color="#4DA3FF", hover_color="#3B8DE8",
                                        font=("Helvetica", 13, "bold"),
                                        command=self._login)
        self.btn_login.pack(padx=28, pady=(4, 28), fill="x")

        # Astuce
        ctk.CTkLabel(main, text="Compte démo : admin / admin123",
                     font=("Helvetica", 10), text_color="#4B5563").pack(pady=16)

        # Bind touche Entrée
        self.entry_pass.bind("<Return>", lambda e: self._login())
        self.entry_user.bind("<Return>", lambda e: self.entry_pass.focus())

        # Focus
        self.after(200, self.entry_user.focus)

    def _login(self):
        user = self.entry_user.get().strip()
        pw = self.entry_pass.get()
        if not user or not pw:
            self.lbl_error.configure(text="⚠️ Veuillez remplir tous les champs.")
            return
        self.btn_login.configure(text="Connexion...", state="disabled")
        self.after(300, lambda: self._check_auth(user, pw))

    def _check_auth(self, user, pw):
        if AuthController.login(user, pw):
            self.lbl_error.configure(text="")
            self.destroy()
            self.on_success()
        else:
            self.lbl_error.configure(text="❌ Identifiant ou mot de passe incorrect.")
            self.btn_login.configure(text="SE CONNECTER", state="normal")
            self.entry_pass.delete(0, "end")

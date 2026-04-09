"""
Vue principale - Fenêtre avec sidebar de navigation.
"""

import customtkinter as ctk
from controllers.controllers import AuthController
from views.students_view import StudentsView
from views.teachers_view import TeachersView
from views.classes_view import ClassesView
from views.courses_view import CoursesView
from views.grades_view import GradesView
from views.attendance_view import AttendanceView
from views.finance_view import FinanceView
from views.reports_view import ReportsView


class MainWindow(ctk.CTk):
    """Fenêtre principale avec sidebar de navigation."""

    SIDEBAR_W = 220

    MENU_ITEMS = [
        ("🏠", "Tableau de bord", "dashboard"),
        ("👨‍🎓", "Élèves", "students"),
        ("👩‍🏫", "Professeurs", "teachers"),
        ("🏫", "Classes", "classes"),
        ("📚", "Matières", "courses"),
        ("📝", "Notes", "grades"),
        ("📅", "Présences", "attendance"),
        ("💰", "Finances", "finance"),
        ("📊", "Rapports", "reports"),
    ]

    def __init__(self):
        super().__init__()
        self.title("Système de Gestion Scolaire")
        self.geometry("1280x760")
        self.minsize(1000, 620)
        self.configure(fg_color="#0F1117")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self._active_btn = None
        self._current_view = None
        self._view_cache = {}

        self._build_sidebar()
        self._build_content()
        self._navigate("dashboard")
        self.after(100, self._center)

    def _center(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 1280) // 2
        y = (self.winfo_screenheight() - 760) // 2
        self.geometry(f"1280x760+{x}+{y}")

    # ──────────────── SIDEBAR ────────────────

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=self.SIDEBAR_W,
                                     fg_color="#1C1F2E", corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="#252836", corner_radius=0)
        logo_frame.pack(fill="x", pady=0)
        ctk.CTkLabel(logo_frame, text="🏫", font=("Helvetica", 30)).pack(pady=(16, 2))
        ctk.CTkLabel(logo_frame, text="ÉCOLE ACADÉMIE",
                     font=("Helvetica", 11, "bold"),
                     text_color="#4DA3FF").pack()
        ctk.CTkLabel(logo_frame, text="Gestion Scolaire",
                     font=("Helvetica", 9),
                     text_color="#6B7280").pack(pady=(0, 14))

        # Séparateur
        ctk.CTkFrame(self.sidebar, height=1, fg_color="#2D3250").pack(fill="x")

        # Navigation
        self.nav_frame = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent",
                                                  scrollbar_button_color="#2D3250")
        self.nav_frame.pack(fill="both", expand=True, pady=8)

        self._nav_buttons = {}
        for icon, label, key in self.MENU_ITEMS:
            btn = self._create_nav_btn(icon, label, key)
            self._nav_buttons[key] = btn

        # Bas sidebar - utilisateur + déconnexion
        ctk.CTkFrame(self.sidebar, height=1, fg_color="#2D3250").pack(fill="x")
        user = AuthController.get_user()
        user_name = f"{user.get('prenom','')} {user.get('nom','')}" if user else "Utilisateur"
        role = user.get('role', '').capitalize() if user else ""

        user_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        user_frame.pack(fill="x", padx=12, pady=10)
        ctk.CTkLabel(user_frame, text="👤 " + user_name[:20],
                     font=("Helvetica", 11, "bold"), text_color="#E2E8F0",
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(user_frame, text=role,
                     font=("Helvetica", 9), text_color="#4DA3FF",
                     anchor="w").pack(fill="x")

        ctk.CTkButton(self.sidebar, text="⏻  Déconnexion", height=36,
                       fg_color="#2D1B1B", hover_color="#4A2020",
                       text_color="#FF6B6B", font=("Helvetica", 11),
                       corner_radius=8,
                       command=self._logout).pack(padx=12, pady=(4, 14), fill="x")

    def _create_nav_btn(self, icon, label, key):
        btn = ctk.CTkButton(
            self.nav_frame,
            text=f"  {icon}  {label}",
            height=42,
            anchor="w",
            corner_radius=8,
            fg_color="transparent",
            hover_color="#252836",
            text_color="#94A3B8",
            font=("Helvetica", 12),
            command=lambda k=key: self._navigate(k)
        )
        btn.pack(fill="x", padx=10, pady=2)
        return btn

    def _set_active(self, key):
        if self._active_btn:
            self._active_btn.configure(fg_color="transparent", text_color="#94A3B8",
                                        font=("Helvetica", 12))
        btn = self._nav_buttons.get(key)
        if btn:
            btn.configure(fg_color="#4DA3FF", text_color="white",
                           font=("Helvetica", 12, "bold"))
            self._active_btn = btn

    # ──────────────── CONTENT ────────────────

    def _build_content(self):
        self.content_frame = ctk.CTkFrame(self, fg_color="#0F1117", corner_radius=0)
        self.content_frame.pack(side="left", fill="both", expand=True)

    def _navigate(self, key):
        self._set_active(key)
        # Détruire la vue actuelle
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        view_map = {
            "dashboard": self._show_dashboard,
            "students": lambda: StudentsView(self.content_frame),
            "teachers": lambda: TeachersView(self.content_frame),
            "classes": lambda: ClassesView(self.content_frame),
            "courses": lambda: CoursesView(self.content_frame),
            "grades": lambda: GradesView(self.content_frame),
            "attendance": lambda: AttendanceView(self.content_frame),
            "finance": lambda: FinanceView(self.content_frame),
            "reports": lambda: ReportsView(self.content_frame),
        }
        creator = view_map.get(key)
        if creator:
            view = creator()
            if view and hasattr(view, 'pack'):
                view.pack(fill="both", expand=True)

    def _show_dashboard(self):
        from controllers.controllers import EleveController, ProfesseurController, ClasseController, PaiementController
        frame = ctk.CTkScrollableFrame(self.content_frame, fg_color="transparent")

        # En-tête
        header = ctk.CTkFrame(frame, fg_color="#1C1F2E", corner_radius=12)
        header.pack(fill="x", padx=20, pady=(20, 10))
        from datetime import datetime
        ctk.CTkLabel(header, text="🏠  Tableau de bord",
                     font=("Helvetica", 22, "bold"), text_color="#E2E8F0",
                     anchor="w").pack(side="left", padx=20, pady=16)
        ctk.CTkLabel(header, text=datetime.now().strftime("%A %d %B %Y").capitalize(),
                     font=("Helvetica", 12), text_color="#6B7280").pack(side="right", padx=20)

        # Statistiques
        eleves = EleveController.get_all()
        profs = ProfesseurController.get_all()
        classes = ClasseController.get_all()
        paiements = PaiementController.get_all()
        total_recette = sum(p.get('montant', 0) for p in paiements)

        stats = [
            ("👨‍🎓", "Élèves", str(len(eleves)), "#4DA3FF", "#1A2A4A"),
            ("👩‍🏫", "Professeurs", str(len(profs)), "#43C59E", "#1A3A30"),
            ("🏫", "Classes", str(len(classes)), "#F59E0B", "#3A2A0A"),
            ("💰", "Recettes (CDF)", f"{total_recette:,.0f}", "#A78BFA", "#2A1A4A"),
        ]

        cards_frame = ctk.CTkFrame(frame, fg_color="transparent")
        cards_frame.pack(fill="x", padx=20, pady=8)
        for i, (icon, label, val, color, bg) in enumerate(stats):
            card = ctk.CTkFrame(cards_frame, fg_color=bg, corner_radius=12, height=110)
            card.grid(row=0, column=i, padx=8, pady=4, sticky="ew")
            card.grid_propagate(False)
            cards_frame.grid_columnconfigure(i, weight=1)
            ctk.CTkLabel(card, text=icon, font=("Helvetica", 32)).place(relx=0.12, rely=0.3)
            ctk.CTkLabel(card, text=val, font=("Helvetica", 26, "bold"),
                         text_color=color).place(relx=0.48, rely=0.2)
            ctk.CTkLabel(card, text=label, font=("Helvetica", 11),
                         text_color="#94A3B8").place(relx=0.48, rely=0.62)

        # Effectifs par classe
        self._dashboard_classe_chart(frame, classes)

        # Accès rapide
        quick_frame = ctk.CTkFrame(frame, fg_color="#1C1F2E", corner_radius=12)
        quick_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(quick_frame, text="⚡  Accès rapide",
                     font=("Helvetica", 14, "bold"), text_color="#E2E8F0",
                     anchor="w").pack(padx=20, pady=(14, 10), fill="x")
        btns = ctk.CTkFrame(quick_frame, fg_color="transparent")
        btns.pack(padx=20, pady=(0, 14), fill="x")
        quick_actions = [
            ("➕ Nouvel élève", "students"),
            ("📝 Saisir notes", "grades"),
            ("📅 Faire l'appel", "attendance"),
            ("💳 Enregistrer paiement", "finance"),
            ("📊 Générer rapports", "reports"),
        ]
        for i, (txt, key) in enumerate(quick_actions):
            ctk.CTkButton(btns, text=txt, height=36, corner_radius=8,
                           fg_color="#252836", hover_color="#4DA3FF",
                           font=("Helvetica", 11),
                           command=lambda k=key: self._navigate(k)).grid(
                               row=0, column=i, padx=6, sticky="ew")
            btns.grid_columnconfigure(i, weight=1)

        return frame

    def _dashboard_classe_chart(self, parent, classes):
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        if not classes:
            return

        chart_frame = ctk.CTkFrame(parent, fg_color="#1C1F2E", corner_radius=12)
        chart_frame.pack(fill="x", padx=20, pady=8)
        ctk.CTkLabel(chart_frame, text="📊  Effectifs par classe",
                     font=("Helvetica", 14, "bold"), text_color="#E2E8F0",
                     anchor="w").pack(padx=20, pady=(14, 6), fill="x")

        labels = [c['nom'] for c in classes]
        values = [c.get('nb_eleves', 0) for c in classes]
        colors = ["#4DA3FF", "#43C59E", "#F59E0B", "#A78BFA", "#F87171", "#34D399"]

        fig, ax = plt.subplots(figsize=(9, 3))
        fig.patch.set_facecolor("#1C1F2E")
        ax.set_facecolor("#252836")
        bars = ax.bar(labels, values, color=colors[:len(labels)], width=0.5, edgecolor="none")
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.15,
                    str(int(bar.get_height())), ha='center', va='bottom',
                    color='white', fontsize=10)
        ax.set_ylabel("Nb élèves", color="#94A3B8")
        ax.tick_params(colors="#94A3B8")
        ax.spines['bottom'].set_color("#3B4161")
        ax.spines['left'].set_color("#3B4161")
        for spine in ['top', 'right']:
            ax.spines[spine].set_visible(False)

        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x", padx=16, pady=(0, 14))
        plt.close(fig)

    def _logout(self):
        AuthController.logout()
        self.destroy()
        import main
        main.start()

"""Vue Classes - Gestion des classes avec affichage des élèves."""

import customtkinter as ctk
from tkinter import ttk, messagebox
from controllers.controllers import ClasseController, ProfesseurController


class ClassesView(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.selected_id = None
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        # Panneau gauche - liste classes
        paned = ctk.CTkFrame(self, fg_color="transparent")
        paned.pack(fill="both", expand=True, padx=20, pady=16)
        paned.columnconfigure(0, weight=1)
        paned.columnconfigure(1, weight=2)
        paned.rowconfigure(0, weight=1)

        # ─── Colonne gauche ───
        left = ctk.CTkFrame(paned, fg_color="#1C1F2E", corner_radius=12)
        left.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        ctk.CTkLabel(left, text="🏫  Classes", font=("Helvetica", 17, "bold"),
                     text_color="#E2E8F0").pack(padx=16, pady=(14, 8), anchor="w")
        ctk.CTkButton(left, text="➕  Ajouter une classe", height=36,
                       fg_color="#4DA3FF", hover_color="#3B8DE8",
                       font=("Helvetica", 11, "bold"),
                       command=self._open_form).pack(padx=14, pady=(0, 10), fill="x")

        style = ttk.Style()
        style.configure("Custom.Treeview", background="#252836", fieldbackground="#252836",
                         foreground="#E2E8F0", rowheight=40, font=("Helvetica", 11))
        style.configure("Custom.Treeview.Heading", background="#0F4C81", foreground="white",
                         font=("Helvetica", 11, "bold"), relief="flat")
        style.map("Custom.Treeview", background=[("selected", "#4DA3FF")], foreground=[("selected", "white")])

        cols = ("Classe", "Niveau", "Élèves", "Prof. Principal")
        self.tree = ttk.Treeview(left, columns=cols, show="headings",
                                  style="Custom.Treeview", selectmode="browse")
        widths = [110, 90, 70, 140]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=8, pady=4)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        btn_bar = ctk.CTkFrame(left, fg_color="transparent")
        btn_bar.pack(fill="x", padx=10, pady=8)
        ctk.CTkButton(btn_bar, text="✏️ Modifier", height=32, fg_color="#252836", hover_color="#3B4161",
                       command=self._edit).pack(side="left", fill="x", expand=True, padx=4)
        ctk.CTkButton(btn_bar, text="🗑️ Supprimer", height=32, fg_color="#3D1515", hover_color="#5C2020",
                       text_color="#FF6B6B", command=self._delete).pack(side="left", fill="x", expand=True, padx=4)

        # ─── Colonne droite - élèves ───
        self.right = ctk.CTkFrame(paned, fg_color="#1C1F2E", corner_radius=12)
        self.right.grid(row=0, column=1, padx=(8, 0), sticky="nsew")

        self.lbl_classe = ctk.CTkLabel(self.right, text="👈  Sélectionnez une classe",
                                        font=("Helvetica", 14), text_color="#6B7280")
        self.lbl_classe.pack(pady=40)

    def _load_data(self):
        data = ClasseController.get_all()
        self.tree.delete(*self.tree.get_children())
        for c in data:
            self.tree.insert("", "end", iid=str(c['id']), values=(
                c.get('nom'), c.get('niveau'),
                c.get('nb_eleves', 0), c.get('professeur_nom', '—')))

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = int(sel[0])
        self._show_eleves(self.selected_id)

    def _show_eleves(self, classe_id):
        for w in self.right.winfo_children():
            w.destroy()
        classe = ClasseController.get_by_id(classe_id)
        if not classe:
            return
        ctk.CTkLabel(self.right, text=f"📋  Élèves — {classe['nom']}",
                     font=("Helvetica", 15, "bold"), text_color="#E2E8F0").pack(padx=16, pady=(14, 8), anchor="w")

        cols = ("N°", "Matricule", "Nom", "Prénom", "Sexe", "Téléphone")
        tree2 = ttk.Treeview(self.right, columns=cols, show="headings",
                               style="Custom.Treeview", selectmode="browse")
        widths2 = [40, 110, 130, 130, 50, 120]
        for col, w in zip(cols, widths2):
            tree2.heading(col, text=col)
            tree2.column(col, width=w, anchor="center")
        eleves = ClasseController.get_eleves(classe_id)
        for i, e in enumerate(eleves, 1):
            tree2.insert("", "end", values=(i, e.get('matricule'), e.get('nom'),
                                             e.get('prenom'), e.get('sexe'), e.get('telephone')))
        vsb = ctk.CTkScrollbar(self.right, command=tree2.yview)
        tree2.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y", padx=(0, 8), pady=8)
        tree2.pack(fill="both", expand=True, padx=8, pady=8)
        ctk.CTkLabel(self.right, text=f"Total : {len(eleves)} élève(s)",
                     font=("Helvetica", 11), text_color="#6B7280").pack(pady=6)

    def _open_form(self, data=None):
        ClasseFormModal(self, data, callback=self._load_data)

    def _edit(self):
        if not self.selected_id:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une classe.")
            return
        self._open_form(ClasseController.get_by_id(self.selected_id))

    def _delete(self):
        if not self.selected_id:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une classe.")
            return
        if messagebox.askyesno("Suppression", "Supprimer cette classe ?"):
            ClasseController.delete(self.selected_id)
            self.selected_id = None
            self._load_data()
            for w in self.right.winfo_children():
                w.destroy()
            ctk.CTkLabel(self.right, text="👈  Sélectionnez une classe",
                          font=("Helvetica", 14), text_color="#6B7280").pack(pady=40)


class ClasseFormModal(ctk.CTkToplevel):

    def __init__(self, parent, data=None, callback=None):
        super().__init__(parent)
        self.data = data or {}
        self.callback = callback
        self.is_edit = bool(data)
        self.title("Modifier la classe" if self.is_edit else "Ajouter une classe")
        self.geometry("480x420")
        self.resizable(False, False)
        self.configure(fg_color="#0F1117")
        self.grab_set()
        self._build_ui()
        self._center()

    def _center(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 480) // 2
        y = (self.winfo_screenheight() - 420) // 2
        self.geometry(f"480x420+{x}+{y}")

    def _build_ui(self):
        card = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        card.pack(fill="both", expand=True, padx=16, pady=16)
        ctk.CTkLabel(card, text=f"{'✏️' if self.is_edit else '➕'}  {'Modifier' if self.is_edit else 'Ajouter'} une classe",
                     font=("Helvetica", 16, "bold"), text_color="#4DA3FF").pack(pady=(14, 16))

        def lbl_entry(parent, label, key, placeholder="", val=""):
            f = ctk.CTkFrame(parent, fg_color="transparent")
            f.pack(fill="x", padx=20, pady=5)
            ctk.CTkLabel(f, text=label, font=("Helvetica", 11), text_color="#94A3B8", anchor="w").pack(fill="x")
            e = ctk.CTkEntry(f, placeholder_text=placeholder, height=38,
                              fg_color="#252836", border_color="#3B4161", font=("Helvetica", 12))
            e.pack(fill="x")
            v = self.data.get(key, val)
            if v:
                e.insert(0, str(v))
            return e

        self.e_nom = lbl_entry(card, "Nom de la classe *", "nom", "ex: 3ème A")
        self.e_annee = lbl_entry(card, "Année scolaire *", "annee_scolaire", "2024-2025")
        self.e_cap = lbl_entry(card, "Capacité", "capacite", "40")

        # Niveau
        f_niv = ctk.CTkFrame(card, fg_color="transparent")
        f_niv.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(f_niv, text="Niveau", font=("Helvetica", 11), text_color="#94A3B8", anchor="w").pack(fill="x")
        niveaux = ["6ème", "5ème", "4ème", "3ème", "2nde", "1ère", "Terminale"]
        self.niveau_var = ctk.StringVar(value=self.data.get('niveau', niveaux[0]))
        ctk.CTkOptionMenu(f_niv, variable=self.niveau_var, values=niveaux,
                           height=38, fg_color="#252836", button_color="#3B4161",
                           font=("Helvetica", 12)).pack(fill="x")

        # Professeur principal
        profs = ProfesseurController.get_all_light()
        self.prof_map = {"— Aucun —": None}
        for p in profs:
            self.prof_map[p['nom_complet']] = p['id']
        cur_prof = next((p['nom_complet'] for p in profs if p['id'] == self.data.get('professeur_principal_id')), "— Aucun —")
        f_prof = ctk.CTkFrame(card, fg_color="transparent")
        f_prof.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(f_prof, text="Professeur principal", font=("Helvetica", 11), text_color="#94A3B8", anchor="w").pack(fill="x")
        self.prof_var = ctk.StringVar(value=cur_prof)
        ctk.CTkOptionMenu(f_prof, variable=self.prof_var, values=list(self.prof_map.keys()),
                           height=38, fg_color="#252836", button_color="#3B4161",
                           font=("Helvetica", 12)).pack(fill="x")

        btn_f = ctk.CTkFrame(card, fg_color="transparent")
        btn_f.pack(fill="x", padx=20, pady=14)
        ctk.CTkButton(btn_f, text="Annuler", height=40, fg_color="#252836",
                       hover_color="#3B4161", command=self.destroy).pack(side="left", fill="x", expand=True, padx=4)
        ctk.CTkButton(btn_f, text="✅  Enregistrer", height=40, fg_color="#4DA3FF",
                       hover_color="#3B8DE8", font=("Helvetica", 12, "bold"),
                       command=self._save).pack(side="left", fill="x", expand=True, padx=4)

    def _save(self):
        nom = self.e_nom.get().strip()
        annee = self.e_annee.get().strip()
        if not nom or not annee:
            messagebox.showerror("Erreur", "Le nom et l'année scolaire sont obligatoires.", parent=self)
            return
        try:
            cap = int(self.e_cap.get() or 40)
        except ValueError:
            cap = 40
        data = {
            'nom': nom, 'niveau': self.niveau_var.get(),
            'annee_scolaire': annee, 'capacite': cap,
            'professeur_principal_id': self.prof_map.get(self.prof_var.get())
        }
        if self.is_edit:
            ClasseController.update(self.data['id'], data)
        else:
            ClasseController.create(data)
        if self.callback:
            self.callback()
        self.destroy()

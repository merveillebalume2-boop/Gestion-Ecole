"""
Vue Élèves - Gestion complète des élèves avec CRUD et recherche.
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
from controllers.controllers import EleveController, ClasseController


class StudentsView(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.selected_id = None
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        # En-tête
        header = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        header.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(header, text="👨‍🎓  Gestion des Élèves",
                     font=("Helvetica", 20, "bold"), text_color="#E2E8F0").pack(
                         side="left", padx=20, pady=14)
        ctk.CTkButton(header, text="➕  Ajouter", height=36, width=130,
                       fg_color="#4DA3FF", hover_color="#3B8DE8",
                       font=("Helvetica", 12, "bold"),
                       command=self._open_form).pack(side="right", padx=20, pady=12)

        # Barre recherche
        search_bar = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=10)
        search_bar.pack(fill="x", padx=20, pady=4)

        self.search_var = ctk.StringVar()
        self.search_var.trace("w", lambda *a: self._load_data())
        ctk.CTkEntry(search_bar, placeholder_text="🔍  Rechercher par nom, prénom, matricule...",
                      textvariable=self.search_var, height=38, corner_radius=8,
                      fg_color="#252836", border_color="#3B4161",
                      font=("Helvetica", 12)).pack(side="left", padx=12, pady=10, fill="x", expand=True)

        # Filtre classe
        classes = ClasseController.get_all_light()
        self.classe_options = {"Toutes les classes": None}
        for c in classes:
            self.classe_options[c['nom']] = c['id']
        self.classe_var = ctk.StringVar(value="Toutes les classes")
        ctk.CTkOptionMenu(search_bar, variable=self.classe_var,
                           values=list(self.classe_options.keys()),
                           width=200, height=36, corner_radius=8,
                           fg_color="#252836", button_color="#3B4161",
                           font=("Helvetica", 11),
                           command=lambda _: self._load_data()).pack(side="left", padx=8, pady=10)

        # Tableau
        table_frame = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        table_frame.pack(fill="both", expand=True, padx=20, pady=8)

        # Style ttk
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview",
                         background="#252836", fieldbackground="#252836",
                         foreground="#E2E8F0", rowheight=36,
                         font=("Helvetica", 11))
        style.configure("Custom.Treeview.Heading",
                         background="#0F4C81", foreground="white",
                         font=("Helvetica", 11, "bold"), relief="flat")
        style.map("Custom.Treeview",
                   background=[("selected", "#4DA3FF")],
                   foreground=[("selected", "white")])

        cols = ("Matricule", "Nom", "Prénom", "Date Naiss.", "Classe", "Téléphone", "Parent")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings",
                                  style="Custom.Treeview", selectmode="browse")
        widths = [110, 130, 130, 110, 100, 120, 160]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, minwidth=80, anchor="center")

        vsb = ctk.CTkScrollbar(table_frame, command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y", pady=4)
        self.tree.pack(fill="both", expand=True, padx=8, pady=8)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda e: self._edit())

        # Barre actions
        action_bar = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=10)
        action_bar.pack(fill="x", padx=20, pady=(0, 16))
        self.lbl_count = ctk.CTkLabel(action_bar, text="0 élève(s)",
                                       font=("Helvetica", 11), text_color="#6B7280")
        self.lbl_count.pack(side="left", padx=16, pady=10)
        ctk.CTkButton(action_bar, text="✏️  Modifier", height=34, width=120,
                       fg_color="#252836", hover_color="#3B4161",
                       command=self._edit).pack(side="right", padx=6, pady=8)
        ctk.CTkButton(action_bar, text="🗑️  Supprimer", height=34, width=120,
                       fg_color="#3D1515", hover_color="#5C2020", text_color="#FF6B6B",
                       command=self._delete).pack(side="right", padx=6, pady=8)

    def _load_data(self):
        search = self.search_var.get()
        classe_id = self.classe_options.get(self.classe_var.get())
        data = EleveController.get_all(search, classe_id)
        self.tree.delete(*self.tree.get_children())
        for e in data:
            self.tree.insert("", "end", iid=str(e['id']), values=(
                e.get('matricule', ''), e.get('nom', ''), e.get('prenom', ''),
                e.get('date_naissance', ''), e.get('classe_nom', ''),
                e.get('telephone', ''), e.get('nom_parent', '')
            ))
        self.lbl_count.configure(text=f"{len(data)} élève(s)")

    def _on_select(self, event):
        sel = self.tree.selection()
        self.selected_id = int(sel[0]) if sel else None

    def _open_form(self, eleve_data=None):
        EleveFormModal(self, eleve_data, callback=self._load_data)

    def _edit(self):
        if not self.selected_id:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un élève.")
            return
        data = EleveController.get_by_id(self.selected_id)
        self._open_form(data)

    def _delete(self):
        if not self.selected_id:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un élève.")
            return
        if messagebox.askyesno("Suppression", "Êtes-vous sûr de vouloir supprimer cet élève ?"):
            EleveController.delete(self.selected_id)
            self.selected_id = None
            self._load_data()


class EleveFormModal(ctk.CTkToplevel):
    """Formulaire d'ajout/modification d'un élève."""

    def __init__(self, parent, data=None, callback=None):
        super().__init__(parent)
        self.data = data or {}
        self.callback = callback
        self.is_edit = bool(data)
        title = "Modifier l'élève" if self.is_edit else "Ajouter un élève"
        self.title(title)
        self.geometry("580x680")
        self.resizable(False, False)
        self.configure(fg_color="#0F1117")
        self.grab_set()
        self._build_ui()
        self._center()

    def _center(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 580) // 2
        y = (self.winfo_screenheight() - 680) // 2
        self.geometry(f"580x680+{x}+{y}")

    def _field(self, parent, label, key, placeholder="", row=0, col=0):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.grid(row=row, column=col, padx=10, pady=6, sticky="ew")
        ctk.CTkLabel(f, text=label, font=("Helvetica", 11), text_color="#94A3B8",
                      anchor="w").pack(fill="x")
        entry = ctk.CTkEntry(f, placeholder_text=placeholder, height=38,
                              fg_color="#252836", border_color="#3B4161",
                              font=("Helvetica", 12))
        entry.pack(fill="x")
        if self.data.get(key):
            entry.insert(0, str(self.data[key]))
        self._entries[key] = entry

    def _build_ui(self):
        self._entries = {}
        scroll = ctk.CTkScrollableFrame(self, fg_color="#1C1F2E", corner_radius=12)
        scroll.pack(fill="both", expand=True, padx=16, pady=16)

        is_edit = "Modifier" if self.is_edit else "Ajouter"
        ctk.CTkLabel(scroll, text=f"{'✏️' if self.is_edit else '➕'}  {is_edit} un élève",
                     font=("Helvetica", 16, "bold"), text_color="#4DA3FF").pack(
                         pady=(10, 14), padx=16)

        grid = ctk.CTkFrame(scroll, fg_color="transparent")
        grid.pack(fill="x", padx=8)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        self._field(grid, "Matricule", "matricule", "Auto-généré", 0, 0)
        self._field(grid, "Nom *", "nom", "Nom de famille", 0, 1)
        self._field(grid, "Prénom *", "prenom", "Prénom", 1, 0)
        self._field(grid, "Date de naissance", "date_naissance", "JJ/MM/AAAA", 1, 1)
        self._field(grid, "Téléphone", "telephone", "+243 XXX XXX XXX", 2, 0)
        self._field(grid, "Email", "email", "email@exemple.com", 2, 1)

        # Sexe
        f_sexe = ctk.CTkFrame(grid, fg_color="transparent")
        f_sexe.grid(row=3, column=0, padx=10, pady=6, sticky="ew")
        ctk.CTkLabel(f_sexe, text="Sexe", font=("Helvetica", 11), text_color="#94A3B8", anchor="w").pack(fill="x")
        self.sexe_var = ctk.StringVar(value=self.data.get('sexe', 'M'))
        seg = ctk.CTkSegmentedButton(f_sexe, values=["M", "F"], variable=self.sexe_var,
                                      fg_color="#252836", selected_color="#4DA3FF")
        seg.pack(fill="x")

        # Classe
        classes = ClasseController.get_all_light()
        self.classe_map = {c['nom']: c['id'] for c in classes}
        cur_classe = next((c['nom'] for c in classes if c['id'] == self.data.get('classe_id')), classes[0]['nom'] if classes else "")
        f_classe = ctk.CTkFrame(grid, fg_color="transparent")
        f_classe.grid(row=3, column=1, padx=10, pady=6, sticky="ew")
        ctk.CTkLabel(f_classe, text="Classe *", font=("Helvetica", 11), text_color="#94A3B8", anchor="w").pack(fill="x")
        self.classe_var = ctk.StringVar(value=cur_classe)
        ctk.CTkOptionMenu(f_classe, variable=self.classe_var,
                           values=list(self.classe_map.keys()) or ["—"],
                           height=38, fg_color="#252836", button_color="#3B4161",
                           font=("Helvetica", 12)).pack(fill="x")

        self._field(grid, "Adresse", "adresse", "Quartier, avenue...", 4, 0)
        self._field(grid, "Nom du parent/tuteur", "nom_parent", "Nom complet", 4, 1)
        self._field(grid, "Téléphone parent", "telephone_parent", "+243 XXX XXX XXX", 5, 0)

        # Boutons
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(pady=16, padx=8, fill="x")
        ctk.CTkButton(btn_frame, text="Annuler", height=40, fg_color="#252836",
                       hover_color="#3B4161", command=self.destroy).pack(side="left", padx=6, fill="x", expand=True)
        ctk.CTkButton(btn_frame, text="✅  Enregistrer", height=40,
                       fg_color="#4DA3FF", hover_color="#3B8DE8",
                       font=("Helvetica", 12, "bold"),
                       command=self._save).pack(side="left", padx=6, fill="x", expand=True)

    def _save(self):
        data = {k: e.get() for k, e in self._entries.items()}
        data['sexe'] = self.sexe_var.get()
        data['classe_id'] = self.classe_map.get(self.classe_var.get())

        if not data.get('nom') or not data.get('prenom'):
            messagebox.showerror("Erreur", "Le nom et le prénom sont obligatoires.", parent=self)
            return
        if self.is_edit:
            EleveController.update(self.data['id'], data)
        else:
            EleveController.create(data)
        if self.callback:
            self.callback()
        self.destroy()

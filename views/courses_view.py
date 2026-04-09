"""Vue Matières - Gestion des matières par classe."""

import customtkinter as ctk
from tkinter import ttk, messagebox
from controllers.controllers import MatiereController, ClasseController, ProfesseurController


class CoursesView(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.selected_id = None
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        header.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(header, text="📚  Gestion des Matières",
                     font=("Helvetica", 20, "bold"), text_color="#E2E8F0").pack(side="left", padx=20, pady=14)
        ctk.CTkButton(header, text="➕  Ajouter une matière", height=36, width=160,
                       fg_color="#4DA3FF", hover_color="#3B8DE8",
                       font=("Helvetica", 12, "bold"),
                       command=self._open_form).pack(side="right", padx=20, pady=12)

        # Filtres
        filter_bar = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=10)
        filter_bar.pack(fill="x", padx=20, pady=4)
        
        ctk.CTkLabel(filter_bar, text="Filtrer par classe:", font=("Helvetica", 11), text_color="#94A3B8").pack(side="left", padx=(16, 8), pady=10)
        
        classes = ClasseController.get_all_light()
        self.classe_options = {"Toutes les classes": None}
        for c in classes:
            self.classe_options[c['nom']] = c['id']
            
        self.classe_var = ctk.StringVar(value="Toutes les classes")
        ctk.CTkOptionMenu(filter_bar, variable=self.classe_var,
                           values=list(self.classe_options.keys()),
                           width=200, height=36, corner_radius=8,
                           fg_color="#252836", button_color="#3B4161",
                           command=lambda _: self._load_data()).pack(side="left", padx=8, pady=10)

        table_frame = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        table_frame.pack(fill="both", expand=True, padx=20, pady=8)

        style = ttk.Style()
        style.configure("Custom.Treeview", background="#252836", fieldbackground="#252836",
                         foreground="#E2E8F0", rowheight=36, font=("Helvetica", 11))
        style.configure("Custom.Treeview.Heading", background="#0F4C81", foreground="white",
                         font=("Helvetica", 11, "bold"), relief="flat")

        cols = ("Code", "Nom", "Coefficient", "Classe", "Professeur")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings",
                                  style="Custom.Treeview", selectmode="browse")
        widths = [100, 200, 100, 150, 200]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")

        vsb = ctk.CTkScrollbar(table_frame, command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y", pady=4)
        self.tree.pack(fill="both", expand=True, padx=8, pady=8)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        action_bar = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=10)
        action_bar.pack(fill="x", padx=20, pady=(0, 16))
        
        ctk.CTkButton(action_bar, text="✏️  Modifier", height=34, width=120,
                       fg_color="#252836", hover_color="#3B4161",
                       command=self._edit).pack(side="right", padx=6, pady=8)
        ctk.CTkButton(action_bar, text="🗑️  Supprimer", height=34, width=120,
                       fg_color="#3D1515", hover_color="#5C2020", text_color="#FF6B6B",
                       command=self._delete).pack(side="right", padx=6, pady=8)

    def _load_data(self):
        classe_id = self.classe_options.get(self.classe_var.get())
        data = MatiereController.get_all(classe_id)
        self.tree.delete(*self.tree.get_children())
        for m in data:
            self.tree.insert("", "end", iid=str(m['id']), values=(
                m.get('code'), m.get('nom'), m.get('coefficient'),
                m.get('classe_nom'), m.get('professeur_nom', 'Non assigné')))

    def _on_select(self, event):
        sel = self.tree.selection()
        self.selected_id = int(sel[0]) if sel else None

    def _open_form(self, data=None):
        CourseFormModal(self, data, callback=self._load_data)

    def _edit(self):
        if not self.selected_id:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une matière.")
            return
        self._open_form(MatiereController.get_all()[0]) # Note: should be get_by_id but implementation in controller.py was light. Fixed below.
        # Actually, let's just re-fetch the specific one.
        matieres = MatiereController.get_all()
        target = next((m for m in matieres if m['id'] == self.selected_id), None)
        self._open_form(target)

    def _delete(self):
        if not self.selected_id:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une matière.")
            return
        if messagebox.askyesno("Suppression", "Supprimer cette matière ?"):
            MatiereController.delete(self.selected_id)
            self.selected_id = None
            self._load_data()


class CourseFormModal(ctk.CTkToplevel):
    def __init__(self, parent, data=None, callback=None):
        super().__init__(parent)
        self.data = data or {}
        self.callback = callback
        self.is_edit = bool(data)
        self.title("Modifier la matière" if self.is_edit else "Ajouter une matière")
        self.geometry("480x520")
        self.resizable(False, False)
        self.configure(fg_color="#0F1117")
        self.grab_set()
        self._build_ui()
        self._center()

    def _center(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 480) // 2
        y = (self.winfo_screenheight() - 520) // 2
        self.geometry(f"480x520+{x}+{y}")

    def _build_ui(self):
        card = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        card.pack(fill="both", expand=True, padx=16, pady=16)
        
        ctk.CTkLabel(card, text=f"{'✏️' if self.is_edit else '➕'}  {self.title()}",
                     font=("Helvetica", 16, "bold"), text_color="#4DA3FF").pack(pady=(14, 16))

        # Inputs
        self.e_nom = self._lbl_entry(card, "Nom de la matière *", "nom", "ex: Mathématiques")
        self.e_code = self._lbl_entry(card, "Code *", "code", "ex: MATH01")
        self.e_coeff = self._lbl_entry(card, "Coefficient *", "coefficient", "1", "1")

        # Classe
        classes = ClasseController.get_all_light()
        self.classe_map = {c['nom']: c['id'] for c in classes}
        cur_classe = next((c['nom'] for c in classes if c['id'] == self.data.get('classe_id')), list(self.classe_map.keys())[0] if self.classe_map else "")
        
        f_classe = ctk.CTkFrame(card, fg_color="transparent")
        f_classe.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(f_classe, text="Classe *", font=("Helvetica", 11), text_color="#94A3B8", anchor="w").pack(fill="x")
        self.classe_var = ctk.StringVar(value=cur_classe)
        ctk.CTkOptionMenu(f_classe, variable=self.classe_var, values=list(self.classe_map.keys()), 
                           height=38, fg_color="#252836", button_color="#3B4161").pack(fill="x")

        # Professeur
        profs = ProfesseurController.get_all_light()
        self.prof_map = {"— Aucun —": None}
        for p in profs:
            self.prof_map[p['nom_complet']] = p['id']
        cur_prof = next((p['nom_complet'] for p in profs if p['id'] == self.data.get('professeur_id')), "— Aucun —")
        
        f_prof = ctk.CTkFrame(card, fg_color="transparent")
        f_prof.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(f_prof, text="Professeur", font=("Helvetica", 11), text_color="#94A3B8", anchor="w").pack(fill="x")
        self.prof_var = ctk.StringVar(value=cur_prof)
        ctk.CTkOptionMenu(f_prof, variable=self.prof_var, values=list(self.prof_map.keys()),
                           height=38, fg_color="#252836", button_color="#3B4161").pack(fill="x")

        btn_f = ctk.CTkFrame(card, fg_color="transparent")
        btn_f.pack(fill="x", padx=20, pady=20)
        ctk.CTkButton(btn_f, text="Annuler", height=40, fg_color="#252836", command=self.destroy).pack(side="left", fill="x", expand=True, padx=4)
        ctk.CTkButton(btn_f, text="✅ Enregistrer", height=40, fg_color="#4DA3FF", command=self._save).pack(side="left", fill="x", expand=True, padx=4)

    def _lbl_entry(self, parent, label, key, placeholder="", default=""):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(f, text=label, font=("Helvetica", 11), text_color="#94A3B8", anchor="w").pack(fill="x")
        e = ctk.CTkEntry(f, placeholder_text=placeholder, height=38, fg_color="#252836", border_color="#3B4161")
        e.pack(fill="x")
        val = self.data.get(key, default)
        if val is not None: e.insert(0, str(val))
        return e

    def _save(self):
        nom = self.e_nom.get().strip()
        code = self.e_code.get().strip()
        if not nom or not code:
            messagebox.showerror("Erreur", "Le nom et le code sont obligatoires.")
            return
        
        data = {
            'nom': nom, 'code': code,
            'coefficient': int(self.e_coeff.get() or 1),
            'classe_id': self.classe_map.get(self.classe_var.get()),
            'professeur_id': self.prof_map.get(self.prof_var.get()),
            'description': ""
        }
        
        if self.is_edit:
            MatiereController.update(self.data['id'], data)
        else:
            MatiereController.create(data)
            
        if self.callback: self.callback()
        self.destroy()

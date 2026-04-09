"""Vue Notes - Saisie et consultation des notes."""

import customtkinter as ctk
from tkinter import ttk, messagebox
from controllers.controllers import NoteController, ClasseController, MatiereController, EleveController


class GradesView(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        header.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(header, text="📝  Gestion des Notes",
                     font=("Helvetica", 20, "bold"), text_color="#E2E8F0").pack(side="left", padx=20, pady=14)
        
        # Filtres
        filter_bar = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=10)
        filter_bar.pack(fill="x", padx=20, pady=4)

        # Classe
        ctk.CTkLabel(filter_bar, text="Classe:", font=("Helvetica", 11), text_color="#94A3B8").pack(side="left", padx=(16, 4), pady=10)
        classes = ClasseController.get_all_light()
        self.classe_map = {c['nom']: c['id'] for c in classes}
        self.classe_var = ctk.StringVar(value=list(self.classe_map.keys())[0] if self.classe_map else "")
        ctk.CTkOptionMenu(filter_bar, variable=self.classe_var, values=list(self.classe_map.keys()),
                           width=140, height=34, command=self._on_classe_change).pack(side="left", padx=4)

        # Matière
        ctk.CTkLabel(filter_bar, text="Matière:", font=("Helvetica", 11), text_color="#94A3B8").pack(side="left", padx=(12, 4), pady=10)
        self.matiere_var = ctk.StringVar(value="Chargement...")
        self.matiere_menu = ctk.CTkOptionMenu(filter_bar, variable=self.matiere_var, values=["—"],
                                               width=180, height=34, command=lambda _: self._load_data())
        self.matiere_menu.pack(side="left", padx=4)

        # Trimestre
        ctk.CTkLabel(filter_bar, text="Trimestre:", font=("Helvetica", 11), text_color="#94A3B8").pack(side="left", padx=(12, 4), pady=10)
        self.trimestre_var = ctk.StringVar(value="1")
        ctk.CTkOptionMenu(filter_bar, variable=self.trimestre_var, values=["1", "2", "3"],
                           width=80, height=34, command=lambda _: self._load_data()).pack(side="left", padx=4)

        ctk.CTkButton(filter_bar, text=" Saisir Notes", height=34, fg_color="#4DA3FF",
                       command=self._open_entry_form).pack(side="right", padx=16)

        # Tableau
        table_frame = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        table_frame.pack(fill="both", expand=True, padx=20, pady=8)

        style = ttk.Style()
        style.configure("Custom.Treeview", background="#252836", fieldbackground="#252836",
                         foreground="#E2E8F0", rowheight=36, font=("Helvetica", 11))
        
        cols = ("Matricule", "Nom", "Prénom", "Note", "Type", "Commentaire")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", style="Custom.Treeview")
        widths = [110, 150, 150, 80, 100, 200]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")
        
        self.tree.pack(fill="both", expand=True, padx=8, pady=8)

    def _on_classe_change(self, _):
        classe_id = self.classe_map.get(self.classe_var.get())
        matieres = MatiereController.get_by_classe(classe_id)
        self.matiere_map = {m['nom']: m['id'] for m in matieres}
        vals = list(self.matiere_map.keys())
        if not vals: vals = ["Aucune matière"]
        self.matiere_menu.configure(values=vals)
        self.matiere_var.set(vals[0])
        self._load_data()

    def _load_data(self):
        classe_id = self.classe_map.get(self.classe_var.get())
        matiere_id = getattr(self, 'matiere_map', {}).get(self.matiere_var.get())
        trimestre = int(self.trimestre_var.get())
        
        if not classe_id or not matiere_id:
            self.tree.delete(*self.tree.get_children())
            return

        data = NoteController.get_notes_classe(classe_id, trimestre, matiere_id)
        self.tree.delete(*self.tree.get_children())
        for n in data:
            self.tree.insert("", "end", values=(
                n.get('matricule'), n.get('nom'), n.get('prenom'),
                f"{n.get('note'):.2f}", n.get('type_note'), n.get('commentaire', '')))

    def _open_entry_form(self):
        classe_id = self.classe_map.get(self.classe_var.get())
        matiere_id = getattr(self, 'matiere_map', {}).get(self.matiere_var.get())
        if not classe_id or not matiere_id:
            messagebox.showwarning("Attention", "Veuillez sélectionner une classe et une matière.")
            return
        GradeEntryModal(self, classe_id, matiere_id, int(self.trimestre_var.get()), callback=self._load_data)


class GradeEntryModal(ctk.CTkToplevel):
    def __init__(self, parent, classe_id, matiere_id, trimestre, callback=None):
        super().__init__(parent)
        self.classe_id = classe_id
        self.matiere_id = matiere_id
        self.trimestre = trimestre
        self.callback = callback
        
        self.title("Saisie des notes")
        self.geometry("600x500")
        self.grab_set()
        self.configure(fg_color="#0F1117")
        self._build_ui()
        self._center()

    def _center(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 600) // 2
        y = (self.winfo_screenheight() - 500) // 2
        self.geometry(f"600x500+{x}+{y}")

    def _build_ui(self):
        main = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        main.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(main, text="Saisie rapide des notes", font=("Helvetica", 16, "bold"), text_color="#4DA3FF").pack(pady=10)
        
        # Eleve selection
        eleves = EleveController.get_all(classe_id=self.classe_id)
        self.eleve_map = {f"{e['nom']} {e['prenom']} ({e['matricule']})": e['id'] for e in eleves}
        
        f_row = ctk.CTkFrame(main, fg_color="transparent")
        f_row.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(f_row, text="Élève:", width=100, anchor="w").pack(side="left")
        self.eleve_var = ctk.StringVar(value=list(self.eleve_map.keys())[0] if self.eleve_map else "")
        ctk.CTkOptionMenu(f_row, variable=self.eleve_var, values=list(self.eleve_map.keys()), width=300).pack(side="left")

        # Note entry
        f_note = ctk.CTkFrame(main, fg_color="transparent")
        f_note.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(f_note, text="Note (0-20):", width=100, anchor="w").pack(side="left")
        self.e_note = ctk.CTkEntry(f_note, width=100)
        self.e_note.pack(side="left")
        
        # Type
        ctk.CTkLabel(f_note, text="Type:", width=60).pack(side="left", padx=(20,0))
        self.type_var = ctk.StringVar(value="Interrogation")
        ctk.CTkOptionMenu(f_note, variable=self.type_var, values=["Interrogation", "Examen", "Devoir"], width=130).pack(side="left")

        # Commentaire
        f_comm = ctk.CTkFrame(main, fg_color="transparent")
        f_comm.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(f_comm, text="Commentaire:", width=100, anchor="w").pack(side="left")
        self.e_comm = ctk.CTkEntry(f_comm, width=300)
        self.e_comm.pack(side="left")

        btn_f = ctk.CTkFrame(main, fg_color="transparent")
        btn_f.pack(fill="x", padx=20, pady=30)
        ctk.CTkButton(btn_f, text="Annuler", command=self.destroy).pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkButton(btn_f, text="Enregistrer la note", fg_color="#4DA3FF", command=self._save).pack(side="left", fill="x", expand=True, padx=5)

    def _save(self):
        try:
            note = float(self.e_note.get())
            if not (0 <= note <= 20): raise ValueError
        except:
            messagebox.showerror("Erreur", "Note invalide (doit être entre 0 et 20)")
            return
            
        eleve_id = self.eleve_map.get(self.eleve_var.get())
        if not eleve_id: return
        
        data = {
            'eleve_id': eleve_id,
            'matiere_id': self.matiere_id,
            'trimestre': self.trimestre,
            'note': note,
            'type_note': self.type_var.get(),
            'commentaire': self.e_comm.get()
        }
        
        NoteController.create(data)
        if self.callback: self.callback()
        self.e_note.delete(0, "end")
        self.e_comm.delete(0, "end")
        messagebox.showinfo("Succès", "Note enregistrée.")

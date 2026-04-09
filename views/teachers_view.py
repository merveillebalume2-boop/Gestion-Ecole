"""Vue Professeurs - CRUD complet."""

import customtkinter as ctk
from tkinter import ttk, messagebox
from controllers.controllers import ProfesseurController


class TeachersView(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.selected_id = None
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        header.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(header, text="👩‍🏫  Gestion des Professeurs",
                     font=("Helvetica", 20, "bold"), text_color="#E2E8F0").pack(side="left", padx=20, pady=14)
        ctk.CTkButton(header, text="➕  Ajouter", height=36, width=130,
                       fg_color="#4DA3FF", hover_color="#3B8DE8",
                       font=("Helvetica", 12, "bold"),
                       command=self._open_form).pack(side="right", padx=20, pady=12)

        search_bar = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=10)
        search_bar.pack(fill="x", padx=20, pady=4)
        self.search_var = ctk.StringVar()
        self.search_var.trace("w", lambda *a: self._load_data())
        ctk.CTkEntry(search_bar, placeholder_text="🔍  Rechercher par nom, spécialité...",
                      textvariable=self.search_var, height=38, corner_radius=8,
                      fg_color="#252836", border_color="#3B4161",
                      font=("Helvetica", 12)).pack(padx=12, pady=10, fill="x", expand=True)

        table_frame = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        table_frame.pack(fill="both", expand=True, padx=20, pady=8)

        style = ttk.Style()
        style.configure("Custom.Treeview", background="#252836", fieldbackground="#252836",
                         foreground="#E2E8F0", rowheight=36, font=("Helvetica", 11))
        style.configure("Custom.Treeview.Heading", background="#0F4C81", foreground="white",
                         font=("Helvetica", 11, "bold"), relief="flat")
        style.map("Custom.Treeview", background=[("selected", "#4DA3FF")], foreground=[("selected", "white")])

        cols = ("Matricule", "Nom", "Prénom", "Spécialité", "Téléphone", "Email", "Date embauche")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings",
                                  style="Custom.Treeview", selectmode="browse")
        widths = [100, 130, 130, 150, 130, 170, 120]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, minwidth=80, anchor="center")

        vsb = ctk.CTkScrollbar(table_frame, command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y", pady=4)
        self.tree.pack(fill="both", expand=True, padx=8, pady=8)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Double-1>", lambda e: self._edit())

        action_bar = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=10)
        action_bar.pack(fill="x", padx=20, pady=(0, 16))
        self.lbl_count = ctk.CTkLabel(action_bar, text="0 professeur(s)",
                                       font=("Helvetica", 11), text_color="#6B7280")
        self.lbl_count.pack(side="left", padx=16, pady=10)
        ctk.CTkButton(action_bar, text="✏️  Modifier", height=34, width=120,
                       fg_color="#252836", hover_color="#3B4161",
                       command=self._edit).pack(side="right", padx=6, pady=8)
        ctk.CTkButton(action_bar, text="🗑️  Supprimer", height=34, width=120,
                       fg_color="#3D1515", hover_color="#5C2020", text_color="#FF6B6B",
                       command=self._delete).pack(side="right", padx=6, pady=8)

    def _load_data(self):
        data = ProfesseurController.get_all(self.search_var.get())
        self.tree.delete(*self.tree.get_children())
        for p in data:
            self.tree.insert("", "end", iid=str(p['id']), values=(
                p.get('matricule'), p.get('nom'), p.get('prenom'),
                p.get('specialite'), p.get('telephone'), p.get('email'), p.get('date_embauche')))
        self.lbl_count.configure(text=f"{len(data)} professeur(s)")

    def _on_select(self, event):
        sel = self.tree.selection()
        self.selected_id = int(sel[0]) if sel else None

    def _open_form(self, data=None):
        ProfesseurFormModal(self, data, callback=self._load_data)

    def _edit(self):
        if not self.selected_id:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un professeur.")
            return
        self._open_form(ProfesseurController.get_by_id(self.selected_id))

    def _delete(self):
        if not self.selected_id:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un professeur.")
            return
        if messagebox.askyesno("Suppression", "Supprimer ce professeur ?"):
            ProfesseurController.delete(self.selected_id)
            self.selected_id = None
            self._load_data()


class ProfesseurFormModal(ctk.CTkToplevel):

    def __init__(self, parent, data=None, callback=None):
        super().__init__(parent)
        self.data = data or {}
        self.callback = callback
        self.is_edit = bool(data)
        self.title("Modifier le professeur" if self.is_edit else "Ajouter un professeur")
        self.geometry("560x560")
        self.resizable(False, False)
        self.configure(fg_color="#0F1117")
        self.grab_set()
        self._entries = {}
        self._build_ui()
        self._center()

    def _center(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 560) // 2
        y = (self.winfo_screenheight() - 560) // 2
        self.geometry(f"560x560+{x}+{y}")

    def _field(self, parent, label, key, placeholder="", row=0, col=0):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.grid(row=row, column=col, padx=10, pady=6, sticky="ew")
        ctk.CTkLabel(f, text=label, font=("Helvetica", 11), text_color="#94A3B8", anchor="w").pack(fill="x")
        entry = ctk.CTkEntry(f, placeholder_text=placeholder, height=38,
                              fg_color="#252836", border_color="#3B4161", font=("Helvetica", 12))
        entry.pack(fill="x")
        if self.data.get(key):
            entry.insert(0, str(self.data[key]))
        self._entries[key] = entry

    def _build_ui(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color="#1C1F2E", corner_radius=12)
        scroll.pack(fill="both", expand=True, padx=16, pady=16)
        ctk.CTkLabel(scroll, text=f"{'✏️' if self.is_edit else '➕'}  {'Modifier' if self.is_edit else 'Ajouter'} un professeur",
                     font=("Helvetica", 16, "bold"), text_color="#4DA3FF").pack(pady=(10, 14), padx=16)

        grid = ctk.CTkFrame(scroll, fg_color="transparent")
        grid.pack(fill="x", padx=8)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        self._field(grid, "Matricule", "matricule", "Auto-généré", 0, 0)
        self._field(grid, "Nom *", "nom", "Nom de famille", 0, 1)
        self._field(grid, "Prénom *", "prenom", "Prénom", 1, 0)
        self._field(grid, "Spécialité", "specialite", "ex: Mathématiques", 1, 1)
        self._field(grid, "Téléphone", "telephone", "+243 XXX XXX XXX", 2, 0)
        self._field(grid, "Email", "email", "email@exemple.com", 2, 1)
        self._field(grid, "Adresse", "adresse", "Quartier, avenue...", 3, 0)
        self._field(grid, "Date d'embauche", "date_embauche", "JJ/MM/AAAA", 3, 1)
        self._field(grid, "Salaire (CDF)", "salaire", "0", 4, 0)

        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(pady=16, padx=8, fill="x")
        ctk.CTkButton(btn_frame, text="Annuler", height=40, fg_color="#252836",
                       hover_color="#3B4161", command=self.destroy).pack(side="left", padx=6, fill="x", expand=True)
        ctk.CTkButton(btn_frame, text="✅  Enregistrer", height=40,
                       fg_color="#4DA3FF", hover_color="#3B8DE8",
                       font=("Helvetica", 12, "bold"), command=self._save).pack(side="left", padx=6, fill="x", expand=True)

    def _save(self):
        data = {k: e.get() for k, e in self._entries.items()}
        if not data.get('nom') or not data.get('prenom'):
            messagebox.showerror("Erreur", "Le nom et le prénom sont obligatoires.", parent=self)
            return
        try:
            data['salaire'] = float(data.get('salaire', 0) or 0)
        except ValueError:
            data['salaire'] = 0
        if self.is_edit:
            ProfesseurController.update(self.data['id'], data)
        else:
            ProfesseurController.create(data)
        if self.callback:
            self.callback()
        self.destroy()

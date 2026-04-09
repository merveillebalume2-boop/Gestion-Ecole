"""Vue Présences - Appel quotidien."""

import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
from controllers.controllers import PresenceController, ClasseController


class AttendanceView(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        header.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(header, text="📅  Gestion des Présences",
                     font=("Helvetica", 20, "bold"), text_color="#E2E8F0").pack(side="left", padx=20, pady=14)

        # Filtres
        filter_bar = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=10)
        filter_bar.pack(fill="x", padx=20, pady=4)

        # Date
        ctk.CTkLabel(filter_bar, text="Date:", font=("Helvetica", 11), text_color="#94A3B8").pack(side="left", padx=(16, 4), pady=10)
        self.date_entry = ctk.CTkEntry(filter_bar, width=120)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.pack(side="left", padx=4)

        # Classe
        ctk.CTkLabel(filter_bar, text="Classe:", font=("Helvetica", 11), text_color="#94A3B8").pack(side="left", padx=(12, 4), pady=10)
        classes = ClasseController.get_all_light()
        self.classe_map = {c['nom']: c['id'] for c in classes}
        self.classe_var = ctk.StringVar(value=list(self.classe_map.keys())[0] if self.classe_map else "")
        ctk.CTkOptionMenu(filter_bar, variable=self.classe_var, values=list(self.classe_map.keys()),
                           width=140, command=lambda _: self._load_data()).pack(side="left", padx=4)

        ctk.CTkButton(filter_bar, text="Enregistrer l'Appel", fg_color="#4DA3FF", command=self._save_attendance).pack(side="right", padx=16)

        # Tableau
        table_frame = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        table_frame.pack(fill="both", expand=True, padx=20, pady=8)

        style = ttk.Style()
        style.configure("Custom.Treeview", rowheight=36)
        
        cols = ("ID", "Nom", "Prénom", "Statut", "Motif")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", style="Custom.Treeview")
        widths = [50, 150, 150, 120, 250]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")
        
        self.tree.pack(fill="both", expand=True, padx=8, pady=8)
        self.tree.bind("<Double-1>", self._on_double_click)

    def _load_data(self):
        date_str = self.date_entry.get()
        classe_id = self.classe_map.get(self.classe_var.get())
        if not classe_id: return

        # Load students of the class
        students = ClasseController.get_eleves(classe_id)
        # Load existing attendance if any
        existing = PresenceController.get_by_date(date_str, classe_id)
        stat_map = {e['eleve_id']: e['statut'] for e in existing}
        motif_map = {e['eleve_id']: e.get('motif', '') for e in existing}

        self.tree.delete(*self.tree.get_children())
        for s in students:
            statut = stat_map.get(s['id'], 'present') # Default to present
            self.tree.insert("", "end", iid=str(s['id']), values=(
                s['id'], s['nom'], s['prenom'], statut.upper(), motif_map.get(s['id'], '')
            ))

    def _on_double_click(self, event):
        item = self.tree.selection()[0]
        curr_statut = self.tree.item(item, "values")[3].lower()
        
        # Cycle through statuts
        order = ['present', 'absent', 'retard', 'excuse']
        idx = order.index(curr_statut)
        next_statut = order[(idx + 1) % len(order)]
        
        vals = list(self.tree.item(item, "values"))
        vals[3] = next_statut.upper()
        self.tree.item(item, values=vals)

    def _save_attendance(self):
        date_str = self.date_entry.get()
        rows = self.tree.get_children()
        appel_data = []
        for r in rows:
            v = self.tree.item(r, "values")
            appel_data.append({
                'eleve_id': int(v[0]),
                'date': date_str,
                'statut': v[3].lower(),
                'motif': v[4]
            })
        
        PresenceController.enregistrer_appel(appel_data)
        messagebox.showinfo("Succès", "L'appel a été enregistré avec succès.")
        self._load_data()

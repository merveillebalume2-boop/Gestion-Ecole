"""Vue Finances - Gestion des paiements."""

import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
from controllers.controllers import PaiementController, EleveController, ClasseController


class FinanceView(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        tabview = ctk.CTkTabview(self, fg_color="#1C1F2E", corner_radius=12, 
                                 segmented_button_selected_color="#4DA3FF")
        tabview.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.tab_payments = tabview.add("Historique Paiements")
        self.tab_arrears = tabview.add("Suivi des Impayés")
        
        self._setup_payments_tab()
        self._setup_arrears_tab()

    def _setup_payments_tab(self):
        # Header with Search
        header = ctk.CTkFrame(self.tab_payments, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=10)
        
        self.search_var = ctk.StringVar()
        self.search_var.trace("w", lambda *a: self._load_data())
        ctk.CTkEntry(header, placeholder_text="🔍 Rechercher un paiement (Nom, Matricule, Recu)...",
                      textvariable=self.search_var, height=38, width=400).pack(side="left", padx=5)
        
        ctk.CTkButton(header, text="+ Nouveau Paiement", fg_color="#4DA3FF", 
                       command=self._open_payment_modal).pack(side="right", padx=5)

        # Table
        table_frame = ctk.CTkFrame(self.tab_payments, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        cols = ("N° Reçu", "Élève", "Classe", "Type", "Montant", "Date", "Mode")
        self.tree_pay = ttk.Treeview(table_frame, columns=cols, show="headings")
        w_pay = [100, 180, 100, 150, 100, 100, 100]
        for col, w in zip(cols, w_pay):
            self.tree_pay.heading(col, text=col)
            self.tree_pay.column(col, width=w, anchor="center")
        self.tree_pay.pack(fill="both", expand=True)

    def _setup_arrears_tab(self):
        table_frame = ctk.CTkFrame(self.tab_arrears, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        cols = ("Matricule", "Nom", "Prénom", "Classe", "Payé", "Total Dû", "Reste")
        self.tree_arr = ttk.Treeview(table_frame, columns=cols, show="headings")
        for col in cols:
            self.tree_arr.heading(col, text=col)
            self.tree_arr.column(col, width=120, anchor="center")
        self.tree_arr.pack(fill="both", expand=True)

    def _load_data(self):
        # Payments
        search = self.search_var.get()
        payments = PaiementController.get_all(search=search)
        self.tree_pay.delete(*self.tree_pay.get_children())
        for p in payments:
            self.tree_pay.insert("", "end", values=(
                p['recu_numero'], p['eleve_nom'], p['classe_nom'],
                p['type_frais'], f"{p['montant']:,}", p['date_paiement'], p['mode_paiement']))

        # Arrears
        arrears = PaiementController.impayés()
        self.tree_arr.delete(*self.tree_arr.get_children())
        for a in arrears:
            self.tree_arr.insert("", "end", values=(
                a['matricule'], a['nom'], a['prenom'], a['classe'],
                f"{a['total_paye']:,}", f"{a['frais_total']:,}", f"{a['solde']:,}"))

    def _open_payment_modal(self):
        PaymentEntryModal(self, callback=self._load_data)


class PaymentEntryModal(ctk.CTkToplevel):
    def __init__(self, parent, callback=None):
        super().__init__(parent)
        self.callback = callback
        self.title("Nouveau Paiement")
        self.geometry("500x550")
        self.grab_set()
        self.configure(fg_color="#0F1117")
        self._build_ui()
        self._center()

    def _center(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 500) // 2
        y = (self.winfo_screenheight() - 550) // 2
        self.geometry(f"500x550+{x}+{y}")

    def _build_ui(self):
        main = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        main.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(main, text="💳 Enregistrer un Paiement", font=("Helvetica", 18, "bold"), text_color="#4DA3FF").pack(pady=20)

        # Eleve selection
        eleves = EleveController.get_all()
        self.eleve_map = {f"{e['nom']} {e['prenom']} ({e['matricule']})": e['id'] for e in eleves}
        
        self._lbl(main, "Élève:")
        self.eleve_var = ctk.StringVar(value=list(self.eleve_map.keys())[0] if self.eleve_map else "")
        ctk.CTkOptionMenu(main, variable=self.eleve_var, values=list(self.eleve_map.keys()), width=350).pack(pady=5)

        self._lbl(main, "Montant (CDF):")
        self.e_montant = ctk.CTkEntry(main, width=350)
        self.e_montant.pack(pady=5)

        self._lbl(main, "Type de Frais:")
        self.type_var = ctk.StringVar(value="Scolarité")
        ctk.CTkOptionMenu(main, variable=self.type_var, values=["Scolarité", "Inscription", "Examen", "Uniforme"], width=350).pack(pady=5)

        self._lbl(main, "Mode de Paiement:")
        self.mode_var = ctk.StringVar(value="Espèces")
        ctk.CTkOptionMenu(main, variable=self.mode_var, values=["Espèces", "Banque", "Mobile Money"], width=350).pack(pady=5)

        self._lbl(main, "Référence / Bordereau:")
        self.e_ref = ctk.CTkEntry(main, width=350)
        self.e_ref.pack(pady=5)

        btn_f = ctk.CTkFrame(main, fg_color="transparent")
        btn_f.pack(fill="x", padx=40, pady=30)
        ctk.CTkButton(btn_f, text="Annuler", command=self.destroy).pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkButton(btn_f, text="Valider Paiement", fg_color="#43C59E", command=self._save).pack(side="left", fill="x", expand=True, padx=5)

    def _lbl(self, parent, txt):
        ctk.CTkLabel(parent, text=txt, font=("Helvetica", 11), text_color="#94A3B8").pack(anchor="w", padx=75)

    def _save(self):
        try:
            montant = float(self.e_montant.get())
            if montant <= 0: raise ValueError
        except:
            messagebox.showerror("Erreur", "Montant invalide.")
            return

        eleve_id = self.eleve_map.get(self.eleve_var.get())
        if not eleve_id: return

        data = {
            'eleve_id': eleve_id,
            'montant': montant,
            'date_paiement': datetime.now().strftime("%Y-%m-%d"),
            'type_frais': self.type_var.get(),
            'mode_paiement': self.mode_var.get(),
            'reference': self.e_ref.get(),
            'commentaire': ""
        }
        
        success, recu = PaiementController.create(data)
        if success:
            messagebox.showinfo("Succès", f"Paiement enregistré d'un montant de {montant:,.0f} CDF\nN° Reçu: {recu}")
            from utils.pdf_generator import generer_recu_paiement
            # Fetch full payment data for PDF
            p_data = PaiementController.get_by_id(success)
            try:
                path = generer_recu_paiement(p_data)
                if messagebox.askyesno("PDF", "Reçu généré. Voulez-vous l'ouvrir ?"):
                    import os
                    os.startfile(path)
            except Exception as e:
                print(f"Erreur PDF: {e}")
            
            if self.callback: self.callback()
            self.destroy()

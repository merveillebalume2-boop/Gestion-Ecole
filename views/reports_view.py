"""Vue Rapports - Génération de documents PDF et Excel."""

import customtkinter as ctk
from tkinter import messagebox
import os
from controllers.controllers import ClasseController, EleveController, NoteController, PaiementController
from utils.pdf_generator import generer_releve_notes, generer_attestation, generer_liste_classe
from utils.excel_generator import exporter_liste_eleves, exporter_notes_classe, exporter_paiements


class ReportsView(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self._build_ui()

    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="#1C1F2E", corner_radius=12)
        header.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(header, text="📊  Rapports et Documents",
                     font=("Helvetica", 20, "bold"), text_color="#E2E8F0").pack(side="left", padx=20, pady=14)

        main_grid = ctk.CTkFrame(self, fg_color="transparent")
        main_grid.pack(fill="both", expand=True, padx=20, pady=10)
        main_grid.columnconfigure((0, 1), weight=1)

        # 1. Section Liste de Classe
        self._create_card(main_grid, 0, 0, "📋 Listes de Classe", "Générez la liste complète des élèves par classe.", [
            ("Générer PDF", self._export_liste_pdf),
            ("Générer Excel", self._export_liste_excel)
        ])

        # 2. Section Bulletins / Relevés
        self._create_card(main_grid, 0, 1, "📝 Relevés de Notes", "Bulletins trimestriels individuels ou par classe.", [
            ("Générer Relevés PDF", self._export_releves_pdf),
            ("Excel des Moyennes", self._export_moyennes_excel)
        ])

        # 3. Section Attestations
        self._create_card(main_grid, 1, 0, "📜 Attestations", "Certificats de scolarité pour les élèves inscrits.", [
            ("Générer Attestation", self._export_attestation)
        ])

        # 4. Section Finances
        self._create_card(main_grid, 1, 1, "💰 Rapports Financiers", "Journal des paiements et état des impayés.", [
            ("Journal Excel", self._export_finance_excel)
        ])

    def _create_card(self, master, row, col, title, desc, actions):
        card = ctk.CTkFrame(master, fg_color="#1C1F2E", corner_radius=12)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        
        ctk.CTkLabel(card, text=title, font=("Helvetica", 16, "bold"), text_color="#4DA3FF").pack(pady=(15, 5))
        ctk.CTkLabel(card, text=desc, font=("Helvetica", 11), text_color="#94A3B8", wraplength=350).pack(pady=5)
        
        btn_f = ctk.CTkFrame(card, fg_color="transparent")
        btn_f.pack(pady=15)
        for txt, cmd in actions:
            ctk.CTkButton(btn_f, text=txt, height=32, corner_radius=6, command=cmd).pack(side="left", padx=5)

    def _get_selected_classe(self):
        classes = ClasseController.get_all_light()
        if not classes: return None
        # In a real app, show a dialog. For now, pop simple list.
        # Let's use a simple popup dialog logic for class selection
        dialog = ClasseSelectionDialog(self, classes)
        self.wait_window(dialog)
        return dialog.result

    # Actions
    def _export_liste_pdf(self):
        cid = self._get_selected_classe()
        if not cid: return
        classe = ClasseController.get_by_id(cid)
        eleves = ClasseController.get_eleves(cid)
        path = generer_liste_classe(classe['nom'], eleves)
        self._open_file(path)

    def _export_liste_excel(self):
        cid = self._get_selected_classe()
        if not cid: return
        classe = ClasseController.get_by_id(cid)
        eleves = ClasseController.get_eleves(cid)
        path = exporter_liste_eleves(classe['nom'], eleves)
        self._open_file(path)

    def _export_releves_pdf(self):
        # Pick student
        eleves = EleveController.get_all()
        dialog = EleveSelectionDialog(self, eleves)
        self.wait_window(dialog)
        eid = dialog.result
        if not eid: return
        
        trimestre = 1 # Simplified
        eleve, notes = NoteController.get_releve(eid, trimestre)
        moyenne = NoteController.calcul_moyenne(eid, trimestre)
        path = generer_releve_notes(eleve, notes, trimestre, moyenne)
        self._open_file(path)

    def _export_moyennes_excel(self):
        cid = self._get_selected_classe()
        if not cid: return
        classe = ClasseController.get_by_id(cid)
        stats = NoteController.statistiques_classe(cid, 1)
        path = exporter_notes_classe(classe['nom'], stats, 1)
        self._open_file(path)

    def _export_attestation(self):
        eleves = EleveController.get_all()
        dialog = EleveSelectionDialog(self, eleves)
        self.wait_window(dialog)
        eid = dialog.result
        if not eid: return
        eleve = EleveController.get_by_id(eid)
        path = generer_attestation(eleve)
        self._open_file(path)

    def _export_finance_excel(self):
        paiements = PaiementController.get_all()
        path = exporter_paiements(paiements)
        self._open_file(path)

    def _open_file(self, path):
        if messagebox.askyesno("Succès", f"Fichier généré :\n{os.path.basename(path)}\nVoulez-vous l'ouvrir ?"):
            os.startfile(path)


class ClasseSelectionDialog(ctk.CTkToplevel):
    def __init__(self, parent, classes):
        super().__init__(parent)
        self.title("Sélectionner une classe")
        self.geometry("300x200")
        self.result = None
        self.grab_set()
        
        self.cmap = {c['nom']: c['id'] for c in classes}
        self.var = ctk.StringVar(value=classes[0]['nom'])
        ctk.CTkLabel(self, text="Choisir la classe :").pack(pady=20)
        ctk.CTkOptionMenu(self, variable=self.var, values=list(self.cmap.keys())).pack(pady=10)
        ctk.CTkButton(self, text="Valider", command=self._ok).pack(pady=10)

    def _ok(self):
        self.result = self.cmap.get(self.var.get())
        self.destroy()


class EleveSelectionDialog(ctk.CTkToplevel):
    def __init__(self, parent, eleves):
        super().__init__(parent)
        self.title("Sélectionner un élève")
        self.geometry("400x250")
        self.result = None
        self.grab_set()
        
        self.emap = {f"{e['nom']} {e['prenom']}": e['id'] for e in eleves}
        self.var = ctk.StringVar(value=list(self.emap.keys())[0] if self.emap else "")
        ctk.CTkLabel(self, text="Choisir l'élève :").pack(pady=20)
        ctk.CTkOptionMenu(self, variable=self.var, values=list(self.emap.keys())).pack(pady=10)
        ctk.CTkButton(self, text="Valider", command=self._ok).pack(pady=10)

    def _ok(self):
        self.result = self.emap.get(self.var.get())
        self.destroy()

"""
Générateur de fichiers Excel avec openpyxl.
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
import os

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "documents")
BLUE = "0F4C81"
LIGHT_BLUE = "DCF0FC"


def ensure_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def style_header(cell, bg=BLUE, fg="FFFFFF", bold=True):
    cell.font = Font(bold=bold, color=fg, size=11)
    cell.fill = PatternFill("solid", fgColor=bg)
    cell.alignment = Alignment(horizontal="center", vertical="center")
    thin = Side(style="thin")
    cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)


def style_cell(cell, bg="FFFFFF"):
    thin = Side(style="thin")
    cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)
    cell.fill = PatternFill("solid", fgColor=bg)
    cell.alignment = Alignment(vertical="center")


def exporter_liste_eleves(classe_nom: str, eleves: list) -> str:
    ensure_dir()
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Élèves"

    # Titre
    ws.merge_cells("A1:H1")
    ws["A1"] = f"LISTE DES ÉLÈVES — {classe_nom.upper()} — {datetime.now().strftime('%Y')}"
    ws["A1"].font = Font(bold=True, size=14, color=BLUE)
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[1].height = 28

    headers = ["N°", "Matricule", "Nom", "Prénom", "Date Naissance", "Sexe", "Téléphone", "Parent"]
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=2, column=col, value=h)
        style_header(cell)

    for row, e in enumerate(eleves, 3):
        bg = LIGHT_BLUE if row % 2 == 0 else "FFFFFF"
        vals = [row - 2, e.get('matricule'), e.get('nom'), e.get('prenom'),
                e.get('date_naissance'), e.get('sexe'), e.get('telephone'), e.get('nom_parent')]
        for col, v in enumerate(vals, 1):
            cell = ws.cell(row=row, column=col, value=v)
            style_cell(cell, bg)

    # Auto-width
    col_widths = [8, 18, 20, 20, 18, 8, 18, 25]
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    filename = os.path.join(OUTPUT_DIR, f"eleves_{classe_nom.replace(' ', '_')}.xlsx")
    wb.save(filename)
    return filename


def exporter_notes_classe(classe_nom: str, stats: list, trimestre: int) -> str:
    ensure_dir()
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Notes T{trimestre}"

    ws.merge_cells("A1:E1")
    ws["A1"] = f"RÉSULTATS — {classe_nom.upper()} — TRIMESTRE {trimestre}"
    ws["A1"].font = Font(bold=True, size=14, color=BLUE)
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[1].height = 28

    headers = ["N°", "Nom", "Prénom", "Moyenne", "Mention"]
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=2, column=col, value=h)
        style_header(cell)

    for row, s in enumerate(stats, 3):
        bg = LIGHT_BLUE if row % 2 == 0 else "FFFFFF"
        moy = s.get('moyenne', 0) or 0
        mention = "Excellent" if moy >= 16 else "Bien" if moy >= 14 else "Assez bien" if moy >= 12 else "Passable" if moy >= 10 else "Insuffisant"
        vals = [row - 2, s.get('nom'), s.get('prenom'), round(moy, 2), mention]
        for col, v in enumerate(vals, 1):
            cell = ws.cell(row=row, column=col, value=v)
            style_cell(cell, bg)
            if col == 4:
                if moy >= 10:
                    cell.font = Font(color="006400", bold=True)
                else:
                    cell.font = Font(color="8B0000", bold=True)

    for i, w in enumerate([8, 22, 22, 14, 18], 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    filename = os.path.join(OUTPUT_DIR, f"notes_{classe_nom.replace(' ', '_')}_T{trimestre}.xlsx")
    wb.save(filename)
    return filename


def exporter_paiements(paiements: list) -> str:
    ensure_dir()
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Paiements"

    ws.merge_cells("A1:G1")
    ws["A1"] = f"REGISTRE DES PAIEMENTS — {datetime.now().strftime('%Y')}"
    ws["A1"].font = Font(bold=True, size=14, color=BLUE)
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[1].height = 28

    headers = ["N° Reçu", "Élève", "Classe", "Type Frais", "Montant (CDF)", "Date", "Mode Paiement"]
    for col, h in enumerate(headers, 1):
        style_header(ws.cell(row=2, column=col, value=h))

    total = 0
    for row, p in enumerate(paiements, 3):
        bg = LIGHT_BLUE if row % 2 == 0 else "FFFFFF"
        montant = p.get('montant', 0)
        total += montant
        vals = [p.get('recu_numero'), p.get('eleve_nom'), p.get('classe_nom'),
                p.get('type_frais'), montant, p.get('date_paiement'), p.get('mode_paiement')]
        for col, v in enumerate(vals, 1):
            cell = ws.cell(row=row, column=col, value=v)
            style_cell(cell, bg)

    # Total
    total_row = len(paiements) + 3
    ws.merge_cells(f"A{total_row}:D{total_row}")
    ws[f"A{total_row}"] = "TOTAL"
    style_header(ws[f"A{total_row}"])
    ws[f"E{total_row}"] = total
    style_header(ws[f"E{total_row}"])

    for i, w in enumerate([18, 28, 16, 20, 16, 16, 18], 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    filename = os.path.join(OUTPUT_DIR, "registre_paiements.xlsx")
    wb.save(filename)
    return filename

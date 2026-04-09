"""
Générateur de documents PDF avec FPDF2.
Relevé de notes, reçu de paiement, attestation de scolarité, liste de classe.
"""

from fpdf import FPDF
from datetime import datetime
import os


SCHOOL_NAME = "LYCÉE EXCEL ACADÉMIE"
SCHOOL_ADDRESS = "Avenue de la Paix, Kinshasa / Tel: +243 XX XXX XXXX"
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "documents")


def ensure_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


class PDFBase(FPDF):
    """PDF avec en-tête et pied de page communs."""

    def header(self):
        self.set_fill_color(15, 76, 129)
        self.rect(0, 0, 210, 28, 'F')
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 16)
        self.set_y(6)
        self.cell(0, 8, SCHOOL_NAME, align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.cell(0, 6, SCHOOL_ADDRESS, align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(6)

    def footer(self):
        self.set_y(-14)
        self.set_draw_color(15, 76, 129)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 200, self.get_y())
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, f"Imprimé le {datetime.now().strftime('%d/%m/%Y à %H:%M')} - Page {self.page_no()}", align="C")

    def section_title(self, title: str):
        self.set_fill_color(220, 235, 252)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(15, 76, 129)
        self.cell(0, 8, f"  {title}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(2)


def generer_releve_notes(eleve: dict, notes: list, trimestre: int, moyenne_generale: float) -> str:
    """Génère un relevé de notes PDF. Retourne le chemin du fichier."""
    ensure_dir()
    pdf = PDFBase()
    pdf.add_page()

    # Titre
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(15, 76, 129)
    pdf.cell(0, 10, f"RELEVÉ DE NOTES — TRIMESTRE {trimestre}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)

    # Infos élève
    pdf.section_title("INFORMATIONS DE L'ÉLÈVE")
    pdf.set_font("Helvetica", "", 10)
    info_pairs = [
        ("Nom & Prénom", f"{eleve.get('nom', '')} {eleve.get('prenom', '')}"),
        ("Matricule", eleve.get('matricule', '')),
        ("Classe", eleve.get('classe_nom', '')),
        ("Année scolaire", datetime.now().strftime("%Y") + "-" + str(int(datetime.now().strftime("%Y")) + 1)),
    ]
    for label, val in info_pairs:
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(50, 7, f"  {label}:")
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 7, val, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Tableau des notes
    pdf.section_title("DÉTAIL DES NOTES")
    headers = ["Matière", "Coeff.", "Moyenne", "Note / 20", "Appréciation"]
    widths = [70, 20, 30, 30, 40]
    pdf.set_fill_color(15, 76, 129)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 10)
    for h, w in zip(headers, widths):
        pdf.cell(w, 8, h, border=1, fill=True, align="C")
    pdf.ln()

    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 10)
    fill = False
    for n in notes:
        note = n.get('moyenne', 0) or 0
        appr = "Excellent" if note >= 16 else "Bien" if note >= 14 else "Assez bien" if note >= 12 else "Passable" if note >= 10 else "Insuffisant"
        color = (230, 255, 230) if note >= 10 else (255, 230, 230)
        pdf.set_fill_color(*color)
        vals = [n.get('matiere', ''), str(n.get('coefficient', 1)),
                f"{note:.2f}", f"{note:.2f} / 20", appr]
        for v, w in zip(vals, widths):
            pdf.cell(w, 7, v, border=1, fill=True, align="C" if w <= 30 else "L")
        pdf.ln()
        fill = not fill

    pdf.ln(6)
    # Moyenne générale
    couleur = (0, 128, 0) if moyenne_generale >= 10 else (200, 0, 0)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(*couleur)
    decision = "ADMIS(E)" if moyenne_generale >= 10 else "AJOURNÉ(E)"
    pdf.cell(0, 10, f"  MOYENNE GÉNÉRALE : {moyenne_generale:.2f}/20  —  {decision}", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)

    # Signature
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(95, 7, "Le Titulaire de classe", align="C")
    pdf.cell(95, 7, "Le Directeur", align="C")
    pdf.ln(20)
    pdf.cell(95, 7, "_______________________", align="C")
    pdf.cell(95, 7, "_______________________", align="C")

    filename = os.path.join(OUTPUT_DIR, f"releve_{eleve.get('matricule', 'XX')}_T{trimestre}.pdf")
    pdf.output(filename)
    return filename


def generer_recu_paiement(paiement: dict) -> str:
    """Génère un reçu de paiement PDF."""
    ensure_dir()
    pdf = PDFBase()
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(15, 76, 129)
    pdf.cell(0, 10, "REÇU DE PAIEMENT", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)

    # N° reçu + date
    pdf.set_fill_color(240, 247, 255)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 9, f"  N° Reçu : {paiement.get('recu_numero', '')}    Date : {paiement.get('date_paiement', '')}", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    pdf.section_title("DOIT :")
    info_pairs = [
        ("Nom & Prénom", f"{paiement.get('nom', '')} {paiement.get('prenom', '')}"),
        ("Matricule", paiement.get('matricule', '')),
        ("Classe", paiement.get('classe_nom', '')),
    ]
    pdf.set_font("Helvetica", "", 11)
    for label, val in info_pairs:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(55, 8, f"  {label}:")
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 8, val, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(5)
    pdf.section_title("DÉTAILS DU PAIEMENT")
    pdf.set_font("Helvetica", "", 11)
    details = [
        ("Type de frais", paiement.get('type_frais', '')),
        ("Mode de paiement", paiement.get('mode_paiement', '')),
        ("Référence", paiement.get('reference', '') or '-'),
    ]
    for label, val in details:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(55, 8, f"  {label}:")
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 8, val, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(8)
    pdf.set_fill_color(15, 76, 129)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 14)
    montant = paiement.get('montant', 0)
    pdf.cell(0, 12, f"   MONTANT REÇU : {montant:,.0f} CDF", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)

    pdf.ln(15)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 7, "Signature du Caissier / Comptable", align="R")
    pdf.ln(18)
    pdf.cell(0, 7, "_______________________________", align="R")

    filename = os.path.join(OUTPUT_DIR, f"recu_{paiement.get('recu_numero', 'XX')}.pdf")
    pdf.output(filename)
    return filename


def generer_attestation(eleve: dict) -> str:
    """Génère une attestation de scolarité PDF."""
    ensure_dir()
    pdf = PDFBase()
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(15, 76, 129)
    pdf.cell(0, 12, "ATTESTATION DE SCOLARITÉ", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(15, 76, 129)
    pdf.set_line_width(1)
    pdf.line(30, pdf.get_y(), 180, pdf.get_y())
    pdf.set_text_color(0, 0, 0)
    pdf.ln(10)

    annee = f"{datetime.now().year}-{datetime.now().year + 1}"
    texte = (
        f"Le Soussigné, Directeur du {SCHOOL_NAME}, atteste que :\n\n"
        f"M./Mme  {eleve.get('nom', '').upper()} {eleve.get('prenom', '')}\n"
        f"Né(e) le : {eleve.get('date_naissance', '')}\n"
        f"Matricule : {eleve.get('matricule', '')}\n\n"
        f"est régulièrement inscrit(e) dans notre établissement en classe de "
        f"{eleve.get('classe_nom', '')} pour l'année scolaire {annee}.\n\n"
        f"En foi de quoi, la présente attestation lui est délivrée pour servir et valoir ce que de droit."
    )
    pdf.set_font("Helvetica", "", 12)
    pdf.multi_cell(0, 9, texte)

    pdf.ln(20)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, f"Fait à Kinshasa, le {datetime.now().strftime('%d %B %Y')}", align="R")
    pdf.ln(15)
    pdf.cell(0, 7, "Le Directeur", align="R")
    pdf.ln(20)
    pdf.cell(0, 7, "_______________________________", align="R")

    filename = os.path.join(OUTPUT_DIR, f"attestation_{eleve.get('matricule', 'XX')}.pdf")
    pdf.output(filename)
    return filename


def generer_liste_classe(classe_nom: str, eleves: list) -> str:
    """Génère la liste des élèves d'une classe en PDF."""
    ensure_dir()
    pdf = PDFBase(orientation="L")
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(15, 76, 129)
    pdf.cell(0, 10, f"LISTE DES ÉLÈVES — CLASSE : {classe_nom.upper()}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)

    headers = ["N°", "Matricule", "Nom", "Prénom", "Date Naissance", "Sexe", "Téléphone", "Parent / Contact"]
    widths = [12, 30, 45, 40, 30, 14, 34, 65]

    pdf.set_fill_color(15, 76, 129)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    for h, w in zip(headers, widths):
        pdf.cell(w, 8, h, border=1, fill=True, align="C")
    pdf.ln()

    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 9)
    for i, e in enumerate(eleves, 1):
        fill_color = (240, 247, 255) if i % 2 == 0 else (255, 255, 255)
        pdf.set_fill_color(*fill_color)
        vals = [
            str(i), e.get('matricule', ''), e.get('nom', ''), e.get('prenom', ''),
            e.get('date_naissance', ''), e.get('sexe', ''),
            e.get('telephone', ''), e.get('nom_parent', '')
        ]
        for v, w in zip(vals, widths):
            pdf.cell(w, 7, str(v)[:20], border=1, fill=True)
        pdf.ln()

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, f"Total : {len(eleves)} élève(s)", new_x="LMARGIN", new_y="NEXT")

    filename = os.path.join(OUTPUT_DIR, f"liste_{classe_nom.replace(' ', '_')}.pdf")
    pdf.output(filename)
    return filename

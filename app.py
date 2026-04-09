from flask import Flask, render_template, request, redirect, url_for, flash, session
import os
from database import get_connection, hash_password, initialize_database
from controllers.controllers import AuthController, EleveController, ProfesseurController, ClasseController

from translations import TRANSLATIONS

app = Flask(__name__)
app.secret_key = 'ecole_secret_key_ultra_secure'

# Initialisation de la base de données au démarrage
with app.app_context():
    initialize_database()

@app.context_processor
def inject_translate():
    lang = session.get('lang', 'fr')
    def translate(key):
        return TRANSLATIONS.get(lang, TRANSLATIONS['fr']).get(key, key)
    return dict(t=translate, current_lang=lang)

@app.route('/set_lang/<lang>')
def set_lang(lang):
    if lang in ['fr', 'en', 'sw']:
        session['lang'] = lang
    return redirect(request.referrer or url_for('index'))

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if AuthController.login(username, password):
            user = AuthController.get_user()
            session['user_id'] = user['id']
            session['user_name'] = f"{user['prenom']} {user['nom']}"
            session['user_role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            flash('Identifiant ou mot de passe incorrect', 'error')
            
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    stats = {
        'total_eleves': len(EleveController.get_all()),
        'total_profs': len(ProfesseurController.get_all()),
        'total_classes': len(ClasseController.get_all()),
    }
    return render_template('dashboard.html', stats=stats)

@app.route('/students')
def students():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    search = request.args.get('search', '')
    classe_id = request.args.get('classe_id')
    if classe_id == 'None' or classe_id == '':
        classe_id = None
        
    eleves = EleveController.get_all(search, classe_id)
    classes = ClasseController.get_all_light()
    
    return render_template('students.html', eleves=eleves, classes=classes, search=search, current_classe=classe_id)

@app.route('/students/add', methods=['POST'])
def add_student():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    data = {
        'nom': request.form.get('nom'),
        'prenom': request.form.get('prenom'),
        'date_naissance': request.form.get('date_naissance'),
        'sexe': request.form.get('sexe'),
        'classe_id': request.form.get('classe_id'),
        'telephone': request.form.get('telephone'),
        'email': request.form.get('email'),
        'adresse': request.form.get('adresse'),
        'nom_parent': request.form.get('nom_parent'),
        'telephone_parent': request.form.get('telephone_parent')
    }
    EleveController.create(data)
    flash('Élève ajouté avec succès', 'success')
    return redirect(url_for('students'))

@app.route('/students/delete/<int:id>')
def delete_student(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    EleveController.delete(id)
    flash('Élève supprimé', 'success')
    return redirect(url_for('students'))

@app.route('/teachers')
def teachers():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    search = request.args.get('search', '')
    profs = ProfesseurController.get_all(search)
    return render_template('teachers.html', profs=profs, search=search)

@app.route('/finance')
def finance():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    from controllers.controllers import PaiementController
    search = request.args.get('search', '')
    paiements = PaiementController.get_all(search=search)
    
    # Total des recettes
    total_revenue = sum(p['montant'] for p in paiements)
    
    from controllers.controllers import EleveController
    eleves = EleveController.get_all() # Pour le formulaire de paiement
    
    return render_template('finance.html', 
                           paiements=paiements, 
                           total_revenue=total_revenue, 
                           eleves=eleves, 
                           search=search)

@app.route('/finance/add', methods=['POST'])
def add_payment():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    from controllers.controllers import PaiementController
    from datetime import datetime
    
    data = {
        'eleve_id': request.form.get('eleve_id'),
        'montant': float(request.form.get('amount')),
        'type_frais': request.form.get('fee_type'),
        'mode_paiement': request.form.get('mode'),
        'date_paiement': datetime.now().strftime('%Y-%m-%d'),
        'reference': request.form.get('reference')
    }
    PaiementController.create(data)
    flash('Paiement enregistré', 'success')
    return redirect(url_for('finance'))

@app.route('/grades')
def grades():
    # ... (code précédent)
    return render_template('grades.html', **locals())

@app.route('/attendance')
def attendance():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    classe_id = request.args.get('classe_id')
    from datetime import datetime
    date_str = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    classes = ClasseController.get_all_light()
    eleves = []
    if classe_id:
        eleves = ClasseController.get_eleves(classe_id)
        
    return render_template('attendance.html', classes=classes, eleves=eleves, current_classe=classe_id, current_date=date_str)

@app.route('/attendance/save', methods=['POST'])
def save_attendance():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    classe_id = request.form.get('classe_id')
    date_str = request.form.get('date')
    
    # Récupération des données de présence du formulaire
    from controllers.controllers import PresenceController
    appel_data = []
    for key, value in request.form.items():
        if key.startswith('status_'):
            eleve_id = key.split('_')[1]
            appel_data.append({
                'eleve_id': eleve_id,
                'date': date_str,
                'statut': value,
                'motif': request.form.get(f'motif_{eleve_id}', '')
            })
            
    PresenceController.enregistrer_appel(appel_data)
    flash('Appel enregistré', 'success')
    return redirect(url_for('attendance', classe_id=classe_id, date=date_str))

@app.route('/reports')
def reports():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    classes = ClasseController.get_all_light()
    return render_template('reports.html', classes=classes)

@app.route('/reports/generate/<type>/<id>')
def generate_report(type, id):
    from flask import send_file
    import os
    
    file_path = None
    if type == 'class_pdf':
        classe = ClasseController.get_by_id(id)
        eleves = ClasseController.get_eleves(id)
        from utils.pdf_generator import generer_liste_classe
        file_path = generer_liste_classe(classe['nom'], eleves)
    elif type == 'finance_excel':
        from controllers.controllers import PaiementController
        paiements = PaiementController.get_all()
        from utils.excel_generator import exporter_paiements
        file_path = exporter_paiements(paiements)
        
    if file_path and os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    
    flash('Erreur lors de la génération du rapport', 'error')
    return redirect(url_for('reports'))

@app.route('/logout')
def logout():
    session.clear()
    AuthController.logout()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)

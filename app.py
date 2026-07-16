# Import required libraries
from flask import Flask, render_template, request, send_file, redirect, url_for, session, flash
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import json
import os
import re
from io import BytesIO
from datetime import datetime

# PDF processing libraries
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

# Report generation library
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
except ImportError:
    pass

# Initialize Flask application
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
app.secret_key = os.environ.get('SECRET_KEY', 'dev-skill-gap-analyzer-secret-key')

# User account store (JSON file, keyed by lowercase email).
# Reads/writes are best-effort: on read-only filesystems (e.g. serverless
# platforms like Vercel) accounts won't persist, but the app must not crash.
users_data_path = os.path.join(os.path.dirname(__file__), "data", "users.json")

reset_serializer = URLSafeTimedSerializer(app.secret_key)

def load_users():
    try:
        with open(users_data_path, encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_users(users):
    try:
        with open(users_data_path, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=2)
    except OSError:
        pass

def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get('user_email'):
            return redirect(url_for('login', next=request.path))
        return view_func(*args, **kwargs)
    return wrapped

# Load skills dataset
skill_data_path = os.path.join(os.path.dirname(__file__), "data", "skills.json")
with open(skill_data_path, encoding='utf-8') as f:
    skill_data = json.load(f)

# Load courses dataset
courses_data_path = os.path.join(os.path.dirname(__file__), "data", "courses.json")
with open(courses_data_path, encoding='utf-8') as f:
    courses_data = json.load(f)

# Proficiency weights
PROFICIENCY_WEIGHTS = {'beginner': 1, 'intermediate': 2, 'advanced': 3}

# Career tips
career_tips = {
    "Data Analyst": ["Build portfolio on GitHub", "Practice SQL daily", "Create dashboards", "Join Kaggle", "Network on LinkedIn"],
    "Web Developer": ["Build 5-10 projects", "Contribute to open-source", "Learn responsive design", "Stay updated", "Create portfolio"],
    "ML Engineer": ["Implement algorithms", "Work on end-to-end projects", "Join Kaggle", "Read papers", "Strong math foundation"],
    "Data Scientist": ["Master Python and R", "Develop storytelling skills", "Diverse projects", "Learn A/B testing", "Supervised and unsupervised learning"],
    "DevOps Engineer": ["Hands-on with cloud", "Automate everything", "Learn containers", "CI/CD pipelines", "Monitoring and security"],
    "Cybersecurity Analyst": ["Get certifications", "Practice on HackTheBox", "Stay updated", "Strong networking skills", "Join CTF competitions"],
    "Mobile App Developer": ["Publish 2-3 apps", "Focus on UX", "Learn native and cross-platform", "Architecture patterns", "Follow platform guidelines"]
}

# Career recommendations
career_recommendations = {
    "Data Analyst": {"high": ["Data Analyst", "Business Analyst", "Data Consultant"], "medium": ["Junior Data Analyst", "Data Analyst Intern", "BI Analyst"], "low": ["Data Entry Analyst", "Junior Business Analyst", "Trainee"]},
    "Web Developer": {"high": ["Full Stack Developer", "Frontend Developer", "Backend Developer"], "medium": ["Junior Web Developer", "Frontend Intern", "Trainee"], "low": ["HTML/CSS Developer", "Junior Frontend", "Intern"]},
    "ML Engineer": {"high": ["ML Engineer", "AI Engineer", "ML Research Engineer"], "medium": ["Junior ML Engineer", "ML Intern", "AI Research Assistant"], "low": ["Data Science Intern", "ML Trainee", "Junior Data Scientist"]},
    "Data Scientist": {"high": ["Data Scientist", "Senior Data Analyst", "ML Data Scientist"], "medium": ["Junior Data Scientist", "Data Science Intern", "Associate"], "low": ["Data Analyst", "Junior Data Analyst", "Trainee"]},
    "DevOps Engineer": {"high": ["DevOps Engineer", "SRE", "Cloud Engineer"], "medium": ["Junior DevOps", "DevOps Intern", "Cloud Support"], "low": ["System Admin", "IT Operations Intern", "Junior System Engineer"]},
    "Cybersecurity Analyst": {"high": ["Cybersecurity Analyst", "Security Engineer", "Penetration Tester"], "medium": ["Junior Security Analyst", "Security Intern", "SOC Analyst"], "low": ["IT Security Intern", "Junior SOC Analyst", "Trainee"]},
    "Mobile App Developer": {"high": ["Mobile App Developer", "iOS Developer", "Android Developer"], "medium": ["Junior Mobile Developer", "Mobile Intern", "Associate"], "low": ["Mobile Trainee", "Junior App Developer", "Intern"]}
}

def extract_text_from_pdf(pdf_file):
    """Extract text from PDF"""
    if not PyPDF2:
        return None, "PyPDF2 not installed"
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text, None
    except Exception as e:
        return None, f"Error: {str(e)}"

def detect_skills_from_text(text, job_role):
    """Detect skills from resume text"""
    if not text or job_role not in skill_data:
        return []
    detected_skills = []
    text_lower = text.lower()
    required_skills = skill_data[job_role]["skills"]
    for skill in required_skills:
        if skill.lower() in text_lower:
            detected_skills.append(skill)
    return detected_skills

def parse_skills_with_proficiency(skills_input):
    """Parse skills with proficiency levels"""
    skills_dict = {}
    if not skills_input:
        return skills_dict
    skills_list = [s.strip() for s in skills_input.split(',') if s.strip()]
    for skill_entry in skills_list:
        if '-' in skill_entry:
            parts = skill_entry.split('-')
            skill_name = parts[0].strip()
            proficiency = parts[1].strip().lower()
            weight = PROFICIENCY_WEIGHTS.get(proficiency, 2)
            skills_dict[skill_name.lower()] = {'name': skill_name, 'weight': weight, 'level': proficiency.capitalize()}
        else:
            skill_name = skill_entry.strip()
            skills_dict[skill_name.lower()] = {'name': skill_name, 'weight': 2, 'level': 'Intermediate'}
    return skills_dict

def calculate_weighted_match(student_skills_dict, required_skills):
    """Calculate weighted match percentage"""
    if not required_skills:
        return 0, [], []
    total_possible_weight = len(required_skills) * 3
    total_student_weight = 0
    matched_skills = []
    missing_skills = []
    for required_skill in required_skills:
        required_skill_lower = required_skill.lower()
        if required_skill_lower in student_skills_dict:
            skill_info = student_skills_dict[required_skill_lower]
            total_student_weight += skill_info['weight']
            matched_skills.append({'name': required_skill, 'level': skill_info['level']})
        else:
            missing_skills.append(required_skill)
    match_percentage = round((total_student_weight / total_possible_weight) * 100) if total_possible_weight > 0 else 0
    return match_percentage, matched_skills, missing_skills

def get_readiness_badge(match_percentage):
    """Get job readiness badge"""
    if match_percentage >= 81:
        return {"emoji": "🔥", "text": "Industry Ready", "color": "#ff6b6b", "class": "industry-ready"}
    elif match_percentage >= 61:
        return {"emoji": "🥇", "text": "Job Ready", "color": "#ffd93d", "class": "job-ready"}
    elif match_percentage >= 41:
        return {"emoji": "🥈", "text": "Intermediate", "color": "#c0c0c0", "class": "intermediate"}
    else:
        return {"emoji": "🥉", "text": "Beginner", "color": "#cd7f32", "class": "beginner"}

def get_career_opportunities(job_role, match_percentage):
    """Get career opportunities"""
    if job_role not in career_recommendations:
        return []
    recommendations = career_recommendations[job_role]
    if match_percentage >= 61:
        return recommendations["high"]
    elif match_percentage >= 41:
        return recommendations["medium"]
    else:
        return recommendations["low"]

def generate_pdf_report(data):
    """Generate PDF report"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, textColor=colors.HexColor('#667eea'), spaceAfter=30, alignment=TA_CENTER)
    
    elements.append(Paragraph("AI Skill Gap Analysis Report", title_style))
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y')}", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph(f"Job Role: {data['job']}", styles['Heading2']))
    elements.append(Paragraph(f"Match Score: {data['match_percentage']}%", styles['Heading2']))
    badge = data.get('badge', {})
    elements.append(Paragraph(f"Readiness: {badge.get('text', 'N/A')}", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    if data.get('matched'):
        elements.append(Paragraph("Matched Skills:", styles['Heading2']))
        for skill in data['matched']:
            if isinstance(skill, dict):
                elements.append(Paragraph(f"• {skill['name']} - {skill['level']}", styles['Normal']))
            else:
                elements.append(Paragraph(f"• {skill}", styles['Normal']))
        elements.append(Spacer(1, 0.2*inch))
    
    if data.get('missing'):
        elements.append(Paragraph("Skills to Learn:", styles['Heading2']))
        for skill in data['missing']:
            elements.append(Paragraph(f"• {skill}", styles['Normal']))
        elements.append(Spacer(1, 0.2*inch))
    
    if data.get('opportunities'):
        elements.append(Paragraph("Career Opportunities:", styles['Heading2']))
        for opp in data['opportunities']:
            elements.append(Paragraph(f"• {opp}", styles['Normal']))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer

@app.route("/", methods=["GET", "POST"])
@login_required
def index():
    matched_skills = []
    missing_skills = []
    recommended_courses = []
    job = ""
    match_percentage = 0
    tips = []
    badge = None
    opportunities = []
    detected_skills = []
    resume_uploaded = False
    
    if request.method == "POST":
        job = request.form.get("job", "")
        skills_input = request.form.get("skills", "")
        
        if 'resume' in request.files:
            resume_file = request.files['resume']
            if resume_file and resume_file.filename.endswith('.pdf'):
                resume_uploaded = True
                resume_text, error = extract_text_from_pdf(resume_file)
                if resume_text and not error:
                    detected_skills = detect_skills_from_text(resume_text, job)
        
        if job and (skills_input or detected_skills):
            student_skills_dict = parse_skills_with_proficiency(skills_input)
            
            for detected_skill in detected_skills:
                detected_skill_lower = detected_skill.lower()
                if detected_skill_lower not in student_skills_dict:
                    student_skills_dict[detected_skill_lower] = {'name': detected_skill, 'weight': 2, 'level': 'Detected from Resume'}
            
            if job in skill_data:
                required_skills = skill_data[job]["skills"]
                match_percentage, matched_skills, missing_skills = calculate_weighted_match(student_skills_dict, required_skills)
                badge = get_readiness_badge(match_percentage)
                opportunities = get_career_opportunities(job, match_percentage)
                
                for skill in missing_skills:
                    if skill in courses_data:
                        for course in courses_data[skill][:2]:
                            course_info = course.copy()
                            course_info['skill'] = skill
                            recommended_courses.append(course_info)
                
                if job in career_tips:
                    tips = career_tips[job]
    
    return render_template("index.html", matched=matched_skills, missing=missing_skills, courses=recommended_courses, job=job, match_percentage=match_percentage, tips=tips, jobs=list(skill_data.keys()), courses_data=skill_data.get(job, {}).get("roadmap", {}) if job in skill_data else {}, badge=badge, opportunities=opportunities, detected_skills=detected_skills, resume_uploaded=resume_uploaded, user_name=session.get('user_name'), user_email=session.get('user_email'))

@app.route("/download-report", methods=["POST"])
@login_required
def download_report():
    data = {
        'job': request.form.get('job', ''),
        'match_percentage': int(request.form.get('match_percentage', 0)),
        'matched': json.loads(request.form.get('matched', '[]')),
        'missing': json.loads(request.form.get('missing', '[]')),
        'opportunities': json.loads(request.form.get('opportunities', '[]')),
        'tips': json.loads(request.form.get('tips', '[]')),
        'badge': json.loads(request.form.get('badge', '{}'))
    }
    pdf_buffer = generate_pdf_report(data)
    return send_file(pdf_buffer, as_attachment=True, download_name=f"Skill_Gap_Report_{data['job'].replace(' ', '_')}.pdf", mimetype='application/pdf')

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if session.get('user_email'):
        return redirect(url_for('index'))
    if request.method == "POST":
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        error = None
        if not name or not email or not password:
            error = "Please fill in every field."
        elif not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
            error = "That email address doesn't look right."
        elif len(password) < 6:
            error = "Password needs at least 6 characters."
        elif password != confirm:
            error = "Passwords don't match."
        else:
            users = load_users()
            if email in users:
                error = "An account with that email already exists."
            else:
                users[email] = {
                    "name": name,
                    "email": email,
                    "password_hash": generate_password_hash(password),
                    "created_at": datetime.now().isoformat()
                }
                save_users(users)
                session['user_email'] = email
                session['user_name'] = name
                return redirect(url_for('index'))

        flash(error, 'error')
        return render_template("signup.html", name=name, email=email)

    return render_template("signup.html", name='', email='')

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get('user_email'):
        return redirect(url_for('index'))
    if request.method == "POST":
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        users = load_users()
        user = users.get(email)

        if user and check_password_hash(user['password_hash'], password):
            session['user_email'] = email
            session['user_name'] = user['name']
            next_path = request.args.get('next')
            return redirect(next_path if next_path else url_for('index'))

        flash("Email or password is incorrect.", 'error')
        return render_template("login.html", email=email)

    return render_template("login.html", email='')

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get('email', '').strip().lower()
        users = load_users()
        reset_link = None

        if email in users:
            token = reset_serializer.dumps(email, salt='password-reset')
            reset_link = url_for('reset_password', token=token, _external=False)
        else:
            flash("No account found with that email.", 'error')
            return render_template("forgot_password.html", email=email)

        return render_template("forgot_password.html", email=email, reset_link=reset_link)

    return render_template("forgot_password.html", email='')

@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    token = request.args.get('token', '') if request.method == "GET" else request.form.get('token', '')
    try:
        email = reset_serializer.loads(token, salt='password-reset', max_age=1800)
    except (BadSignature, SignatureExpired):
        flash("That reset link is invalid or has expired. Please request a new one.", 'error')
        return redirect(url_for('forgot_password'))

    if request.method == "POST":
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        if len(password) < 6:
            flash("Password needs at least 6 characters.", 'error')
            return render_template("reset_password.html", token=token)
        if password != confirm:
            flash("Passwords don't match.", 'error')
            return render_template("reset_password.html", token=token)

        users = load_users()
        if email not in users:
            flash("Account no longer exists.", 'error')
            return redirect(url_for('signup'))

        users[email]['password_hash'] = generate_password_hash(password)
        save_users(users)
        flash("Password updated! Please log in.", 'success')
        return redirect(url_for('login'))

    return render_template("reset_password.html", token=token)

if __name__ == "__main__":
    app.run(debug=True)

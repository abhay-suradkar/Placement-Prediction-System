"""
Placement Prediction System - Backend Server
Run: python -m backend.main
"""
import sys, os, json, pickle, hashlib, hmac, base64, time, sqlite3, traceback
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from http.server import HTTPServer, BaseHTTPRequestHandler
from database.db import get_connection, hash_password, init_db

# ── LOAD ML MODEL ─────────────────────────────────────────────────────────────
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ml')

def do_train():
    print("[ML] Training model from scratch on your machine...")
    import pandas as pd
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split

    np.random.seed(42)
    rows = []
    for _ in range(2000):
        cgpa=np.random.uniform(5,10); tenth=np.random.uniform(50,100)
        twelfth=np.random.uniform(50,100); comm=np.random.randint(1,11)
        tech=np.random.randint(1,11); intern_=np.random.randint(0,4)
        proj=np.random.randint(0,11); certs=np.random.randint(0,6)
        apt=np.random.uniform(30,100)
        score=((cgpa-5)*.3+(tenth-50)*.005+(twelfth-50)*.005
               +comm*.08+tech*.1+intern_*.15+proj*.05+certs*.07+(apt-30)*.006)
        placed=1 if score+np.random.normal(0,.3)>1.8 else 0
        rows.append([cgpa,tenth,twelfth,comm,tech,intern_,proj,certs,apt,placed])

    cols=['cgpa','tenth_percentage','twelfth_percentage','communication_skills',
          'technical_skills','internship_experience','projects_count',
          'certifications','aptitude_score','placed']
    df=pd.DataFrame(rows,columns=cols)
    X,y=df.drop('placed',axis=1),df['placed']
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42)
    scaler=StandardScaler(); model=RandomForestClassifier(n_estimators=200,max_depth=10,random_state=42)
    model.fit(scaler.fit_transform(Xtr),ytr)
    acc=model.score(scaler.transform(Xte),yte)
    print(f"[ML] Training complete — accuracy: {acc*100:.2f}%")
    os.makedirs(MODEL_DIR,exist_ok=True)
    with open(os.path.join(MODEL_DIR,'model.pkl'),'wb') as f: pickle.dump(model,f)
    with open(os.path.join(MODEL_DIR,'scaler.pkl'),'wb') as f: pickle.dump(scaler,f)
    print("[ML] Model saved.")
    return model, scaler

def load_model():
    mp=os.path.join(MODEL_DIR,'model.pkl')
    sp=os.path.join(MODEL_DIR,'scaler.pkl')
    if not os.path.exists(mp) or not os.path.exists(sp):
        print("[ML] pkl files not found — training now...")
        return do_train()
    try:
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            with open(mp,'rb') as f: model=pickle.load(f)
            with open(sp,'rb') as f: scaler=pickle.load(f)
        print("[ML] Model loaded from disk OK.")
        return model, scaler
    except Exception as e:
        print(f"[ML] Version mismatch ({e}) — retraining...")
        return do_train()

print("[SERVER] Loading ML model...")
MODEL, SCALER = load_model()
print("[SERVER] ML model ready.")

# ── JWT ────────────────────────────────────────────────────────────────────────
SECRET  = "pps-secret-2024"
EXPIRY  = 86400

def make_token(data: dict) -> str:
    payload = {**data, 'exp': int(time.time()) + EXPIRY}
    h = base64.b64encode(json.dumps({"typ":"JWT"}).encode()).decode()
    b = base64.b64encode(json.dumps(payload).encode()).decode()
    s = hmac.new(SECRET.encode(), f"{h}.{b}".encode(), hashlib.sha256).hexdigest()
    return f"{h}.{b}.{s}"

def read_token(token: str):
    try:
        h, b, s = token.split('.')
        exp_sig = hmac.new(SECRET.encode(), f"{h}.{b}".encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(s, exp_sig): return None
        p = json.loads(base64.b64decode(b + '=='))
        if p.get('exp',0) < time.time(): return None
        return p
    except:
        return None

# ── PREDICT ────────────────────────────────────────────────────────────────────
FEAT = ['cgpa','tenth_percentage','twelfth_percentage','communication_skills',
        'technical_skills','internship_experience','projects_count',
        'certifications','aptitude_score']

def run_predict(feat: dict):
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        X = np.array([[feat[k] for k in FEAT]])
        Xs = SCALER.transform(X)
        placed = int(MODEL.predict(Xs)[0])
        prob   = float(MODEL.predict_proba(Xs)[0][1])
    return placed, prob

# ── HTTP HANDLER ───────────────────────────────────────────────────────────────
class H(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        # Only log errors, not every request
        if '40' in str(args) or '50' in str(args):
            print(f"[{args[1]}] {self.path}")

    # CORS headers on every response
    def cors(self):
        self.send_header('Access-Control-Allow-Origin',  '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Max-Age',       '86400')

    # OPTIONS preflight
    def do_OPTIONS(self):
        self.send_response(204)
        self.cors()
        self.end_headers()

    # Send JSON response
    def ok(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type',   'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.cors()
        self.end_headers()
        self.wfile.write(body)

    def err(self, msg, code=400):
        self.ok({"error": msg}, code)

    # Read request body as JSON
    def body(self):
        n = int(self.headers.get('Content-Length', 0))
        if n == 0: return {}
        raw = self.rfile.read(n)
        try:    return json.loads(raw)
        except: return {}

    # Get authenticated user from Bearer token
    def auth_user(self, role=None):
        hdr = self.headers.get('Authorization','')
        if not hdr.startswith('Bearer '):
            return None
        user = read_token(hdr[7:])
        if user is None:
            return None
        if role and user.get('role') != role:
            return None
        return user

    # ── GET ──────────────────────────────────────────────────────────────────
    def do_GET(self):
        p = self.path.split('?')[0]
        try:
            self._get(p)
        except Exception as e:
            print(f"[ERROR] GET {p}: {traceback.format_exc()}")
            self.err(str(e), 500)

    def _get(self, p):
        # Health check - no auth needed
        if p == '/health':
            return self.ok({"status":"ok","model":"RandomForest","version":"2.0"})

        if p == '/api/student/profile':
            u = self.auth_user('student')
            if not u: return self.err("Unauthorized", 401)
            conn = get_connection()
            row  = conn.execute('SELECT id,name,email,created_at FROM users WHERE id=?',(u['id'],)).fetchone()
            conn.close()
            if not row: return self.err("User not found", 404)
            return self.ok(dict(row))

        if p == '/api/student/predictions':
            u = self.auth_user('student')
            if not u: return self.err("Unauthorized", 401)
            conn = get_connection()
            rows = conn.execute(
                'SELECT * FROM predictions WHERE user_id=? ORDER BY created_at DESC',
                (u['id'],)).fetchall()
            conn.close()
            return self.ok([dict(r) for r in rows])

        if p == '/api/admin/students':
            u = self.auth_user('admin')
            if not u: return self.err("Unauthorized", 401)
            conn = get_connection()
            rows = conn.execute('''
                SELECT u.id, u.name, u.email, u.created_at,
                       COUNT(p.id)        AS prediction_count,
                       MAX(p.probability) AS best_probability,
                       MAX(p.placed)      AS ever_placed
                FROM users u
                LEFT JOIN predictions p ON u.id = p.user_id
                GROUP BY u.id ORDER BY u.created_at DESC
            ''').fetchall()
            conn.close()
            return self.ok([dict(r) for r in rows])

        if p == '/api/admin/predictions':
            u = self.auth_user('admin')
            if not u: return self.err("Unauthorized", 401)
            conn = get_connection()
            rows = conn.execute('''
                SELECT p.*, u.name, u.email FROM predictions p
                JOIN users u ON p.user_id = u.id
                ORDER BY p.created_at DESC LIMIT 200
            ''').fetchall()
            conn.close()
            return self.ok([dict(r) for r in rows])

        if p == '/api/admin/stats':
            u = self.auth_user('admin')
            if not u: return self.err("Unauthorized", 401)
            conn    = get_connection()
            total   = conn.execute('SELECT COUNT(*) AS c FROM users').fetchone()['c']
            preds   = conn.execute('SELECT COUNT(*) AS c FROM predictions').fetchone()['c']
            placed  = conn.execute('SELECT COUNT(DISTINCT user_id) AS c FROM predictions WHERE placed=1').fetchone()['c']
            avg     = conn.execute('SELECT AVG(probability) AS a FROM predictions').fetchone()['a'] or 0
            conn.close()
            return self.ok({"total_students":total,"total_predictions":preds,
                            "placed_students":placed,"avg_probability":round(avg*100,1)})

        # Unknown route
        return self.err("Not found", 404)

    # ── POST ─────────────────────────────────────────────────────────────────
    def do_POST(self):
        p = self.path
        try:
            self._post(p)
        except Exception as e:
            print(f"[ERROR] POST {p}: {traceback.format_exc()}")
            self.err(str(e), 500)

    def _post(self, p):
        data = self.body()

        # ── REGISTER ──────────────────────────────────────
        if p == '/api/auth/register':
            name     = str(data.get('name','')).strip()
            email    = str(data.get('email','')).strip().lower()
            password = str(data.get('password',''))
            if not name:     return self.err("Name is required")
            if not email:    return self.err("Email is required")
            if not password: return self.err("Password is required")
            if len(password) < 6: return self.err("Password must be at least 6 characters")

            conn = get_connection()
            try:
                conn.execute(
                    'INSERT INTO users (name,email,password) VALUES (?,?,?)',
                    (name, email, hash_password(password)))
                conn.commit()
                uid   = conn.execute('SELECT id FROM users WHERE email=?',(email,)).fetchone()['id']
                token = make_token({"id":uid,"email":email,"name":name,"role":"student"})
                print(f"[REGISTER] New student: {name} ({email})")
                return self.ok({"token":token,"name":name,"email":email,"role":"student"})
            except sqlite3.IntegrityError:
                return self.err("This email is already registered. Please login instead.", 409)
            finally:
                conn.close()

        # ── LOGIN ─────────────────────────────────────────
        if p == '/api/auth/login':
            email    = str(data.get('email','')).strip().lower()
            password = str(data.get('password',''))
            if not email or not password:
                return self.err("Email and password are required")
            conn = get_connection()
            user = conn.execute(
                'SELECT * FROM users WHERE email=? AND password=?',
                (email, hash_password(password))).fetchone()
            conn.close()
            if not user:
                return self.err("Invalid email or password. Please try again.", 401)
            token = make_token({"id":user['id'],"email":email,"name":user['name'],"role":"student"})
            print(f"[LOGIN] Student: {user['name']} ({email})")
            return self.ok({"token":token,"name":user['name'],"email":email,"role":"student"})

        # ── ADMIN LOGIN ───────────────────────────────────
        if p == '/api/auth/admin/login':
            username = str(data.get('username',''))
            password = str(data.get('password',''))
            if not username or not password:
                return self.err("Username and password are required")
            conn  = get_connection()
            admin = conn.execute(
                'SELECT * FROM admin WHERE username=? AND password=?',
                (username, hash_password(password))).fetchone()
            conn.close()
            if not admin:
                return self.err("Invalid admin credentials.", 401)
            token = make_token({"id":admin['id'],"username":username,"role":"admin"})
            print(f"[ADMIN LOGIN] {username}")
            return self.ok({"token":token,"username":username,"role":"admin"})

        # ── PREDICT ───────────────────────────────────────
        if p == '/api/predict':
            u = self.auth_user('student')
            if not u:
                return self.err("You must be logged in to make a prediction.", 401)

            # Validate and parse inputs
            required = ['cgpa','tenth_percentage','twelfth_percentage',
                        'communication_skills','technical_skills',
                        'internship_experience','projects_count',
                        'certifications','aptitude_score']
            for key in required:
                if key not in data:
                    return self.err(f"Missing field: {key}")

            try:
                feat = {
                    'cgpa':                  float(data['cgpa']),
                    'tenth_percentage':      float(data['tenth_percentage']),
                    'twelfth_percentage':    float(data['twelfth_percentage']),
                    'communication_skills':  int(data['communication_skills']),
                    'technical_skills':      int(data['technical_skills']),
                    'internship_experience': int(data['internship_experience']),
                    'projects_count':        int(data['projects_count']),
                    'certifications':        int(data['certifications']),
                    'aptitude_score':        float(data['aptitude_score']),
                }
            except (ValueError, TypeError) as e:
                return self.err(f"Invalid value: {e}")

            # Run ML model
            placed, prob = run_predict(feat)

            # Save to database
            conn = get_connection()
            conn.execute('''
                INSERT INTO predictions
                  (user_id,cgpa,tenth_percentage,twelfth_percentage,
                   communication_skills,technical_skills,internship_experience,
                   projects_count,certifications,aptitude_score,placed,probability)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''',
                (u['id'], feat['cgpa'], feat['tenth_percentage'], feat['twelfth_percentage'],
                 feat['communication_skills'], feat['technical_skills'], feat['internship_experience'],
                 feat['projects_count'], feat['certifications'], feat['aptitude_score'],
                 placed, prob))
            conn.commit()
            conn.close()

            # Generate tips
            tips = []
            if feat['cgpa']                  <  7.0: tips.append("Improve your CGPA — aim for 7.5 or above")
            if feat['technical_skills']      <  7:   tips.append("Strengthen technical skills through coding practice and projects")
            if feat['communication_skills']  <  7:   tips.append("Work on communication skills — try group discussions and presentations")
            if feat['internship_experience'] == 0:   tips.append("Try to secure at least one internship before placement season")
            if feat['projects_count']        <  3:   tips.append("Build more projects — aim for at least 3-5 good projects")
            if feat['aptitude_score']        < 60:   tips.append("Practice aptitude tests daily — target 70%+ score")
            if feat['certifications']        == 0:   tips.append("Earn at least 1-2 relevant certifications to stand out")
            if not tips:
                tips.append("Excellent profile! You have a strong chance of placement. Keep it up!")

            prob_pct = round(prob * 100, 2)
            print(f"[PREDICT] User {u['id']} ({u['name']}) → {prob_pct}% ({'Placed' if placed else 'Not Placed'})")

            return self.ok({
                "placed":      bool(placed),
                "probability": prob_pct,
                "status":      "Placed" if placed else "Not Placed",
                "analysis":    tips
            })

        return self.err("Endpoint not found", 404)


# ── START SERVER ──────────────────────────────────────────────────────────────
def start(port=8000):
    init_db()
    srv = HTTPServer(('0.0.0.0', port), H)
    print("=" * 58)
    print("   Placement Prediction System  —  API Server v2.0")
    print("=" * 58)
    print(f"   URL     : http://localhost:{port}")
    print(f"   Health  : http://localhost:{port}/health")
    print(f"   Admin   : admin / admin123")
    print(f"   Frontend: open frontend/index.html in browser")
    print("=" * 58)
    print("   Press Ctrl+C to stop\n")
    srv.serve_forever()

if __name__ == "__main__":
    start()

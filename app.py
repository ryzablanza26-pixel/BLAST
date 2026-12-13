import streamlit as st
import sqlite3, hashlib, secrets, csv, io, random, math
from datetime import datetime, date
from fractions import Fraction

st.set_page_config(page_title="BLAST | Mathematics Learning", page_icon="📘", layout="wide")

DB_PATH = "blast_learning.db"
TEACHER_DEFAULT_PASSWORD = "BLASTTeacher2026!"  # Change this before deployment.

MODULES = {
"Whole Numbers": {
"icon":"🔢", "color":"#2563eb",
"topics":["Understanding whole numbers","Place value","Comparing and ordering","Addition","Subtraction","Multiplication","Division","Order of operations"],
"intro":"Whole numbers are 0 and the counting numbers. We use them to count objects, describe quantities, and solve everyday problems.",
"objectives":["Identify whole numbers and their place values.","Compare and order whole numbers.","Perform the four fundamental operations.","Apply the order of operations correctly."],
"discussion":"A digit's value depends on its position. In 4,582, the 4 represents 4 thousands, the 5 represents 5 hundreds, the 8 represents 8 tens, and the 2 represents 2 ones. Addition combines quantities; subtraction finds the difference; multiplication represents equal groups; and division shares or groups equally.",
"examples":[("Addition","2,458 + 1,326","2,458 + 1,326 = 3,784","Add from right to left, regrouping when a place-value total is 10 or more."),("Subtraction","5,000 − 2,746","5,000 − 2,746 = 2,254","Regroup across zeroes when needed, then subtract each place value."),("Multiplication","236 × 4","236 × 4 = 944","Multiply each digit by 4, regrouping when necessary."),("Division","936 ÷ 6","936 ÷ 6 = 156","Divide, multiply, subtract, and bring down each digit.")],
"rules":["Addition is commutative: a + b = b + a.","Multiplication is commutative: a × b = b × a.","Division by zero is undefined.","For expressions with grouping symbols, evaluate parentheses first, then exponents, multiplication/division, and addition/subtraction from left to right."]
},
"Fractions": {
"icon":"🍕","color":"#7c3aed",
"topics":["Understanding fractions","Numerator and denominator","Proper, improper, and mixed numbers","Equivalent fractions","Simplifying fractions","GCF and LCD","Addition and subtraction","Multiplication and division","Fraction word problems"],
"intro":"A fraction represents equal parts of a whole or a group. The numerator tells how many parts are selected, while the denominator tells how many equal parts make the whole.",
"objectives":["Identify numerator and denominator.","Represent and compare fractions.","Find equivalent and simplest forms.","Perform the four operations with fractions."],
"discussion":"For a fraction a/b, b cannot be zero. Equivalent fractions name the same amount. To add or subtract fractions, use a common denominator. To multiply, multiply numerators and denominators. To divide, multiply by the reciprocal of the second fraction, then simplify.",
"examples":[("Equivalent fractions","1/2 = ?/6","1/2 = 3/6","Multiply the numerator and denominator by the same nonzero number."),("Addition","1/4 + 2/4","3/4","When denominators are equal, add the numerators and keep the denominator."),("Unlike denominators","1/3 + 1/6","2/6 + 1/6 = 3/6 = 1/2","Find the LCD, rewrite each fraction, add, and simplify."),("Multiplication","2/3 × 3/5","6/15 = 2/5","Multiply across, then simplify."),("Division","3/4 ÷ 2/5","3/4 × 5/2 = 15/8 = 1 7/8","Keep the first fraction, change division to multiplication, and flip the second fraction.")],
"rules":["The denominator must never be zero.","To make an equivalent fraction, multiply or divide the numerator and denominator by the same nonzero number.","Use a common denominator for addition and subtraction.","Divide fractions by multiplying by the reciprocal of the divisor."]
},
"Decimals": {
"icon":"💧","color":"#0891b2",
"topics":["Understanding decimals","Decimal place value","Comparing and ordering decimals","Addition and subtraction","Multiplication and division","Fraction-decimal conversion","Real-life decimal problems"],
"intro":"Decimals represent parts of a whole using place values based on tenths, hundredths, thousandths, and so on.",
"objectives":["Read and write decimals.","Identify decimal place values.","Compare and order decimals.","Compute decimal operations and apply them in real-life contexts."],
"discussion":"The first digit to the right of the decimal point is tenths, the second is hundredths, and the third is thousandths. When adding or subtracting, align decimal points. When multiplying, multiply as whole numbers and place the decimal using the total number of decimal places. Division may be simplified by shifting the decimal point equally in both numbers.",
"examples":[("Addition","12.45 + 3.7","12.45 + 3.70 = 16.15","Align decimal points by adding a zero when needed."),("Subtraction","8.2 − 3.56","8.20 − 3.56 = 4.64","Align decimal points, then subtract."),("Multiplication","2.4 × 1.5","24 × 15 = 360; 3 decimal places total, so 3.60 = 3.6","Count the decimal places in both factors."),("Division","7.2 ÷ 0.6","72 ÷ 6 = 12","Move the decimal point one place in both numbers to make the divisor whole.")],
"rules":["Align decimal points when adding or subtracting.","A zero at the end of a decimal does not change its value.","To multiply decimals, count the decimal places in both factors.","To divide by a decimal, move the decimal point in both numbers the same number of places."]
},
"Integers": {
"icon":"🌡️","color":"#dc6b20",
"topics":["Positive and negative integers","Number line representation","Comparing and ordering integers","Addition and subtraction","Multiplication and division","Rules of signs","Integer word problems"],
"intro":"Integers are positive whole numbers, negative whole numbers, and zero. They can represent situations such as temperature above or below zero, gains and losses, and elevation.",
"objectives":["Identify positive and negative integers.","Locate integers on a number line.","Compare and order integers.","Perform integer operations using sign rules."],
"discussion":"On a number line, numbers increase as you move right and decrease as you move left. For addition with the same signs, add absolute values and keep the sign. For different signs, subtract absolute values and keep the sign of the number with the greater absolute value. Subtracting an integer means adding its opposite. For multiplication and division, like signs give a positive result and unlike signs give a negative result.",
"examples":[("Same signs","−5 + (−3)","−8","Add absolute values and keep the negative sign."),("Different signs","−9 + 4","−5","Subtract 4 from 9 and keep the sign of −9."),("Subtraction","6 − (−2)","6 + 2 = 8","Change subtraction to addition of the opposite."),("Multiplication","(−4)(3)","−12","Unlike signs produce a negative product."),("Division","(−24) ÷ (−6)","4","Like signs produce a positive quotient.")],
"rules":["Same signs when adding: add absolute values and keep the common sign.","Different signs when adding: subtract absolute values and keep the sign of the number with the greater absolute value.","Subtracting a number is adding its opposite.","Like signs when multiplying or dividing give a positive result; unlike signs give a negative result."]
},
"Percentages": {
"icon":"📊","color":"#0f766e",
"topics":["Understanding percentages","Converting fractions, decimals, and percentages","Finding the percentage of a number","Finding the whole","Finding the rate","Real-life applications"],
"intro":"Percent means 'per hundred.' A percentage describes a part of a whole in hundredths and is useful for discounts, grades, surveys, and comparisons.",
"objectives":["Explain percent as a rate per hundred.","Convert among fractions, decimals, and percentages.","Find a percentage of a quantity.","Solve practical percentage problems."],
"discussion":"To change a percent to a decimal, divide by 100. To change a decimal to a percent, multiply by 100 and add the percent sign. To find p% of a number N, compute (p/100) × N. A discount is the amount reduced from the original price; the sale price is original price minus discount.",
"examples":[("Percent to decimal","35%","35 ÷ 100 = 0.35","Move the decimal point two places left."),("Find a percent","20% of 450","0.20 × 450 = 90","Convert the percent to a decimal, then multiply."),("Find the whole","30 is 15% of what number?","30 ÷ 0.15 = 200","Divide the part by the rate expressed as a decimal."),("Discount","₱800 with 10% discount","Discount = ₱80; sale price = ₱720","Find 10% of ₱800, then subtract it from the original price.")],
"rules":["Percent means per hundred.","Percent to decimal: divide by 100.","Decimal to percent: multiply by 100.","Part = rate × whole; whole = part ÷ rate; rate = part ÷ whole."]
},
"Logical Reasoning and Problem-Solving": {
"icon":"🧠","color":"#4f46e5",
"topics":["Identify mathematical information","Understand word problems","Choose the correct operation","Analyze patterns","Use problem-solving strategies","Solve real-life situations"],
"intro":"Logical reasoning helps learners understand a situation, recognize patterns, choose useful operations, and explain why a solution makes sense.",
"objectives":["Identify given and required information.","Select an appropriate operation or strategy.","Recognize and extend patterns.","Explain and check a solution."],
"discussion":"A useful process is: understand the problem, identify the given information and what is asked, choose a strategy, solve carefully, and check whether the answer is reasonable. Look for clue words, but always consider the meaning of the situation instead of relying on a keyword alone.",
"examples":[("Equal groups","Four packs contain 6 pencils each. How many pencils?","4 × 6 = 24 pencils","There are 4 equal groups of 6, so multiplication is appropriate."),("Comparison","Mia has 18 stickers, 7 more than Ben. How many does Ben have?","18 − 7 = 11 stickers","Mia has more, so subtract the difference from Mia's amount."),("Pattern","3, 6, 9, 12, __","15","The pattern increases by 3 each time."),("Two steps","A notebook costs ₱25. How much do 3 notebooks and a ₱10 pen cost?","3 × 25 + 10 = ₱85","Find the notebook total first, then add the pen cost.")],
"rules":["Understand before calculating.","Separate given information from the question.","Choose operations based on relationships in the situation.","Check whether the answer and its unit are reasonable."]
}
}

def connect():
    c=sqlite3.connect(DB_PATH, check_same_thread=False)
    c.row_factory=sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
        display_name TEXT NOT NULL, role TEXT NOT NULL, password_hash TEXT,
        created_at TEXT NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS results(
        id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL,
        activity TEXT NOT NULL, module TEXT NOT NULL, difficulty TEXT,
        score INTEGER NOT NULL, total INTEGER NOT NULL, percent REAL NOT NULL,
        completed_at TEXT NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS progress(
        id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL,
        module TEXT NOT NULL, topic TEXT NOT NULL, completed_at TEXT NOT NULL,
        UNIQUE(username,module,topic))""")
    c.execute("""CREATE TABLE IF NOT EXISTS evaluations(
        id INTEGER PRIMARY KEY AUTOINCREMENT, teacher_name TEXT NOT NULL,
        school TEXT, category TEXT NOT NULL, rating INTEGER NOT NULL,
        comment TEXT, suggestion TEXT, submitted_at TEXT NOT NULL)""")
    c.commit()
    return c

db=connect()

def hash_password(password, salt=None):
    salt=salt or secrets.token_hex(16)
    digest=hashlib.pbkdf2_hmac("sha256",password.encode(),salt.encode(),180000).hex()
    return f"{salt}${digest}"

def verify_password(password, stored):
    if not stored or "$" not in stored: return False
    salt,digest=stored.split("$",1)
    return secrets.compare_digest(hash_password(password,salt).split("$",1)[1],digest)

def add_user(username, display_name, role, password=None):
    try:
        db.execute("INSERT INTO users(username,display_name,role,password_hash,created_at) VALUES(?,?,?,?,?)",
                   (username.lower().strip(),display_name.strip(),role,hash_password(password) if password else None,datetime.now().isoformat(timespec="seconds")))
        db.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def get_user(username):
    return db.execute("SELECT * FROM users WHERE username=?",(username.lower().strip(),)).fetchone()

def save_result(username, activity, module, difficulty, score, total):
    pct=round(score/total*100,1) if total else 0
    db.execute("INSERT INTO results(username,activity,module,difficulty,score,total,percent,completed_at) VALUES(?,?,?,?,?,?,?,?)",
               (username,activity,module,difficulty,score,total,pct,datetime.now().isoformat(timespec="seconds")))
    db.commit()

def mark_progress(username,module,topic):
    db.execute("INSERT OR IGNORE INTO progress(username,module,topic,completed_at) VALUES(?,?,?,?)",
               (username,module,topic,datetime.now().isoformat(timespec="seconds")))
    db.commit()

def user_results(username):
    return db.execute("SELECT * FROM results WHERE username=? ORDER BY completed_at DESC",(username,)).fetchall()

def user_progress(username):
    return db.execute("SELECT * FROM progress WHERE username=?",(username,)).fetchall()

def all_results():
    return db.execute("SELECT * FROM results ORDER BY completed_at DESC").fetchall()

def all_evaluations():
    return db.execute("SELECT * FROM evaluations ORDER BY submitted_at DESC").fetchall()

def qrow(prompt, answer, explanation, choices=None, kind="number"):
    return {"prompt":prompt,"answer":str(answer),"explanation":explanation,"choices":choices,"kind":kind}

def generate_questions(module, difficulty="Beginner", n=15, seed=None):
    rng=random.Random(seed)
    qs=[]
    level={"Beginner":1,"Intermediate":2,"Advanced":3}.get(difficulty,1)
    for i in range(n):
        if module=="Whole Numbers":
            a=rng.randint(10,99)* (10**(level-1)); b=rng.randint(2,30)*(10**(level-1))
            op=rng.choice(["+","−","×","÷"])
            if op=="+": ans=a+b
            elif op=="−": a,b=max(a,b),min(a,b); ans=a-b
            elif op=="×": b=rng.randint(2,12); ans=a*b
            else: b=rng.randint(2,12); a=a*b; ans=a//b
            qs.append(qrow(f"Compute: {a:,} {op} {b:,}",ans,f"Use the {op} operation. The result is {ans:,}."))
        elif module=="Fractions":
            den1=rng.randint(2,12); den2=rng.randint(2,12)
            a=rng.randint(1,den1-1); b=rng.randint(1,den2-1)
            op=rng.choice(["+","−","×","÷"])
            f1,f2=Fraction(a,den1),Fraction(b,den2)
            if op=="+": ans=f1+f2
            elif op=="−": ans=f1-f2
            elif op=="×": ans=f1*f2
            else: ans=f1/f2
            qs.append(qrow(f"Express in simplest form: {f1} {op} {f2}",str(ans),f"Apply the fraction {op} rule, then simplify. The answer is {ans}."))
        elif module=="Decimals":
            a=round(rng.randint(10,999)/10,1); b=round(rng.randint(1,99)/10,1)
            op=rng.choice(["+","−","×","÷"])
            if op=="+": ans=round(a+b,2)
            elif op=="−": a,b=max(a,b),min(a,b); ans=round(a-b,2)
            elif op=="×": ans=round(a*b,2)
            else: ans=round(a/b,2)
            qs.append(qrow(f"Compute: {a:g} {op} {b:g}",f"{ans:g}",f"Apply decimal place-value rules. The answer is {ans:g}."))
        elif module=="Integers":
            a=rng.randint(2,20); b=rng.randint(2,15)
            a*=rng.choice([-1,1]); b*=rng.choice([-1,1]); op=rng.choice(["+","−","×","÷"])
            if op=="+": ans=a+b
            elif op=="−": ans=a-b
            elif op=="×": ans=a*b
            else: a=a*b; ans=a//b
            qs.append(qrow(f"Compute: ({a}) {op} ({b})",ans,f"Apply integer sign rules for {op}. The result is {ans}."))
        elif module=="Percentages":
            rate=rng.choice([5,10,12,15,20,25,30,40,50,60,75]); whole=rng.choice([80,100,120,150,200,240,300,400,500,800])
            typ=rng.choice(["part","decimal","whole"])
            if typ=="part":
                ans=rate/100*whole
                qs.append(qrow(f"Find {rate}% of {whole}.",f"{ans:g}",f"Convert {rate}% to {rate/100:g}, then multiply by {whole}."))
            elif typ=="decimal":
                qs.append(qrow(f"Convert {rate}% to a decimal.",f"{rate/100:g}",f"Divide {rate} by 100."))
            else:
                part=rate/100*whole
                qs.append(qrow(f"{part:g} is {rate}% of what number?",f"{whole}",f"Whole = part ÷ rate = {part:g} ÷ {rate/100:g} = {whole}."))
        else:
            typ=rng.choice(["groups","difference","pattern","two"])
            if typ=="groups":
                x,y=rng.randint(3,12),rng.randint(2,9); ans=x*y
                qs.append(qrow(f"There are {x} bags with {y} marbles in each. How many marbles are there?",ans,f"There are {x} equal groups of {y}: {x} × {y} = {ans}."))
            elif typ=="difference":
                x,y=rng.randint(20,90),rng.randint(3,19); ans=x-y
                qs.append(qrow(f"Lea has {x} points, which is {y} more than Ken. How many points does Ken have?",ans,f"Ken has {x} − {y} = {ans} points."))
            elif typ=="pattern":
                x=rng.randint(2,12); d=rng.randint(2,9); ans=x+4*d
                qs.append(qrow(f"Find the next number: {x}, {x+d}, {x+2*d}, {x+3*d}, ___",ans,f"The pattern adds {d} each time. The next number is {ans}."))
            else:
                x,y,z=rng.randint(10,40),rng.randint(2,5),rng.randint(5,20); ans=x*y+z
                qs.append(qrow(f"A ticket costs ₱{x}. What is the total cost of {y} tickets and a ₱{z} fee?",ans,f"Multiply first: {x} × {y} = {x*y}. Then add {z}: total = {ans}."))
    return qs

def make_choices(q, rng):
    ans=q["answer"]
    try:
        v=float(Fraction(ans)) if "/" in ans else float(ans)
    except Exception: return [ans]
    candidates={ans}
    for delta in [1,-1,2,-2,5,-5,10,-10]:
        x=v+delta
        if x>=0 or v<0:
            s=str(int(x)) if float(x).is_integer() else f"{x:g}"
            candidates.add(s)
    opts=list(candidates)
    rng.shuffle(opts)
    if ans not in opts[:4]: opts[3]=ans
    opts=opts[:4]; rng.shuffle(opts)
    return opts

def render_quiz(title, module, activity, difficulty="Beginner", n=15):
    key=f"quiz_{activity}_{module}_{difficulty}"
    if st.session_state.get(key+"_submitted"):
        st.success("You have completed this activity.")
        st.button("Try another set",key=key+"_reset",on_click=lambda: reset_quiz(key))
        return
    if key not in st.session_state:
        st.session_state[key]=generate_questions(module,difficulty,n,seed=random.randint(1,999999))
        st.session_state[key+"_answers"]={}
    questions=st.session_state[key]
    st.subheader(title)
    st.caption(f"{len(questions)} questions • {difficulty} • Your answers are checked when you submit.")
    with st.form(key+"_form"):
        for i,q in enumerate(questions):
            st.markdown(f"**{i+1}. {q['prompt']}**")
            if activity=="Matching Activity":
                st.session_state[key+"_answers"][str(i)]=st.selectbox("Choose the matching answer",make_choices(q,random.Random(i)),key=f"{key}_a{i}")
            elif i%3==0:
                st.session_state[key+"_answers"][str(i)]=st.radio("Select your answer",make_choices(q,random.Random(i)),key=f"{key}_a{i}",horizontal=True)
            else:
                st.session_state[key+"_answers"][str(i)]=st.text_input("Your answer",key=f"{key}_a{i}",placeholder="Type your answer")
        submitted=st.form_submit_button("Submit answers",type="primary",use_container_width=True)
    if submitted:
        score=0; details=[]
        for i,q in enumerate(questions):
            given=str(st.session_state[key+"_answers"].get(str(i),"")).strip().replace(",","")
            correct=q["answer"].replace(",","")
            ok=False
            try: ok=math.isclose(float(Fraction(given)) if "/" in given else float(given),float(Fraction(correct)) if "/" in correct else float(correct),rel_tol=1e-6,abs_tol=1e-6)
            except Exception: ok=given.lower()==correct.lower()
            score+=int(ok); details.append((i+1,ok,q,given))
        st.session_state[key+"_score"]=score
        st.session_state[key+"_details"]=details
        st.session_state[key+"_submitted"]=True
        save_result(st.session_state.get("username","guest"),activity,module,difficulty,score,len(questions))
        st.rerun()

def reset_quiz(key):
    for k in list(st.session_state.keys()):
        if k==key or k.startswith(key+"_"): del st.session_state[k]

def inject_css():
    st.markdown("""<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
    .stApp {background:#f5f8fc;}
    [data-testid="stSidebar"] {background:#0b1f3a;}
    [data-testid="stSidebar"] * {color:#f8fbff !important;}

    /* Keep sidebar text white by default */
    [data-testid="stSidebar"] * {
        color: #f8fbff !important;
    }

    /* Make login form labels dark */
    [data-testid="stSidebar"] div[data-testid="stForm"] label,
    [data-testid="stSidebar"] div[data-testid="stForm"] label p,
    [data-testid="stSidebar"] div[data-testid="stForm"] [data-testid="stWidgetLabel"] p {
        color: #10294b !important;
    }

    /* Make input text dark */
    [data-testid="stSidebar"] div[data-testid="stForm"] input {
        color: #10294b !important;
    }

    /* Style ONLY the Sign In submit button */
    [data-testid="stSidebar"] div[data-testid="stForm"] button[kind="primary"] {
        background-color: #1765b7 !important;
        border-color: #1765b7 !important;
        color: #ffffff !important;
    }

    /* Style form submit buttons */
    [data-testid="stSidebar"] div[data-testid="stForm"] button[data-testid="stBaseButton-secondaryFormSubmit"] {
        background-color: #1765b7 !important;
        border: 1px solid #1765b7 !important;
        color: #ffffff !important;
    }

    /* Keep submit button text white */
    [data-testid="stSidebar"] div[data-testid="stForm"] button[data-testid="stBaseButton-secondaryFormSubmit"] p {
        color: #ffffff !important;
    }

    /* Submit button hover */
    [data-testid="stSidebar"] div[data-testid="stForm"] button[data-testid="stBaseButton-secondaryFormSubmit"]:hover {
        background-color: #104d8c !important;
        border-color: #104d8c !important;
    }

    .blast-hero {background:linear-gradient(120deg,#10294b,#1765b7);padding:2.2rem;border-radius:22px;color:white;margin-bottom:1.2rem;}
    .blast-hero h1 {color:white;font-size:2.55rem;font-weight:800;margin:0;}
    .blast-hero p {color:#e4efff;font-size:1.05rem;}
    .metric-card {background:white;border:1px solid #e5edf6;border-radius:16px;padding:18px;box-shadow:0 5px 18px rgba(15,40,75,.05);}
    .module-card {background:white;border:1px solid #e2eaf4;border-radius:18px;padding:18px;height:100%;}
    .small-muted {color:#64748b;font-size:.9rem;}
    .stButton>button[kind="primary"] {background:#1765b7;border-color:#1765b7;}
    div[data-testid="stForm"] {background:white;border:1px solid #e5edf6;border-radius:16px;padding:18px;}

    /* Continue as Guest button */
    [data-testid="stSidebar"] .stButton > button {
        background-color: #1765b7 !important;
        border: 1px solid #1765b7 !important;
        color: #ffffff !important;
    }


    /* Continue as Guest button hover effect */
    [data-testid="stSidebar"] .stButton > button:hover {
        background-color: #104d8c !important;
        border-color: #104d8c !important;
        color: #ffffff !important;
        transition: background-color 0.2s ease;
    }


    [data-testid="stSidebar"] .stButton > button p {
        color: #ffffff !important;
    }
    
    /* Password eye button */
    [data-testid="stSidebar"] button[aria-label="Show password"],
    [data-testid="stSidebar"] button[aria-label="Hide password"] {
        background: transparent !important;
        background-color: transparent !important;
        background-image: none !important;
        border: none !important;
        box-shadow: none !important;
        color: #A9A9A9 !important;
    }

    /* Eye icon */
    [data-testid="stSidebar"] button[aria-label="Show password"] span,
    [data-testid="stSidebar"] button[aria-label="Hide password"] span {
        color: #A9A9A9 !important;
    }

    /* Hover */
    [data-testid="stSidebar"] button[aria-label="Show password"]:hover,
    [data-testid="stSidebar"] button[aria-label="Hide password"]:hover {
        background: transparent !important;
        background-color: transparent !important;
        color: #1765b7 !important;
    }

    [data-testid="stSidebar"] button[aria-label="Show password"]:hover span,
    [data-testid="stSidebar"] button[aria-label="Hide password"]:hover span {
        color: #1765b7 !important;
    }

    </style>""",unsafe_allow_html=True)

def metric(label,value,sub=""):
    st.markdown(f'<div class="metric-card"><div class="small-muted">{label}</div><h2 style="margin:.25rem 0;color:#10294b">{value}</h2><div class="small-muted">{sub}</div></div>',unsafe_allow_html=True)

def sidebar_login():
    st.sidebar.markdown("# 📘 BLAST")
    st.sidebar.caption("Building Logic and Arithmetic Skills through Technology")
    if st.session_state.get("username"):
        st.sidebar.success(f"Signed in as {st.session_state.get('display_name')}")
        st.sidebar.caption(f"Role: {st.session_state.get('role','Student')}")
        if st.sidebar.button("Sign out",use_container_width=True):
            for k in ["username","display_name","role"]: st.session_state.pop(k,None)
            st.rerun()
        return
    mode=st.sidebar.radio("Access",["Explore as Guest","Student Sign In","Create Student Account","Teacher Sign In"])
    if mode=="Explore as Guest":
        if st.sidebar.button("Continue as guest",use_container_width=True):
            st.session_state.update(username="guest",display_name="Guest Learner",role="Student")
            st.rerun()
    elif mode=="Create Student Account":
        with st.sidebar.form("register_form"):
            name=st.text_input("Display name")
            uname=st.text_input("Username")
            pw=st.text_input("Password",type="password")
            pw2=st.text_input("Confirm password",type="password")
            ok=st.form_submit_button("Create account")
            if ok:
                if not name.strip() or len(uname.strip())<3 or len(pw)<8: st.error("Enter a name, username (at least 3 characters), and password (at least 8 characters).")
                elif pw!=pw2: st.error("Passwords do not match.")
                elif add_user(uname,name,"Student",pw):
                    st.success("Account created. Sign in using Student Sign In.")
                else: st.error("That username is already registered.")
    elif mode=="Student Sign In":
        with st.sidebar.form("student_login"):
            uname=st.text_input("Username"); pw=st.text_input("Password",type="password")
            ok=st.form_submit_button("Sign in")
            if ok:
                u=get_user(uname)
                if u and u["role"]=="Student" and verify_password(pw,u["password_hash"]):
                    st.session_state.update(username=u["username"],display_name=u["display_name"],role="Student"); st.rerun()
                else: st.error("Invalid student username or password.")
    else:
        with st.sidebar.form("teacher_login"):
            uname=st.text_input("Teacher username")
            pw=st.text_input("Teacher password",type="password")
            ok=st.form_submit_button("Teacher sign in")
            if ok:
                u=get_user(uname)
                if u and u["role"]=="Teacher" and verify_password(pw,u["password_hash"]):
                    st.session_state.update(username=u["username"],display_name=u["display_name"],role="Teacher"); st.rerun()
                else: st.error("Teacher account not found or credentials are incorrect.")

def ensure_teacher_setup():
    if not get_user("teacher"):
        add_user("teacher","BLAST Teacher","Teacher",TEACHER_DEFAULT_PASSWORD)

def home_page():
    st.markdown('<div class="blast-hero"><h1>Learn. Explore. Solve. ✨</h1><p>Welcome to BLAST — your interactive space for strengthening fundamental mathematics skills through guided lessons, visual tools, and meaningful practice.</p></div>',unsafe_allow_html=True)
    a,b,c=st.columns(3)
    with a: metric("LEARNING MODULES","06","From whole numbers to problem-solving")
    with b: metric("PRACTICE QUESTIONS","90+","Question sets can be generated for repeated practice")
    with c: metric("LEARNING APPROACH","CPA","Concrete • Pictorial • Abstract")
    st.markdown("### Start your learning journey")
    cols=st.columns(3)
    for i,(name,data) in enumerate(MODULES.items()):
        with cols[i%3]:
            st.markdown(f'<div class="module-card"><h3>{data["icon"]} {name}</h3><p class="small-muted">{data["intro"]}</p><b>{len(data["topics"])} lesson topics</b></div>',unsafe_allow_html=True)
    st.markdown("### What you can do in BLAST")
    st.write("📚 **Learn:** Read organized lessons, rules, and worked examples.")
    st.write("🧩 **Explore:** Use number lines, fraction models, decimal tools, and percentage calculators.")
    st.write("🎯 **Practice:** Complete quick practice, challenges, matching, fill-in activities, and word problems.")
    st.write("📈 **Track:** Review your completed topics and assessment results.")
    st.info("BLAST is a supplementary learning material. Its features support practice and feedback; effectiveness must be established through an actual research evaluation.")

def dashboard_page():
    username=st.session_state.get("username","guest")
    results=user_results(username); progress=user_progress(username)
    st.title(f"Hello, {st.session_state.get('display_name','Learner')}! 👋")
    st.caption("Here is your learning activity at a glance.")
    total_attempts=len(results); avg=round(sum(r["percent"] for r in results)/total_attempts,1) if total_attempts else 0
    a,b,c,d=st.columns(4)
    with a: metric("TOPICS COMPLETED",len(progress),"Saved learning topics")
    with b: metric("QUIZ ATTEMPTS",total_attempts,"Submitted activities")
    with c: metric("AVERAGE SCORE",f"{avg}%","Across recorded attempts")
    with d: metric("MODULES",len(MODULES),"Available to explore")
    st.markdown("### Continue learning")
    for name,data in MODULES.items():
        with st.expander(f"{data['icon']} {name}"):
            st.write(data["intro"])
            st.write(f"Topics: {', '.join(data['topics'])}")
    if results:
        st.markdown("### Recent results")
        st.dataframe([dict(r) for r in results[:10]],use_container_width=True,hide_index=True)
    else: st.info("Your quiz results will appear here after you complete an activity.")

def modules_page():
    st.title("📚 Learning Modules")
    selected=st.selectbox("Choose a module",list(MODULES.keys()))
    m=MODULES[selected]
    st.markdown(f"## {m['icon']} {selected}")
    st.write(m["intro"])
    st.markdown("### Learning objectives")
    for x in m["objectives"]: st.write("• "+x)
    st.markdown("### Lesson topics")
    topic=st.selectbox("Select a lesson topic",m["topics"])
    st.markdown("### Discussion")
    st.write(m["discussion"])
    st.markdown("### Key rules and properties")
    for rule in m["rules"]: st.write("• "+rule)
    st.markdown("### Worked examples")
    for title,problem,solution,explain in m["examples"]:
        with st.expander(f"{title}: {problem}",expanded=False):
            st.markdown(f"**Solution:** {solution}")
            st.write(explain)
    st.markdown("### Guided and independent practice")
    st.caption("Complete the 15-item lesson practice to check your understanding.")
    if st.button("Start 15-item practice",type="primary"):
        st.session_state["active_practice"]=(selected,topic)
        st.rerun()
    active=st.session_state.get("active_practice")
    if active and active[0]==selected and active[1]==topic:
        render_quiz(f"Practice: {topic}",selected,"Lesson Practice","Beginner",15)
    if st.button("Mark topic as completed"):
        mark_progress(st.session_state.get("username","guest"),selected,topic)
        st.success("Topic completion saved.")

def interactive_page():
    st.title("🧪 Interactive Mathematics Lab")
    tool=st.selectbox("Choose an interactive tool",["Interactive Number Line","Fraction Visualizer","Decimal Visualizer","Integer Operation Simulator","Percentage Calculator","Step-by-Step Solver"])
    if tool=="Interactive Number Line":
        st.write("Explore how positive and negative integers are positioned relative to zero.")
        val=st.slider("Select an integer",min_value=-20,max_value=20,value=4)
        st.markdown(f"### Selected value: **{val}**")
        st.caption("Numbers increase as you move right and decrease as you move left.")
        st.markdown("`-20  ...  -10  ...  0  ...  10  ...  20`")
        st.markdown(f"**Position:** {'left of zero' if val<0 else 'right of zero' if val>0 else 'at zero'}")
        x=st.number_input("Starting integer",value=0,step=1)
        y=st.number_input("Move by (positive = right, negative = left)",value=5,step=1)
        if st.button("Show movement"): st.success(f"Start at {x}. Move {abs(y)} units {'right' if y>=0 else 'left'}. Final position: {x+y}.")
    elif tool=="Fraction Visualizer":
        a=st.slider("Numerator",1,12,3); b=st.slider("Denominator",2,12,4)
        if a>b: st.warning("This is an improper fraction.")
        st.markdown(f"### Fraction: {a}/{b} = {float(Fraction(a,b)):.4f}")
        cells="".join([f'<span style="display:inline-block;width:34px;height:34px;margin:3px;border:1px solid #64748b;border-radius:5px;background:{"#2563eb" if i<a else "#e2e8f0"}"></span>' for i in range(b)])
        st.markdown(cells,unsafe_allow_html=True)
        st.write(f"{a} of {b} equal parts are selected.")
        n1=st.number_input("First numerator",min_value=1,value=1,step=1); d1=st.number_input("First denominator",min_value=1,value=2,step=1)
        n2=st.number_input("Second numerator",min_value=1,value=1,step=1); d2=st.number_input("Second denominator",min_value=1,value=3,step=1)
        op=st.selectbox("Operation",["+","−","×","÷"])
        if st.button("Calculate fraction operation"):
            f1,f2=Fraction(int(n1),int(d1)),Fraction(int(n2),int(d2))
            ans=f1+f2 if op=="+" else f1-f2 if op=="−" else f1*f2 if op=="×" else (f1/f2 if f2 else None)
            st.success(f"{f1} {op} {f2} = {ans}")
    elif tool=="Decimal Visualizer":
        v=st.number_input("Enter a decimal",value=12.345,format="%.3f")
        st.markdown("### Place-value breakdown")
        whole,_,dec=f"{v:.3f}".partition(".")
        st.write({"Ones":whole[-1],"Tenths":dec[0],"Hundredths":dec[1],"Thousandths":dec[2]})
        st.write(f"{v:g} = {int(round(v*1000))}/1000")
        st.caption("The first, second, and third places to the right of the decimal point are tenths, hundredths, and thousandths.")
    elif tool=="Integer Operation Simulator":
        a=st.number_input("First integer",value=-7,step=1); b=st.number_input("Second integer",value=3,step=1); op=st.selectbox("Operation",["+","−","×","÷"])
        if st.button("Solve integer operation"):
            if op=="÷" and b==0: st.error("Division by zero is undefined.")
            else:
                ans=a+b if op=="+" else a-b if op=="−" else a*b if op=="×" else a/b
                st.success(f"({a}) {op} ({b}) = {ans:g}" if isinstance(ans,float) else f"({a}) {op} ({b}) = {ans}")
                if op in ["×","÷"]: st.info("Like signs give a positive result; unlike signs give a negative result.")
                elif op=="−": st.info(f"Subtraction can be rewritten as addition of the opposite: {a} + ({-b}).")
    elif tool=="Percentage Calculator":
        mode=st.selectbox("What do you want to find?",["Percentage of a number","Sale price after discount","Find the whole"])
        if mode=="Percentage of a number":
            rate=st.number_input("Rate (%)",min_value=0.0,value=20.0); whole=st.number_input("Whole",min_value=0.0,value=450.0)
            if st.button("Calculate percentage"): st.success(f"{rate:g}% of {whole:g} = {rate/100*whole:g}")
        elif mode=="Sale price after discount":
            price=st.number_input("Original price (₱)",min_value=0.0,value=800.0); rate=st.number_input("Discount (%)",min_value=0.0,max_value=100.0,value=10.0)
            if st.button("Calculate sale price"):
                discount=price*rate/100; st.success(f"Discount: ₱{discount:,.2f} • Sale price: ₱{price-discount:,.2f}")
        else:
            part=st.number_input("Part",min_value=0.0,value=30.0); rate=st.number_input("Rate (%)",min_value=0.01,value=15.0)
            if st.button("Find whole"): st.success(f"Whole = {part:g} ÷ {rate/100:g} = {part/(rate/100):g}")
    else:
        st.write("Choose a sample problem and see the solution process.")
        choice=st.selectbox("Problem",["Find 25% of 240","Add 1/3 and 1/6","Compute −8 + 3","Compute 12.45 + 3.7"])
        if choice=="Find 25% of 240":
            st.markdown("**Given:** 25% and 240  \n**Operation:** Multiplication  \n**Rule:** Part = rate × whole  \n**Steps:** 25% = 0.25; 0.25 × 240 = 60  \n**Final answer:** 60")
        elif choice=="Add 1/3 and 1/6":
            st.markdown("**Given:** 1/3 + 1/6  \n**Operation:** Addition  \n**Rule:** Use a common denominator  \n**Steps:** 1/3 = 2/6; 2/6 + 1/6 = 3/6 = 1/2  \n**Final answer:** 1/2")
        elif choice=="Compute −8 + 3":
            st.markdown("**Given:** −8 + 3  \n**Rule:** Different signs: subtract absolute values and keep the sign of the number with the greater absolute value.  \n**Steps:** 8 − 3 = 5; −8 has the greater absolute value.  \n**Final answer:** −5")
        else:
            st.markdown("**Given:** 12.45 + 3.7  \n**Rule:** Align decimal points.  \n**Steps:** 12.45 + 3.70 = 16.15  \n**Final answer:** 16.15")

def activity_page():
    st.title("🎯 Activity Center")
    activity=st.selectbox("Select activity",["Quick Practice","Math Challenge","Matching Activity","Fill in the Blank","Word Problem Challenge","Daily Mathematics Challenge"])
    module=st.selectbox("Select mathematics module",list(MODULES.keys()),key="activity_module")
    if activity=="Quick Practice":
        render_quiz("Quick Practice • 15 questions",module,"Quick Practice","Beginner",15)
    elif activity=="Math Challenge":
        level=st.radio("Choose difficulty",["Beginner","Intermediate","Advanced"],horizontal=True)
        render_quiz(f"Math Challenge • {level}",module,"Math Challenge",level,15)
    elif activity=="Matching Activity":
        render_quiz("Matching Activity • 15 items",module,"Matching Activity","Beginner",15)
    elif activity=="Fill in the Blank":
        render_quiz("Fill in the Blank • 15 items",module,"Fill in the Blank","Intermediate",15)
    elif activity=="Word Problem Challenge":
        if module!="Logical Reasoning and Problem-Solving":
            st.info("For word problems, select the Logical Reasoning and Problem-Solving module.")
        render_quiz("Word Problem Challenge • 15 questions","Logical Reasoning and Problem-Solving","Word Problem Challenge","Intermediate",15)
    else:
        st.caption(f"Daily set for {date.today().isoformat()} • 15 questions")
        render_quiz("Daily Mathematics Challenge",module,"Daily Mathematics Challenge","Mixed",15)

def assessments_page():
    st.title("📝 Assessments")
    tab1,tab2,tab3=st.tabs(["Pre-assessment","Lesson quiz","Post-assessment"])
    with tab1:
        m=st.selectbox("Pre-assessment topic",list(MODULES.keys()),key="pre_mod")
        render_quiz("Pre-assessment • 15 questions",m,"Pre-assessment","Beginner",15)
    with tab2:
        m=st.selectbox("Lesson quiz topic",list(MODULES.keys()),key="lesson_mod")
        render_quiz("Lesson Quiz • 15 questions",m,"Lesson Quiz","Intermediate",15)
    with tab3:
        m=st.selectbox("Post-assessment topic",list(MODULES.keys()),key="post_mod")
        render_quiz("Post-assessment • 15 questions",m,"Post-assessment","Advanced",15)

def progress_page():
    st.title("📈 My Progress")
    u=st.session_state.get("username","guest")
    res=user_results(u); prog=user_progress(u)
    if res:
        st.dataframe([dict(x) for x in res],use_container_width=True,hide_index=True)
        st.bar_chart({f"{r['activity']} - {i+1}":r["percent"] for i,r in enumerate(reversed(res[-10:]))})
    else: st.info("No assessment results yet. Complete a practice activity to see your progress.")
    st.markdown("### Completed lesson topics")
    if prog:
        for p in prog: st.write(f"✅ **{p['module']}** — {p['topic']}")
    else: st.write("No lesson topics marked complete yet.")
    scores=[r["percent"] for r in res]
    badges=[]
    if len(res)>=1: badges.append("🌟 Arithmetic Explorer")
    if any(r["module"]=="Fractions" and r["percent"]>=80 for r in res): badges.append("🍕 Fraction Master")
    if any(r["module"]=="Integers" and r["percent"]>=80 for r in res): badges.append("🌡️ Integer Champion")
    if any(r["module"]=="Decimals" and r["percent"]>=80 for r in res): badges.append("💧 Decimal Specialist")
    if any(r["module"]=="Percentages" and r["percent"]>=80 for r in res): badges.append("📊 Percentage Pro")
    if any(r["module"]=="Logical Reasoning and Problem-Solving" and r["percent"]>=80 for r in res): badges.append("🧠 Problem-Solving Expert")
    st.markdown("### Achievements")
    if badges:
        for b in badges: st.success(b)
    else: st.caption("Earn badges by completing activities and reaching the required scores.")

def evaluation_page():
    st.title("🧑‍🏫 Teacher Evaluation")
    st.write("Please evaluate the BLAST instructional material using the five-point scale.")
    categories=["Content and Subject Matter","Objectives","Instructional Quality","Technical and Visual Design","Usability and User-Friendliness"]
    scale={"5 - Strongly Agree":5,"4 - Agree":4,"3 - Moderately Agree":3,"2 - Disagree":2,"1 - Strongly Disagree":1}
    with st.form("evaluation_form"):
        name=st.text_input("Teacher name")
        school=st.text_input("School (optional)")
        responses=[]
        for cat in categories:
            st.markdown(f"#### {cat}")
            rating=st.radio(f"Rating for {cat}",list(scale.keys()),index=2,key=f"rate_{cat}")
            comment=st.text_area(f"Comments for {cat}",key=f"comment_{cat}")
            suggestion=st.text_area(f"Suggestions for {cat}",key=f"suggest_{cat}")
            responses.append((cat,scale[rating],comment,suggestion))
        submitted=st.form_submit_button("Submit evaluation",type="primary")
    if submitted:
        if not name.strip(): st.error("Please enter your name.")
        else:
            for cat,rating,comment,suggestion in responses:
                db.execute("INSERT INTO evaluations(teacher_name,school,category,rating,comment,suggestion,submitted_at) VALUES(?,?,?,?,?,?,?)",
                           (name.strip(),school.strip(),cat,rating,comment.strip(),suggestion.strip(),datetime.now().isoformat(timespec="seconds")))
            db.commit(); st.success("Thank you. Your evaluation has been saved.")

def teacher_page():
    st.title("🧑‍🏫 Teacher Dashboard")
    if st.session_state.get("role")!="Teacher":
        st.warning("Teacher access only. Sign in with a teacher account in the sidebar.")
        return
    results=all_results(); evals=all_evaluations()
    a,b,c=st.columns(3)
    with a: metric("RECORDED QUIZ ATTEMPTS",len(results),"All saved learner results")
    with b: metric("EVALUATION ITEMS",len(evals),"Five categories per submitted form")
    with c: metric("LEARNING MODULES",len(MODULES),"Available lesson modules")
    tab1,tab2,tab3=st.tabs(["Learning materials","Student results","Teacher evaluations"])
    with tab1:
        for name,m in MODULES.items():
            with st.expander(f"{m['icon']} {name}"):
                st.write(m["intro"]); st.write("**Topics:** "+", ".join(m["topics"]))
                st.write("**Objectives:**")
                for x in m["objectives"]: st.write("• "+x)
                for ex in m["examples"]: st.write(f"• {ex[0]} — {ex[1]} → {ex[2]}")
    with tab2:
        if results:
            st.dataframe([dict(r) for r in results],use_container_width=True,hide_index=True)
            out=io.StringIO(); w=csv.writer(out); w.writerow(["Username","Activity","Module","Difficulty","Score","Total","Percent","Completed"])
            for r in results: w.writerow([r["username"],r["activity"],r["module"],r["difficulty"],r["score"],r["total"],r["percent"],r["completed_at"]])
            st.download_button("Export student results CSV",out.getvalue(),"blast_student_results.csv","text/csv")
        else: st.info("No student results have been recorded yet.")
    with tab3:
        if evals:
            st.dataframe([dict(r) for r in evals],use_container_width=True,hide_index=True)
            out=io.StringIO(); w=csv.writer(out); w.writerow(["Teacher","School","Category","Rating","Comment","Suggestion","Submitted"])
            for r in evals: w.writerow([r["teacher_name"],r["school"],r["category"],r["rating"],r["comment"],r["suggestion"],r["submitted_at"]])
            st.download_button("Export teacher evaluations CSV",out.getvalue(),"blast_teacher_evaluations.csv","text/csv")
        else: st.info("No teacher evaluations have been submitted yet.")
    st.warning("Demo security note: change the default teacher password before using this application beyond a local demonstration. For public deployment, add HTTPS, account recovery, rate limiting, and a production authentication review.")

def about_page():
    st.title("About BLAST")
    st.markdown("""**BLAST (Building Logic and Arithmetic Skills through Technology)** is a technology-based supplementary instructional material developed to support Junior High School learners in strengthening their fundamental mathematical skills.

It provides organized mathematical discussions, worked examples, interactive visualizations, guided exercises, and assessments covering essential arithmetic concepts. The application aims to complement existing classroom instruction by providing additional opportunities for learners to review mathematical concepts, practice arithmetic operations, and develop logical reasoning and problem-solving abilities.

BLAST is designed using the ADDIE instructional design model and guided by Constructivist Learning Theory, while integrating the principles of the TPACK framework.

**Research context:** Highway Hills Integrated School, Mandaluyong City, Philippines.""")
    st.markdown("### Learning approach")
    st.write("**Constructivist Learning Theory:** activate prior knowledge, explore concepts, use visual representations, solve problems, and reflect on feedback.")
    st.write("**Concrete–Pictorial–Abstract (CPA):** connect concrete situations, visual models, and mathematical symbols.")
    st.write("**TPACK:** combine technological tools, pedagogical strategies, and accurate mathematics content.")

def main():
    inject_css(); ensure_teacher_setup(); sidebar_login()
    nav=["Home","Dashboard","Learning Modules","Interactive Learning","Activity Center","Assessments","My Progress","Teacher Dashboard","Evaluation","About BLAST","Settings"]
    page=st.sidebar.radio("Navigation",nav)
    if page=="Home": home_page()
    elif page=="Dashboard": dashboard_page()
    elif page=="Learning Modules": modules_page()
    elif page=="Interactive Learning": interactive_page()
    elif page=="Activity Center": activity_page()
    elif page=="Assessments": assessments_page()
    elif page=="My Progress": progress_page()
    elif page=="Teacher Dashboard": teacher_page()
    elif page=="Evaluation": evaluation_page()
    elif page=="About BLAST": about_page()
    else:
        st.title("⚙️ Settings")
        st.write("Learning data is stored locally in the SQLite database file `blast_learning.db`.")
        st.info("Do not share the database file publicly because it may contain learner usernames, assessment records, and teacher evaluation responses.")
        if st.button("Download a copy of the local database"):
            with open(DB_PATH,"rb") as f: st.download_button("Download database",f.read(),"blast_learning.db","application/octet-stream")

if __name__=="__main__":
    main()

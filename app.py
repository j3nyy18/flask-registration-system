from flask import Flask, render_template, request, redirect, session
from models import db, Registration
from config import Config
import hashlib
import requests
from flask_mail import Mail, Message

app = Flask(__name__)
app.config.from_object(Config)

app.secret_key = "secret123"

db.init_app(app)
mail = Mail(app)


@app.route("/")
def home():
    return redirect("/login")


@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":
        print("Registration request received")

        first_name = request.form["first_name"]
        last_name = request.form["last_name"]
        email = request.form["email"]
        password = request.form["password"]
        confirm = request.form["confirm_password"]
        address = request.form["address"]
        hobbies = request.form.getlist("hobbies")
        gender = request.form.get("gender")
        terms = request.form.get("terms")

        if not first_name or not last_name or not email or not password or not confirm or not address:
            return render_template("register.html", error="All fields are required"), 400

        if "@" not in email or "." not in email:
            return render_template("register.html", error="Invalid email format"), 400

        if len(first_name) > 30 or len(last_name) > 30:
            return render_template("register.html", error="First and Last name must be less than 30 characters"), 400

        if len(password) < 6 or len(password) > 12:
            return render_template("register.html", error="Password must be between 6 and 12 characters"), 400

        if password != confirm:
            return render_template("register.html", error="Passwords do not match"), 400

        if len(address.split()) < 3:
            return render_template("register.html", error="Address must contain at least 3 words"), 400

        if len(hobbies) == 0:
            return render_template("register.html", error="Select at least one hobby"), 400

        if not gender:
            return render_template("register.html", error="Gender must be selected"), 400

        if not terms:
            return render_template("register.html", error="You must accept Terms & Services"), 400

        existing_user = Registration.query.filter_by(email=email).first()

        if existing_user:
            return render_template("register.html", error="Email already registered"), 409

        print("Registration form data:", first_name, last_name, email)

        encrypted = hashlib.md5(password.encode()).hexdigest()

        hobbies_csv = ",".join(hobbies)

        user = Registration(
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=encrypted,
            address=address,
            hobbies=hobbies_csv,
            gender=True if gender == "male" else False
        )

        print("Saving user to database:", email)

        try:
            db.session.add(user)
            db.session.commit()
            print("User registered successfully:", email)
        except Exception:
            return "Database error occurred", 500

        msg = Message(
            "Registration Successful",
            sender=app.config["MAIL_USERNAME"],
            recipients=[email]
        )

        msg.body = "You have successfully registered."

        try:
            mail.send(msg)
        except Exception:
            return "Registration successful but email failed", 500

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        if not email or not password:
            return render_template("login.html", error="Email and password required"), 400

        print("Login attempt for:", email)

        encrypted = hashlib.md5(password.encode()).hexdigest()

        user = Registration.query.filter_by(email=email, password=encrypted).first()

        if user:
            session["user"] = email
            return redirect("/dashboard")
            
        print("Invalid login credentials for:", email)
        return render_template("login.html", error="Invalid email or password"), 401

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return "Unauthorized access. Please login.", 403
    print("Dashboard accessed by:", session["user"])

    headers = {
        "Accept": "application/json",
        "User-Agent": "Flask App"
    }

    print("Fetching joke from API")
    try:
        response = requests.get("https://icanhazdadjoke.com/",headers=headers,timeout=5) #fetching here
    except requests.exceptions.RequestException:
        return "Joke API request failed", 500  #if fail

    if response.status_code != 200:
        return "Failed to fetch joke from API", 500

    data = response.json()

    joke_text = data.get("joke", "No joke available")

    return render_template("dashboard.html", joke=joke_text)


@app.route("/logout")
def logout():
    print("User logged out:", session.get("user"))
    session.pop("user", None)

    return redirect("/login")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)
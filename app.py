from flask import Flask, render_template, request, url_for, send_from_directory
import os
from PIL import Image
import numpy as np
from keras.models import load_model
from flask import Flask, render_template, request
from flask import Flask, render_template, request, redirect, url_for
from flask import session
from googletrans import Translator
from gtts import gTTS
import os
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.secret_key = '31206b7b80bb51fafd95fcea504e7edc'
app.config['UPLOAD_FOLDER'] = 'static'

# Load the model
model = load_model('moodi_new_model1.h5',compile=False)

ALLOWED_EXTENSIONS = ['png', 'jpg', 'jpeg']

# Transliteration dictionary
# modi_to_marathi = {
#     1: '\U00011600', 2: '\U00011601', 3: '\U00011600\U0001163E', 4: '\U00011600\U0001163A', 5: '\U00011600\U0001163D',
#     6: '\U00011600\U00011639', 7: '\U00011603', 8: '\U0001160C', 9: '\U00011604'
#     #  10: '\U00011609',
#     # 11: '\U0001160A', 12: '\U0001160B', 13: '\U0001160C', 14: '\U0001160D', 15: '\U0001160E',
#     # 16: '\U0001160F', 17: '\U00011610', 18: '\U00011611', 19: '\U00011612', 20: '\U00011613',
#     # 21: '\U00011614', 22: '\U00011615', 23: '\U00011616', 24: '\U00011617', 25: '\U00011618',
#     # 26: '\U00011619', 27: '\U0001161A', 28: '\U0001161B', 29: '\U0001161C', 30: '\U0001161D',
#     # 31: '\U0001161E', 32: '\U0001161F', 33: '\U00011620', 34: '\U00011621', 35: '\U00011622',
#     # 36: '\U00011623', 37: '\U00011624', 38: '\U00011625', 39: '\U00011626', 40: '\U00011627',
#     # 41: '\U00011628', 42: '\U00011629', 43: '\U0001162A', 44: '\U0001162B', 45: '\U0001162C',
#     # 46: '\U0001162D'
# }


modi_to_marathi = {
    1: {'char': '\U00011600', 'meaning': 'अ'},
    2: {'char': '\U00011601', 'meaning': 'आ'},
    3: {'char': '\U00011600\U0001163E', 'meaning': 'इ'},
    4: {'char': '\U00011600\U0001163A', 'meaning': 'ई'},
    5: {'char': '\U00011600\U0001163D', 'meaning': 'उ'},
    6: {'char': '\U00011600\U00011639', 'meaning': 'ऊ'},
    7: {'char': '\U00011603', 'meaning': 'ए'},
    8: {'char': '\U0001160C', 'meaning': 'ओ'},
    9: {'char': '\U00011604', 'meaning': 'औ'},
    # Add more mappings as needed
}

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
db = SQLAlchemy(app)
migrate = Migrate(app, db)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)




# Check for allowed file types
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# File upload folder
path = os.getcwd()
UPLOAD_FOLDER = os.path.join(path, 'uploads/')
if not os.path.isdir(UPLOAD_FOLDER):
    os.mkdir(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Prediction function
def test_model_proc(fn):
    IMAGE_SIZE = 100
    if fn != "":
        img = Image.open(fn)
        img = img.resize((IMAGE_SIZE, IMAGE_SIZE))
        img = np.array(img)

        img = img.reshape(1, IMAGE_SIZE, IMAGE_SIZE, 3)
        img = img.astype('float32')
        img /= 255.0

        # Get model predictions
        prediction = model.predict(img)[0]
        sorted_indices = np.argsort(prediction)[::-1]

        # Get top 3 predictions
        top_predictions = [(modi_to_marathi[i + 1], prediction[i] * 100) for i in sorted_indices[:3]]
        print(top_predictions)
        # Return results as a string for the application
        results = "<br>".join(
            [f"Rank {rank}: '{char}' with confidence {conf:.2f}% with marathi Equivalent '{top_predictions}'" for rank, (char, conf) in enumerate(top_predictions, 1)]
        )
        print(results)
        return results

@app.route('/upload', methods=['GET'])
def HomePage():
    return render_template("upload.html")

@app.route("/homenew")
def homenew():
    return render_template("home.html")


@app.route('/')
def home():
    return render_template("home.html")

@app.route('/about')
def about():
    return render_template("about.html")

@app.route('/contact')
def contact():
    return render_template("contact.html")

@app.route('/service')
def service():
    return render_template("service.html")

@app.route('/basic')
def basic():
    return render_template("basic.html")

@app.route('/prediction', methods=['GET', 'POST'])
def upload_page():
    if request.method == 'POST':
        if 'file' not in request.files:
            return render_template("upload.html", msg='No File Selected!')

        file = request.files['file']

        if file.filename == '':
            return render_template("upload.html", msg='No File!')

        if file and allowed_file(file.filename):
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], file.filename))
            img_src = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            
            results = test_model_proc(img_src)
            return render_template("upload.html", msg="Character Recognition Completed!", results=results, user_image=file.filename)

        else:
            return render_template('upload.html', msg="Invalid File Format!")

@app.route("/uploads/<filename>")
def send_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form['full_name']
        email = request.form['email']
        username = request.form['username']
        password = request.form['password']

        # Check if the username or email already exists in the database
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return 'Username already exists!'
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            return 'Email already exists!'

        # Create a new user instance and add it to the database
        new_user = User(full_name=full_name, email=email, username=username, password=password)
        db.session.add(new_user)
        db.session.commit()

       # return 'Registration successful!'

    #return render_template('registration.html')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            # Store the user's ID in the session
            session['user_id'] = user.id
            # # Redirect the user to the home page
            # return redirect(url_for('home'))
            #if credentials_are_valid(request.form["username"], request.form["password"]):
            session["logged_in"] = True  # Set session variable to indicate user is logged in
            return redirect(url_for("HomePage"))  # Redirect to the restricted page
            # else:
            # return render_template("login.html", error="Invalid username or password")
        else:
            message = 'Invalid username or password'
            return redirect(url_for('login'))

    return render_template('login.html')



if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

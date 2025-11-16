

from flask import Flask, render_template, request, url_for, send_from_directory
import cv2 as cv
import keras
import numpy as np
import os 
from tensorflow.keras.models import load_model

app = Flask(__name__)

 # Load the model
model = load_model('moodi_new_model1.h5')

ALLOWED_EXTENSIONS = ['png','jpg','jpeg']

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXTENSIONS


## Transliterating to marathi
modi_to_marathi = {
    1: '\U00011600', 2: '\U00011601', 3: '\U00011602', 4: '\U00011603', 5: '\U00011604',
    6: '\U00011605', 7: '\U00011606', 8: '\U00011607', 9: '\U00011608', 10: '\U00011609',
    11: '\U0001160A', 12: '\U0001160B', 13: '\U0001160C', 14: '\U0001160D', 15: '\U0001160E',
    16: '\U0001160F', 17: '\U00011610', 18: '\U00011611', 19: '\U00011612', 20: '\U00011613',
    21: '\U00011614', 22: '\U00011615', 23: '\U00011616', 24: '\U00011617', 25: '\U00011618',
    26: '\U00011619', 27: '\U0001161A', 28: '\U0001161B', 29: '\U0001161C', 30: '\U0001161D',
    31: '\U0001161E', 32: '\U0001161F', 33: '\U00011620', 34: '\U00011621', 35: '\U00011622',
    36: '\U00011623', 37: '\U00011624', 38: '\U00011625', 39: '\U00011626', 40: '\U00011627',
    41: '\U00011628', 42: '\U00011629', 43: '\U0001162A', 44: '\U0001162B', 45: '\U0001162C',
    46: '\U0001162D'
}


## Creating upload folder for saving uploaded images
path = os.getcwd()

UPLOAD_FOLDER = os.path.join(path, 'uploads\\')

if not os.path.isdir(UPLOAD_FOLDER):
    os.mkdir(UPLOAD_FOLDER)
    
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


## Final Code for app
@app.route('/',methods=['GET'])
def HomePage():
    return render_template("upload.html")


@app.route('/basic')
def basic():
    return render_template("basic.html")

def predict_img(img_path):
    IMAGE_SIZE=32
    img = cv.imread(img_path, 0)
    #img = cv.resize(img, (32, 32))

    # Reshaping image for the model
    #img = img.reshape((1, 32, 32, 1)).astype('float32')

    # Normalizing the image between 0-1
    #img = img / 255

    img = img.resize((IMAGE_SIZE, IMAGE_SIZE))
    img = np.array(img)

    img = img.reshape(1, IMAGE_SIZE, IMAGE_SIZE, 3)
    img = img.astype('float32')
    img /= 255.0

    print('Image shape:', img.shape)

    result = model.predict(img)

    perc = np.amax(result)
    pred = np.argmax(result[0])

    # Retrieve the corresponding Modi script character
    recognized_character = modi_to_marathi[pred]
    
    # Return the recognized character and confidence
    return f"Recognized Character in Marathi Language : {recognized_character}", f" Confidence : {perc*100:.2f}"



@app.route('/prediction',methods=['GET','POST'])
def upload_page():
    if request.method=='POST':
        if 'file' not in request.files:
            return render_template("upload.html", msg='No File Selected!')
        
        file = request.files['file']
        
        if file.filename=='':
            return render_template("upload.html", msg='No File!')
        if file and allowed_file(file.filename):
            file.save(os.path.join(app.config['UPLOAD_FOLDER'],file.filename))
            
            img_src = os.path.join(app.config['UPLOAD_FOLDER'],file.filename)
            
            ans, confidence = predict_img(img_src)
            
            return render_template("upload.html", msg = "Character Recognition Completed!",
                                   answer = ans,
                                   confidence = confidence,
                                   user_image=file.filename)
            
        else:
            return render_template('upload.html')
        
@app.route("/uploads/<filename>")
def send_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)
        

if __name__=="__main__":
    # app.run(debug=True,use_reloader=False)
    app.run(debug=True)
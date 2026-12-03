import bcrypt
from flask import *
from flask_bcrypt import Bcrypt
from flask_mail import Mail
import yagmail
from werkzeug.utils import secure_filename
from yagmail import Client
import  pymysql
from datetime import date, datetime
import os


app = Flask(__name__)
app.secret_key = "pretend there a key here"
mail = Mail(app)
bcrypt = Bcrypt(app)
UPLOAD_FOLDER = 'static'
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

def databases():
    host = 'localhost'
    user = 'root'
    password = 'pretend there a password here'
    database= 'paint'

    conn = pymysql.connect (host=host, user=user, password=password, db=database)

    return conn


def updater():

    minimum = request.form.get("mindate")
    maximum = request.form.get("maxdate")

    dates = databases()
    cursor = dates.cursor()

    cursor.execute("UPDATE blocked SET MinDate=%s, MaxDate=%s WHERE DateID=1", (minimum, maximum))

    dates.commit()
    dates.close()

    return 0



def blocked():

    dates = databases()
    cursor = dates.cursor()

    cursor.execute("select MinDate, MaxDate from blocked")
    blocked_dates = cursor.fetchone()
    cursor.close()

    return blocked_dates[0], blocked_dates[1]

def fileUpload():

    description = request.form.get("description")
    name = request.form.get("filename")
    file = request.files.get("file")
    postion = request.form.get("update")

    filename = secure_filename(file.filename)
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    upload = databases()
    cursor = upload.cursor()

    cursor.execute("DELETE FROM FILES WHERE postion = (%s)" , postion)
    upload.commit()

    cursor.execute("INSERT INTO files (name, description, filename, postion) values (%s, %s, %s, %s) ",
                   (name, description, filename, postion))

    upload.commit()
    upload.close()



#
def mailcontent():

    fullname = request.form.get("FullName")
    email = request.form.get("Email")
    phone = request.form.get("Phone")
    area = request.form.getlist("paint")
    condition = request.form.getlist("condition")
    location = request.form.get("location")
    furniture = request.form.get("furniture")
    selected_date = request.form.get("AppointmentDate")
    text = request.form.get("info")

    email_context = {"fullname": fullname, "email": email, "phone": phone, "Paint": area, "condition": condition,
                     "location": location, "furniture": furniture, "AppointmentDate": selected_date, "info": text}

    return email_context

#
def sent (message):

    yag: Client = yagmail.SMTP("dummytestdev2@gmail.com",   "pretend there a password here")
    yag.send("dummytestdev2@gmail.com", 'Hello!', message)

    """

    yag.send(email,"client copy!",email_context)

    """

#
def account():

    user_email = request.form.get("Useremail")
    first_name =request.form.get("Firstname")
    last_name = request.form.get("Lastname")
    password = request.form.get("Password")
    hashed = bcrypt.generate_password_hash(password).decode("utf-8")


    acc = databases()
    cursor = acc.cursor()

    exist = cursor.execute("SELECT 1 FROM users WHERE email = %s LIMIT 1", (user_email,))


    if exist == 1:
        flash("This email already exists")
        acc.commit()
        acc.close()

        return redirect(url_for('creation'))
    else:
        cursor.execute("INSERT INTO users (first_name, last_name, email, password) values (%s, %s, %s, %s)",
                   (first_name, last_name, user_email, hashed))

        acc.commit()
        acc.close()

        return 0


def access():

    email = request.form.get("userMail")
    password = request.form.get("userPassword")

    acc = databases()
    cursor = acc.cursor()

    cursor.execute("SELECT password FROM users WHERE email = %s", (email,))

    hashed_password = cursor.fetchone()

    if hashed_password and bcrypt.check_password_hash(hashed_password[0], password):

        cursor.execute("SELECT usertype FROM users WHERE email = %s", (email,))
        usertype = cursor.fetchone()
        acc.close()
        flash("You have successfully logged in")
        return usertype[0], redirect(url_for('login'))

    acc.close()
    flash("Renter login information")
    return 0,redirect(url_for('login'))

def carousel():

    car = databases()
    cursor = car.cursor()
    cursor.execute("SELECT filename, postion FROM files ORDER BY postion ASC")
    location = cursor.fetchall()
    car.commit()
    car.close()


    image_1 = url_for('static', filename=location[0][0])
    image_2 = url_for('static', filename=location[1][0])
    image_3 = url_for('static', filename=location[2][0])

    img =  {"image_1":image_1 , "image_2": image_2, "image_3": image_3}

    return img


#
@app.route('/')
def home():
    return render_template('index.html')

#
@app.route("/client_request")
def client_request():

    return render_template('clientrequest.html')


#
@app.route("/client_request/questionnaire",methods=["GET", "POST"])
def questionnaire():

    if request.method == "GET":
        return render_template('questionnaire.html')

    elif request.method == "POST":

        context = mailcontent()

        sent(context)

        return render_template('Message.html', email_context=context)

    return render_template('questionnaire.html')


#
@app.route("/consultation")
def consultation():
    start, end = blocked()

    return render_template('consultation.html',start=start,end=end)


#
@app.route("/consultation/questionnaire",methods=["GET", "POST"])
def questionnaire_consultation():

    start, end = blocked()

    end_date = datetime.strptime(str(end), "%Y-%m-%d")
    begin_date = datetime.strptime(str(start), "%Y-%m-%d")

    formated_endDate = end_date.strftime("%m-%d-%Y")
    formated_startDate = begin_date.strftime("%m-%d-%Y")


    if request.method == "POST":

        selected_date = request.form.get("AppointmentDate")

        appointment_date = datetime.strptime(str(selected_date), "%Y-%m-%d")


        if end_date >= appointment_date >= begin_date:

            flash("can not select these dates")
            redirect(url_for('questionnaire_consultation'))
        else:
            context = mailcontent()
            sent(context)

            return render_template('Message.html', email_context=context)

    today = date.today().isoformat()
    return render_template('consultation_questionnaire.html', today=today, start=formated_startDate,
                           end=formated_endDate)

#
@app.route("/paint")
def paint():
    return render_template('paint.html')


#
@app.route("/Works")
def works():

    output = carousel()
    return render_template('Works.html', images=output)


#
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        temp = access()

        if temp[0] == "adimin":

            return redirect('tools')

        return render_template('login.html')

    return render_template('login.html')


#
@app.route("/login/creation", methods=["GET", "POST"])
def creation():

    if request.method == "POST":
        account()

    return render_template('creation.html')


#
@app.route("/tools", methods=["GET", "POST"])
def tools():

    if request.method == "POST":

        if "blockout" in request.form:
            updater()

        elif "carousel" in request.form:
            fileUpload()

    return render_template('Admin.html')


def main():

    app.run(debug=True )

main()


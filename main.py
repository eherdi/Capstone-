import bcrypt
from flask import *
from flask_bcrypt import Bcrypt
from flask_mail import Mail
import yagmail
from yagmail import Client
import  pymysql


app = Flask(__name__)
app.secret_key = "13459865"
mail = Mail(app)
bcrypt = Bcrypt(app)

def databases():
    host = 'localhost'
    user = 'root'
    password = 'pretend there a password here'
    database= 'paint'

    conn = pymysql.connect (host=host, user=user, password=password, db=database)

    return conn

#
def mailcontent():

    fullname = request.form.get("FullName")
    email = request.form.get("Email")
    phone = request.form.get("Phone")
    area = request.form.getlist("paint")
    condition = request.form.getlist("condition")
    location = request.form.get("location")
    furniture = request.form.get("furniture")
    date = request.form.get("AppointmentDate")
    text = request.form.get("info")

    email_context = {"fullname": fullname, "email": email, "phone": phone, "Paint": area, "condition": condition,
                     "location": location, "furniture": furniture, "AppointmentDate": date, "info": text}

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

    useremail = request.form.get("Useremail")
    first_name =request.form.get("Firstname")
    last_name = request.form.get("Lastname")
    password = request.form.get("Password")
    hashed = bcrypt.generate_password_hash(password).decode("utf-8")


    acc = databases()
    cursor = acc.cursor()

    exist = cursor.execute("SELECT 1 FROM users WHERE email = %s LIMIT 1", (useremail,))


    if exist == 1:
        flash("This email already exists")
        acc.commit()
        acc.close()

        return redirect(url_for('creation'))
    else:
        cursor.execute("INSERT INTO users (first_name, last_name, email, password) values (%s, %s, %s, %s)",
                   (first_name, last_name, useremail, hashed))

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

        acc.close()
        flash("You have successfully logged in")
        return redirect(url_for('login'))

    acc.close()
    flash("Renter login information")
    return redirect(url_for('login'))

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
    return render_template('consultation.html')


#
@app.route("/consultation/questionnaire",methods=["GET", "POST"])
def questionnaire_consultation():

    if request.method == "GET":
        return render_template('consultation_questionnaire.html' )
    elif request.method == "POST":

        context = mailcontent()

        sent(context)

        return render_template('Message.html', email_context=context)

    return render_template('questionnaire.html')
#
@app.route("/paint")
def paint():
    return render_template('paint.html')


#
@app.route("/Works")
def works():
    return render_template('Works.html')


#
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":

        return render_template('login.html')

    elif request.method == "POST":

        access()
        return render_template('login.html')



    return render_template('login.html')


#
@app.route("/login/creation", methods=["GET", "POST"])
def creation():

    if request.method == "GET":

        return render_template('creation.html')

    elif request.method == "POST":

        account()

    return render_template('creation.html')


def main():
    app.run(debug=True )



main()


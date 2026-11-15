from flask import *
from flask_mail import Mail
import yagmail
from flask_mysqldb import MySQL
from yagmail import Client
import MySQLdb



app = Flask(__name__)
mail = Mail(app)


app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'pretend there a password here'
app.config['MYSQL_DB'] = 'paint'

mysql = MySQL(app)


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

    email = request.form.get("Useremail")
    first_name =request.form.get("Firstname")
    last_name = request.form.get("Lastname")
    password = request.form.get("Password")

    return 0


def access():

    email = request.form.get("Useremail")
    password = request.form.get("password")

    return 0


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
@app.route("/login")
def login():
    return render_template('login.html')


#
@app.route("/login/creation")
def creation():

    if request.method == "GET":

        return render_template('creation.html')

    elif request.method == "POST":

        account()

    return render_template('creation.html')


def main():
    app.run(debug=True )



main()


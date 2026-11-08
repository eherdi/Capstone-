from flask import *
from flask_mail import Mail, Message
import yagmail
from yagmail import Client

app = Flask(__name__)
mail = Mail(app)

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

def sentmail(message):

    yag: Client = yagmail.SMTP("dummytestdev2@gmail.com",   "pretend there a password here")
    yag.send("dummytestdev2@gmail.com", 'Hello!', message)

    """

    yag.send(email,"client copy!",email_context)

    """
@app.route('/')
def home():
    return render_template('index.html')
@app.route("/client_request")
def client_request():

    return render_template('clientrequest.html')


@app.route("/client_request/questionnaire",methods=["GET", "POST"])
def questionnaire():
    if request.method == "GET":
        return render_template('questionnaire.html')

    elif request.method == "POST":

        context = mailcontent()

        sentmail(context)

        return render_template('Message.html', email_context=context)


@app.route("/consultation")
def consultation():
    return render_template('consultation.html')

@app.route("/consultation/questionnaire",methods=["GET", "POST"])
def questionnaire_consultation():

    if request.method == "GET":
        return render_template('consultation_questionnaire.html' )
    elif request.method == "POST":

        context = mailcontent()

        sentmail(context)

        return render_template('Message.html', email_context=context)



@app.route("/paint")
def paint():
    return render_template('paint.html')

@app.route("/Works")
def Works():
    return render_template('Works.html')



def main():
    app.run(debug=True)



main()


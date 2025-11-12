from flask import Flask, render_template, request, redirect, url_for, session
import random
import mysql.connector

# ------------------- FLASK SETUP -------------------
app = Flask(__name__)
app.secret_key = "secret123"

# ------------------- DATABASE CONNECTION -------------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",              # your MySQL username
    password="admin@123",  # replace with your MySQL password
    database="event_management"
)
cursor = conn.cursor(dictionary=True)
print("✅ Connected to MySQL database successfully!")


# ------------------- HOME -------------------
@app.route('/')
def home():
    return render_template('index.html')


# ------------------- SIGNUP -------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        confirm = request.form['confirm']

        if password != confirm:
            return "⚠️ Passwords do not match!"

        # Check if user already exists
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        if user:
            return "⚠️ User already exists! Please login."

        # Insert new user
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, password)
        )
        conn.commit()
        return redirect(url_for('login'))

    return render_template('signup.html')


# ------------------- LOGIN -------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    message = None

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if user:
            if user['password'] == password:
                session['user'] = {"email": user['email'], "name": user['name']}
                return redirect(url_for('predict'))
            else:
                message = "❌ Wrong password. Please try again."
        else:
            message = "⚠️ User not found. Please sign up first."

    return render_template('login.html', message=message)


# ------------------- LOGOUT -------------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))


# ------------------- EVENT PREDICTION -------------------
@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if 'user' not in session:
        return redirect(url_for('login'))

    user_email = session['user']['email']
    user_name = session['user']['name']

    if request.method == 'POST':
        event_name = request.form['event_type']
        location = request.form['location']
        guests = int(request.form['guests'])
        budget = float(request.form['budget'])

        predicted_cost = round(budget * random.uniform(0.9, 1.1), 2)
        predicted_attendance = int(guests * random.uniform(0.85, 0.95))

        # ✅ FIXED: match your MySQL 'events' table column names
        cursor.execute("""
            INSERT INTO events (event_name, location, description)
            VALUES (%s, %s, %s)
        """, (event_name, location, f"Predicted Cost: {predicted_cost}, Attendance: {predicted_attendance}"))
        conn.commit()

        plan = f"""
        <b>Event Type:</b> {event_name}<br>
        <b>Location:</b> {location}<br>
        <b>Suggested Plan:</b><br>
        - Book a medium-sized venue near {location}.<br>
        - Arrange catering for {guests} people.<br>
        - Use AI tools to optimize guest management and promotions.<br>
        - Focus on audience engagement through interactive sessions.<br>
        """

        return render_template(
            'result.html',
            user=user_name,
            event_type=event_name,
            predicted_cost=predicted_cost,
            predicted_attendance=predicted_attendance,
            plan=plan
        )

    return render_template('predict.html', user=user_name)


# ------------------- PROFILE PAGE -------------------
@app.route('/profile')
def profile():
    if 'user' not in session:
        return redirect(url_for('login'))

    user_name = session['user']['name']

    cursor.execute("SELECT * FROM events")
    events = cursor.fetchall()

    return render_template('profile.html', user_name=user_name, events=events)


# ------------------- EDIT PROFILE -------------------
@app.route('/edit_profile', methods=['GET', 'POST'])
def edit_profile():
    if 'user' not in session:
        return redirect(url_for('login'))

    user_email = session['user']['email']
    user_name = session['user']['name']
    message = ""

    if request.method == 'POST':
        new_name = request.form.get('name')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')

        if new_name.strip():
            cursor.execute("UPDATE users SET name = %s WHERE email = %s", (new_name, user_email))
            conn.commit()
            session['user']['name'] = new_name
            message += "✅ Name updated successfully! "

        if new_password:
            if new_password == confirm_password:
                cursor.execute("UPDATE users SET password = %s WHERE email = %s", (new_password, user_email))
                conn.commit()
                message += "🔐 Password updated successfully!"
            else:
                message = "❌ Passwords do not match!"

        return render_template('edit_profile.html', user_name=session['user']['name'], message=message)

    return render_template('edit_profile.html', user_name=user_name, message=message)


# ------------------- FEEDBACK -------------------
@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if 'user' not in session:
        return redirect(url_for('login'))

    user_name = session['user']['name']
    sentiment = None

    if request.method == 'POST':
        feedback_text = request.form['feedback'].lower()

        if any(word in feedback_text for word in ['good', 'great', 'awesome', 'love', 'helpful']):
            sentiment = "😊 Thanks for your positive feedback!"
        elif any(word in feedback_text for word in ['bad', 'poor', 'slow', 'error']):
            sentiment = "😔 Sorry! We'll work to improve your experience."
        else:
            sentiment = "👍 Thanks for sharing your thoughts!"

    return render_template('feedback.html', sentiment=sentiment, user=user_name)


# ------------------- CHATBOT -------------------
@app.route('/chatbot', methods=['GET', 'POST'])
def chatbot():
    if 'user' not in session:
        return redirect(url_for('login'))

    user_name = session['user']['name']
    reply = None

    if request.method == 'POST':
        message = request.form['message'].lower()

        if "hello" in message or "hi" in message:
            reply = f"Hey {user_name}! 👋 How can I assist you with your event today?"
        elif "predict" in message:
            reply = "To predict event details, go to the 'Event Prediction' page and fill the form!"
        elif "cost" in message:
            reply = "💰 Costs depend on guest count, venue, and event type — usually 90-110% of your budget."
        elif "feedback" in message:
            reply = "You can share your feedback anytime using the Feedback button!"
        elif "profile" in message:
            reply = "You can check your event history in the Profile section!"
        elif "bye" in message:
            reply = "Goodbye! 👋 Have a great day!"
        else:
            reply = "🤖 I'm still learning! Try asking about cost, prediction, profile, or feedback."

    return render_template('chatbot.html', reply=reply, user=user_name)


# ------------------- CONTACT -------------------
@app.route('/contact')
def contact():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('contact.html')


# ------------------- MAIN -------------------
if __name__ == "__main__":
    app.run(debug=True)

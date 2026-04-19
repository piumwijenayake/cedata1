from flask import Flask, request, jsonify, render_template
import json
import firebase_admin
from firebase_admin import credentials, db

# 🔥 Initialize Firebase
cred = credentials.Certificate('credentials.json')
firebase_admin.initialize_app(cred, {
    'databaseURL': "https://taplogs-9dccc-default-rtdb.firebaseio.com/"
})

# 🔥 Reference to node
ref = db.reference('tap_logs')

app = Flask(__name__)
#use as json
FILE_NAME = "tap_logs.txt"


# ✅ SAVE TAPS (called when button is clicked)
@app.route('/saveTaps', methods=['POST'])
def save_taps():
    data = request.json
    taps = data.get("taps", [])

    for tap in taps:
        record = {
            "tapSequenceNumber": tap["tapSequenceNumber"],
            "startTimestamp": tap["startTimestamp"],
            "endTimestamp": tap["endTimestamp"],
            "duration": tap["endTimestamp"] - tap["startTimestamp"],
            "interfaceType": tap["interfaceType"],
            "sessionId": tap["sessionId"],
            "device": tap["device"]
        }

        # 🔥 Save to Firebase
        ref.push(record)

        # (optional) Save to file
        with open(FILE_NAME, "a") as f:
            f.write(json.dumps(record) + "\n")

    return jsonify({"status": "saved to firebase"})



# ✅ RESULTS (READ FROM FIREBASE instead of file)
@app.route('/results')
def results():
    data = ref.get()

    android, pc = [], []
    feedback, nofeedback = [], []

    if data:
        for key, d in data.items():

            # Device grouping
            if d["device"] == "android":
                android.append(d["duration"])
            else:
                pc.append(d["duration"])

            # Interface grouping
            if d["interfaceType"] == "feedbackshown":
                feedback.append(d["duration"])
            else:
                nofeedback.append(d["duration"])

    def avg(arr):
        return sum(arr)/len(arr) if arr else 0

    return jsonify({
        "android_mean": avg(android),
        "pc_mean": avg(pc),
        "feedback_mean": avg(feedback),
        "nofeedback_mean": avg(nofeedback)
    })

@app.route('/')
def home():
    return render_template('index.html')
# ✅ RUN SERVER
if __name__ == "__main__":
    app.run(debug=True)
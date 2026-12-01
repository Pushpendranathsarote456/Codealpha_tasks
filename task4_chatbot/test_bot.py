from chatbot import ClinicBot

# (question, expected topic)
TESTS = [
    ("hello", "greeting"),
    ("hey there", "greeting"),
    ("i would like to book a doctor visit", "appointment_book"),
    ("how can i get a slot with a doctor", "appointment_book"),
    ("please cancel my booking", "appointment_cancel"),
    ("can i reschedule my visit", "appointment_cancel"),
    ("what time do you open", "timings"),
    ("are you open on sundays", "timings"),
    ("do you have a skin doctor dermatologist", "doctors"),
    ("which specialists do you have", "doctors"),
    ("how much is the consultation fee", "fees"),
    ("what do you charge for a visit", "fees"),
    ("where can i download my lab report", "reports"),
    ("is my blood test report ready", "reports"),
    ("do you take health insurance", "insurance"),
    ("is cashless available", "insurance"),
    ("what is the clinic address", "location"),
    ("where is the hospital located", "location"),
    ("i have severe chest pain", "emergency"),
    ("need an ambulance urgently", "emergency"),
    ("what is your phone number", "contact"),
    ("how do i email you", "contact"),
    ("full body health checkup package", "health_checkup"),
    ("thanks bye", "goodbye"),
]

bot = ClinicBot()
correct = 0

for text, expected in TESTS:
    tag, score = bot.predict(text)
    ok = tag == expected and score >= 0.30
    correct += ok
    if not ok:
        print(f"MISS: '{text}' -> {tag} ({score:.2f}), expected {expected}")

print(f"Accuracy: {correct}/{len(TESTS)} = {correct / len(TESTS):.0%}")
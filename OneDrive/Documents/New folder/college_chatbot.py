# ============================================================
# COLLEGE ENQUIRY CHATBOT
# Implementation of Regex, FSA, FST, CFG and Knowledge Base
# ============================================================

import re

# ============================================================
# 1. KNOWLEDGE BASE
# ============================================================

knowledgeBase = {

    "courses": [
        "CSE",
        "AIML",
        "Data Science",
        "Cyber Security"
    ],

    "eligibility":
        "Eligibility depends on the selected programme. "
        "Please check the current official college notification.",

    "admissions":
        "For admission dates and application procedures, "
        "please refer to the official college admission notification.",

    "courseInfo": {

        "AIML":
        "AIML (Artificial Intelligence and Machine Learning) "
        "combines artificial intelligence, machine learning "
        "and data-driven applications.",

        "CSE":
        "CSE (Computer Science and Engineering) focuses on "
        "programming, software development and computer systems.",

        "DATA SCIENCE":
        "Data Science focuses on data analysis, statistics, "
        "visualization and machine learning.",

        "CYBER SECURITY":
        "Cyber Security focuses on protecting computer systems, "
        "networks and information from cyber threats."
    },

    "college":
        "Welcome to our College Enquiry Chatbot! "
        "I can help you with courses, admissions and eligibility."
}


# ============================================================
# 2. REGEX - EXTRACTING INFORMATION
# ============================================================

def extractSlots(message):

    slots = {}

    # Extract student name
    name = re.search(
        r"\bmy name is\s+([a-z][a-z'-]*(?:\s+[a-z][a-z'-]*){0,2})",
        message,
        re.I
    )

    if name:
        slots["name"] = name.group(1).strip().title()

    # Extract phone number
    phone = re.search(
        r"\bphone\s*(?:is|:)?\s*(\d{10})\b",
        message,
        re.I
    )

    if phone:
        slots["phone"] = phone.group(1)

    # Extract qualification
    qualification = re.search(
        r"\b(12th|intermediate|diploma|bachelor|degree)\b",
        message,
        re.I
    )

    if qualification:
        slots["qualification"] = qualification.group(1).upper()

    # Extract course
    course = re.search(
        r"\b(AIML|CSE|Data Science|Cyber Security)\b",
        message,
        re.I
    )

    if course:
        course_name = course.group(1).upper()

        if course_name == "DATA SCIENCE":
            course_name = "DATA SCIENCE"

        slots["course"] = course_name

    return slots


# ============================================================
# 3. FSA - FINITE STATE AUTOMATON
# ============================================================

transitions = {

    "START": {
        "BEGIN": "ASK_NAME"
    },

    "ASK_NAME": {
        "NAME_RECEIVED": "ASK_QUALIFICATION",
        "SKIP": "ASK_QUALIFICATION"
    },

    "ASK_QUALIFICATION": {
        "QUALIFICATION_RECEIVED": "ASK_COURSE",
        "SKIP": "ASK_COURSE"
    },

    "ASK_COURSE": {
        "COURSE_RECEIVED": "DONE",
        "SKIP": "DONE"
    },

    "DONE": {
        "NEW_ENQUIRY": "START"
    }
}

currentState = "START"


def move(event):

    global currentState

    nextState = transitions.get(
        currentState, {}
    ).get(event)

    if nextState:
        currentState = nextState

    return currentState


def updateState(slots):

    global currentState

    if currentState == "START":
        move("BEGIN")

    if "name" in slots:
        move("NAME_RECEIVED")

    if "qualification" in slots:
        move("QUALIFICATION_RECEIVED")

    if "course" in slots:
        move("COURSE_RECEIVED")

    return currentState


# ============================================================
# 4. FST - FINITE STATE TRANSDUCER
# ============================================================

# Word mappings: surface form -> normalized representation

transducer = {

    "playing": "play + VERB + PROGRESSIVE",
    "played": "play + VERB + PAST",
    "plays": "play + VERB + PRESENT_3SG",

    "studying": "study + VERB + PROGRESSIVE",
    "studied": "study + VERB + PAST",
    "studies": "study + VERB + PRESENT_3SG",

    "applying": "apply + VERB + PROGRESSIVE",
    "applied": "apply + VERB + PAST",
    "applications": "application + NOUN + PLURAL",

    "admissions": "admission + NOUN + PLURAL",
    "courses": "course + NOUN + PLURAL"
}


def transduceWord(word):

    cleanWord = word.lower().strip(".,!?")

    return transducer.get(
        cleanWord,
        cleanWord + " + UNKNOWN"
    )


def normalizeMessage(message):

    words = message.lower().split()

    normalized = []

    for word in words:
        normalized.append(transduceWord(word))

    return normalized


# ============================================================
# 5. CFG - CONTEXT FREE GRAMMAR
# ============================================================

# Grammar productions:
#
# S -> NP VP
# NP -> PRONOUN
# VP -> WANT_PHRASE
# WANT_PHRASE -> WANT TO KNOW ABOUT COURSE TOPIC
# COURSE -> AIML | CSE | DATA SCIENCE | CYBER SECURITY
# TOPIC -> ADMISSIONS | COURSE_INFO
#
# This parser recognizes a small set of college enquiries.


def parseWithCFG(sentence):

    text = sentence.lower().strip()

    patterns = {

        "ADMISSIONS":
        r"\bi want to know about\s+"
        r"(aiml|cse|data science|cyber security)\s+"
        r"admissions?\b",

        "COURSE_INFO":
        r"\bi want to know about\s+"
        r"(aiml|cse|data science|cyber security)\s+"
        r"(?:course\s+)?(?:information|details|info)\b"
    }

    for topic, pattern in patterns.items():

        match = re.search(pattern, text, re.I)

        if match:

            return {
                "S": {
                    "NP": "I",
                    "VP": {
                        "WANT_PHRASE": {
                            "COURSE": match.group(1).upper(),
                            "TOPIC": topic
                        }
                    }
                }
            }

    return None


# ============================================================
# 6. RESPONSE RULES - IF THEN RESPONSE
# ============================================================

rules = [

    {
        "name": "GREETING",
        "priority": 100,

        "matches": lambda text, slots:
        bool(re.search(r"\b(hi|hello|hey)\b", text, re.I)),

        "respond": lambda slots:
        "Hello! Welcome to the College Enquiry Chatbot. "
        "How can I help you?"
    },

    {
        "name": "COURSE_LIST",
        "priority": 90,

        "matches": lambda text, slots:
        bool(re.search(
            r"\b(courses|programmes|branches|departments)\b",
            text,
            re.I
        )),

        "respond": lambda slots:
        "The available courses are: "
        + ", ".join(knowledgeBase["courses"])
    },

    {
        "name": "ELIGIBILITY",
        "priority": 80,

        "matches": lambda text, slots:
        bool(re.search(
            r"\b(eligibility|eligible|qualification)\b",
            text,
            re.I
        )),

        "respond": lambda slots:
        knowledgeBase["eligibility"]
    },

    {
        "name": "ADMISSIONS",
        "priority": 75,

        "matches": lambda text, slots:
        bool(re.search(
            r"\b(admission|admissions|apply|application)\b",
            text,
            re.I
        )),

        "respond": lambda slots:
        knowledgeBase["admissions"]
    },

    {
        "name": "COURSE_INFORMATION",
        "priority": 70,

        "matches": lambda text, slots:
        "course" in slots,

        "respond": lambda slots:
        knowledgeBase["courseInfo"].get(
            slots["course"],
            "Please ask about an available course."
        )
    },

    {
        "name": "STUDENT_NAME",
        "priority": 60,

        "matches": lambda text, slots:
        "name" in slots,

        "respond": lambda slots:
        "Nice to meet you, " + slots["name"] + "!"
    },

    {
        "name": "PHONE_NUMBER",
        "priority": 50,

        "matches": lambda text, slots:
        "phone" in slots,

        "respond": lambda slots:
        "Your phone number has been received."
    },

    {
        "name": "COLLEGE_INFORMATION",
        "priority": 40,

        "matches": lambda text, slots:
        bool(re.search(r"\bcollege\b", text, re.I)),

        "respond": lambda slots:
        knowledgeBase["college"]
    }

]

# Sort rules according to priority
rules.sort(
    key=lambda rule: rule["priority"],
    reverse=True
)


# ============================================================
# 7. INTEGRATED CHATBOT ENGINE
# ============================================================

def respondToUser(message):

    global currentState

    # Step 1: Extract information using Regex
    slots = extractSlots(message)

    # Step 2: Normalize words using FST
    normalizedTokens = normalizeMessage(message)

    # Step 3: Parse sentence using CFG
    parse = parseWithCFG(message)

    # Step 4: Update FSA state
    updateState(slots)

    # Step 5: Display extracted information
    if slots:
        print("\n[Extracted Information]", slots)

    # Step 6: Display CFG result
    if parse:
        print("[CFG Parse] Valid enquiry structure detected.")

    # Step 7: Display FSA state
    print("[FSA State]", currentState)

    # Step 8: Select the highest-priority matching rule
    for rule in rules:

        if rule["matches"](message, slots):

            print("[Matched Rule]", rule["name"])

            return rule["respond"](slots)

    # Step 9: Fallback response
    return (
        "Sorry, I did not understand your question. "
        "You can ask me about courses, AIML, admissions "
        "or eligibility."
    )


# ============================================================
# 8. TESTING THE CHATBOT
# ============================================================

print("=" * 55)
print("       COLLEGE ENQUIRY CHATBOT - TESTING")
print("=" * 55)

testMessages = [

    "Hello",

    "My name is Ravi",

    "What courses are available?",

    "Tell me about AIML",

    "What is the eligibility?",

    "I want to know about AIML admissions",

    "Tell me about CSE",

    "My phone is 9876543210",

    "I am studying Data Science",

    "Tell me about Cyber Security",

    "What is the weather today?",

    "Who is the Prime Minister?",

    "Tell me a joke",

    "What is cricket?",

    "Can you book a movie ticket?"
]

for i, message in enumerate(testMessages, 1):

    print("\n" + "-" * 55)

    print("TEST", i)
    print("USER:", message)

    response = respondToUser(message)

    print("BOT:", response)


# ============================================================
# 9. INTERACTIVE CHATBOT
# ============================================================

print("\n")
print("=" * 55)
print("       COLLEGE ENQUIRY CHATBOT")
print("=" * 55)

print("Bot: Hello! Welcome to the College Enquiry Chatbot.")
print("Bot: You can ask me about courses, AIML, admissions")
print("     and eligibility.")
print("Bot: Type 'exit' to stop the conversation.")

while True:

    userInput = input("\nYou: ")

    if userInput.lower().strip() in ["exit", "quit", "bye"]:

        print("Bot: Thank you for using the College Enquiry Chatbot!")
        break

    response = respondToUser(userInput)

    print("\nBot:", response)
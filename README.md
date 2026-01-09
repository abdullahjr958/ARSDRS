
# ARSDRS – Automated Requirement Smell Detection & Recommendation System

**ARSDRS** is a lightweight, NLP-based tool that automatically analyzes software requirement sentences and detects common **requirement smells**. The system helps improve requirement quality by identifying ambiguity, poor structure, and missing information, and by providing actionable recommendations.

This project was developed as part of the **Software Requirement Engineering** course at **Bahria University, Karachi Campus**.

---

## 🚀 Features

ARSDRS currently detects the following requirement smells:

* **Passive Voice Detection**
  Identifies requirements written in passive voice that may hide the responsible actor.

* **Vague / Subjective Terms Detection**
  Detects non-testable or subjective words such as *easily*, *good*, *strong*, *efficient*, etc.

* **Non-Atomic Requirements Detection**
  Flags requirements that describe multiple independent system actions in a single statement.

* **Missing System Action Detection**
  Checks whether a requirement clearly specifies what the system *shall*, *must*, or *should* do.

* **Automated Recommendations**
  Generates suggestions to rewrite unclear or low-quality requirements.

---

## 🧠 How It Works

1. The user enters a requirement sentence through the Streamlit interface.
2. The sentence is processed using **spaCy** for:

   * Tokenization
   * Part-of-speech tagging
   * Dependency parsing
3. Rule-based NLP detectors analyze the sentence for different smell categories.
4. Detected smells, explanations, and affected terms are displayed.
5. The system provides recommendations to improve clarity, testability, and quality.

The system is **fully rule-based**, and does not require training data or machine learning models.

---

## 🛠 Technologies Used

* **Python 3.9+**
* **spaCy** – Natural Language Processing
* **Streamlit** – Web-based user interface
* **Regex** – Pattern matching and rule support

---

## 📦 Project Structure
```
ARSDRS/
├── app.py
├── core/
│   ├── analyzer.py
│   ├── preprocess.py
│   └── recommendations.py
├── smells/
│   ├── passive_voice.py
│   ├── vague_verbs.py
│   ├── non_atomic.py
│   ├── missing_action.py
│   └── ambiguity.py
├── requirements.txt
└── README.md
```
---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository

git clone [https://github.com/abdullahjr958/ARSDRS.git](https://github.com/abdullahjr958/ARSDRS.git)

cd ARSDRS

### 2️⃣ (Optional) Create a Virtual Environment

python -m venv venv
venv\Scripts\activate

### 3️⃣ Install Dependencies

pip install -r requirements.txt

### 4️⃣ Download spaCy Language Model

python -m spacy download en_core_web_sm

---

## ▶️ Running the Application

streamlit run app.py

The application will open automatically in your default web browser.

---

## 🧪 Example Input

The system should easily allow the user to input a new transaction.

### Example Output

* Ambiguity detected (subjective term: *easily*)
* Missing system action detected
* Recommendations to improve requirement clarity

---

## 📸 Screenshots

<img width="1919" height="868" alt="Screenshot 2026-01-09 072443" src="https://github.com/user-attachments/assets/6c31a8ee-04a3-48ad-aa0b-3fa905ba6458" />
<img width="1919" height="862" alt="Screenshot 2026-01-09 073752" src="https://github.com/user-attachments/assets/f99c55a3-b481-4bc2-9cb1-4bb222452886" />

---

## 📚 Academic Context

This project is inspired by research and tools related to **requirements smells** and requirement quality analysis, including:

* Paska
* QuARS
* EARS (Easy Approach to Requirements Syntax)
* Rule-based NLP approaches for SRS analysis

The system emphasizes **explainability and linguistic rules**, making it suitable for educational use and early-stage requirements engineering.

Read more about Paska here: 
[Automated Smell Detection and Recommendation in Natural Language Requirements](https://arxiv.org/abs/2305.07097)

---

## 👤 Author

**Muhammad Abdullah**
Software Engineering Student
Bahria University, Karachi Campus

---

## 📄 License

This project is intended for **academic and educational purposes only**.


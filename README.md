# 📰 Fake News Detection Web App

Ek simple web app jo batata hai ki koi news **Fake** hai ya **Real** — powered by Machine Learning!

---

## 🖥️ Project Structure

```
fake news 11/
├── app.py              ← Flask backend (main server)
├── train_model.py      ← ML model training script
├── model.pkl           ← Trained ML model (already included)
├── vectorizer.pkl      ← TF-IDF vectorizer (already included)
├── requirements.txt    ← Python dependencies
├── templates/
│   └── index.html      ← Frontend HTML page
└── static/
    ├── style.css       ← Styling
    └── app.js          ← Frontend JavaScript
```

---

## ✅ Requirements

Pehle ye cheezein apne PC pe install honi chahiye:

- **Python 3.8 or above** → [Download here](https://www.python.org/downloads/)
- **pip** (Python ke saath automatically aata hai)

---

## 🚀 Step-by-Step Setup Guide

### Step 1 — Project Download Karo

GitHub se project download karo ya clone karo:

```bash
git clone https://github.com/Ashish05252/My-Project.git
```

Ya ZIP download karke extract karo.

---

### Step 2 — Project Folder Mein Jao

```bash
cd "My-Project"
```

---

### Step 3 — Virtual Environment Banao (Recommended)

```bash
python -m venv venv
```

Virtual environment activate karo:

- **Windows pe:**
  ```bash
  venv\Scripts\activate
  ```
- **Mac/Linux pe:**
  ```bash
  source venv/bin/activate
  ```

> ✅ Activate hone ke baad terminal mein `(venv)` dikhega.

---

### Step 4 — Dependencies Install Karo

```bash
pip install -r requirements.txt
```

> Ye command saari required libraries automatically install kar dega.

---

### Step 5 — App Chalao

```bash
python app.py
```

Terminal mein kuch aisa dikhega:

```
✅ Model and vectorizer loaded successfully.
 * Running on http://127.0.0.1:5000
```

---

### Step 6 — Browser Mein Open Karo

Browser open karo aur ye URL type karo:

```
http://127.0.0.1:5000
```

**🎉 App ready hai! Koi bhi news paste karo aur check karo ki wo Fake hai ya Real.**

---

## 🛑 App Band Karna

Terminal mein ye press karo:

```
Ctrl + C
```

---

## ❓ Common Problems & Solutions

| Problem | Solution |
|---|---|
| `python` command nahi mila | Python install karo from [python.org](https://www.python.org/downloads/) |
| `pip` command nahi chala | `python -m pip install -r requirements.txt` try karo |
| Port 5000 already in use | `app.py` mein port change karo: `app.run(port=5001)` |
| Module not found error | `pip install -r requirements.txt` dobara run karo |

---

## 👨‍💻 Tech Stack

| Technology | Use |
|---|---|
| Python + Flask | Backend / Server |
| Scikit-learn | Machine Learning Model |
| TF-IDF | Text Vectorization |
| HTML + CSS + JS | Frontend |

---

## 📬 Contact

**GitHub:** [Ashish05252](https://github.com/Ashish05252)

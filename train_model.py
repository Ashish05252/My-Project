"""
Fake News Detection - Model Training Script
===========================================
This script trains a TF-IDF + Logistic Regression classifier on a
synthetic balanced dataset and saves the model + vectorizer as .pkl files.

To use a real dataset:
  1. Download "Fake and real news dataset" from Kaggle:
     https://www.kaggle.com/datasets/clmentbisaillon/fake-and-real-news-dataset
  2. Place Fake.csv and True.csv in the project root.
  3. Uncomment the "Real dataset loading" section below.
"""

import pickle
import re
import string
import nltk
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# ---------------------------------------------------------------------------
# Download NLTK resources
# ---------------------------------------------------------------------------
nltk.download("stopwords", quiet=True)
nltk.download("punkt", quiet=True)
from nltk.corpus import stopwords

STOPWORDS = set(stopwords.words("english"))


# ---------------------------------------------------------------------------
# Text preprocessing
# ---------------------------------------------------------------------------
def preprocess(text: str) -> str:
    text = text.lower()
    text = re.sub(r"http\S+|www\S+", "", text)          # remove URLs
    text = re.sub(r"\d+", "", text)                       # remove digits
    text = text.translate(str.maketrans("", "", string.punctuation))
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOPWORDS and len(t) > 2]
    return " ".join(tokens)


# ---------------------------------------------------------------------------
# Dataset — Synthetic balanced corpus (works out-of-the-box, no download)
# ---------------------------------------------------------------------------
REAL_NEWS = [
    "Scientists at NASA confirm discovery of water ice on the moon surface using new satellite imaging technology.",
    "Federal Reserve raises interest rates by 25 basis points to combat inflation as economic data remains strong.",
    "World Health Organization releases updated guidelines for preventing respiratory infections in public spaces.",
    "New study published in Nature Medicine shows promising results for Alzheimer's disease treatment.",
    "United Nations Security Council meets to discuss ceasefire agreement in conflict-affected region.",
    "Apple reports record quarterly earnings driven by strong iPhone and services revenue growth.",
    "Climate scientists warn that Arctic ice is melting faster than previously predicted models suggested.",
    "US Senate passes bipartisan infrastructure bill allocating funds for roads, bridges, and broadband.",
    "Researchers develop new biodegradable plastic that decomposes within weeks rather than centuries.",
    "Stock markets rally as inflation data shows signs of cooling, boosting investor confidence.",
    "Major earthquake strikes coastal region, rescue teams deployed and emergency shelters established.",
    "Olympic committee announces new anti-doping measures ahead of international sporting competitions.",
    "Local government approves budget for construction of new schools in underserved neighborhoods.",
    "University researchers publish findings on the cognitive benefits of bilingual education.",
    "Energy companies announce plans to transition to renewable sources by end of the decade.",
    "International trade talks resume in Geneva aimed at reducing tariffs on agricultural products.",
    "City council votes to expand public transportation network to reduce traffic congestion.",
    "Medical researchers successfully test new vaccine candidate in early-stage clinical trials.",
    "Tech giants agree to new data privacy framework following months of regulatory negotiations.",
    "Astronomers detect unusual radio signals from distant galaxy, sparking further scientific investigation.",
    "Government releases annual report showing steady decline in violent crime across major cities.",
    "New legislation aims to strengthen consumer protection laws for online shopping transactions.",
    "Environmental agency reports significant improvement in air quality in urban areas this year.",
    "Scientists sequence genome of rare species, providing insights into evolutionary biology.",
    "Central bank maintains steady monetary policy amid mixed economic indicators in the region.",
    "Public health officials announce expanded vaccination program targeting vulnerable populations.",
    "Breakthrough in quantum computing brings researchers closer to practical real-world applications.",
    "International space station receives supply mission with new scientific research equipment.",
    "Supreme Court rules on landmark case regarding constitutional rights and digital privacy.",
    "Report shows significant growth in renewable energy adoption across developing nations.",
    "Election commission confirms voter turnout reached historic high in recent national elections.",
    "Consumer price index shows modest increase, within range targeted by monetary authorities.",
    "Nonprofit organizations collaborate to provide emergency relief following natural disaster.",
    "Pharmaceutical company receives regulatory approval for new treatment of rare genetic disorder.",
    "Research institution reports breakthrough in battery technology extending electric vehicle range.",
    "Government announces new initiative to address housing affordability in metropolitan areas.",
    "International humanitarian aid convoy reaches conflict zone delivering essential supplies.",
    "Scientists confirm that regular physical activity significantly reduces risk of chronic disease.",
    "New digital literacy program launched to help seniors navigate online services safely.",
    "Analysis shows economic recovery continues with unemployment falling to pre-pandemic levels.",
    "Historic peace agreement signed between neighboring nations after decades of border disputes.",
    "New satellite data provides clearest picture yet of deforestation rates in tropical regions.",
    "Central hospital system implements AI-assisted diagnostic tool to improve patient outcomes.",
    "International monetary fund revises global growth forecast upward following strong economic data.",
    "Researchers publish comprehensive study on mental health impacts of social media use.",
    "City launches new recycling initiative to reduce landfill waste by thirty percent.",
    "Scientists discover new species of deep-sea fish in unexplored region of Pacific Ocean.",
    "National education department announces curriculum updates to include digital skills training.",
    "Community health center opens in underserved rural area providing free primary care.",
    "Trade association reports surge in exports following new bilateral trade agreement ratification.",
]

FAKE_NEWS = [
    "Doctors HATE him! This one weird trick cures cancer overnight using kitchen spices.",
    "BREAKING: Government secretly microchipping citizens through mandatory flu vaccine injections.",
    "Scientists CONFIRM: Drinking bleach daily eliminates all viruses from your body permanently.",
    "EXPOSED: Moon landing was filmed in Hollywood studio, astronauts sworn to secrecy forever.",
    "SHOCKING: 5G towers are secretly controlling human minds according to leaked documents.",
    "Bill Gates admits to population control plan hidden inside global vaccination campaign.",
    "FBI whistleblower reveals Hillary Clinton runs underground lizard people network in Washington.",
    "ALERT: Chemtrails from airplanes are spraying toxic chemicals to make population docile.",
    "Scientists discover that Earth is actually flat and NASA has been lying for decades.",
    "EXPOSED: COVID-19 vaccines contain tracking nanobots that activate via smartphone signals.",
    "Miracle cure discovered: this ancient herb reverses aging and extends life by 100 years.",
    "Deep state operatives plotting to replace world leaders with robot clones next month.",
    "LEAKED: President secretly a time traveler sent from future to prevent alien invasion.",
    "Shocking new evidence proves that celebrities are all members of secret satanic cult.",
    "Water fluoridation is mass medication campaign designed to lower human intelligence levels.",
    "Anonymous insider reveals that elections have been rigged for the past fifty years.",
    "Doctors admit that sunscreen causes cancer and sunlight is the true cancer cure.",
    "Giant tunnels beneath major cities house secret underground government headquarters network.",
    "PROOF: Dinosaurs never existed, bones were planted by archaeologists to fool the public.",
    "Secret military technology can control weather, causing intentional floods and droughts.",
    "BOMBSHELL: NASA admits it faked Mars rover photos in Arizona desert facility.",
    "Alien spacecraft recovered in New Mexico contains technology that cures all diseases.",
    "World Economic Forum plans to eliminate ninety percent of global population by 2030.",
    "Sugar industry paid scientists to blame fat for heart disease in massive conspiracy.",
    "URGENT: New law will force all Americans to surrender guns within thirty days.",
    "Pharmaceutical companies suppress natural cures to keep patients dependent on drugs.",
    "George Soros funding radical groups to overthrow twenty governments simultaneously.",
    "Secret society controls every major world government from underground bunker in Switzerland.",
    "EXPOSED: Major news networks receive secret payments to broadcast propaganda daily.",
    "Mysterious substance found in tap water causes infertility in entire generation secretly.",
    "SHOCKING CONFESSION: Famous actor admits being recruited by government as mind control subject.",
    "Ancient prophecy predicts civilization collapse next month, elites already fled to bunkers.",
    "Scientists discover that cell phone radiation causes instant brain tumor development.",
    "LEAKED DOCUMENT: Government plan to fake alien invasion to establish world government.",
    "Miracle weight loss pill discovered and immediately suppressed by diet industry lobbyists.",
    "Shadow government installed secret president who makes all real decisions behind the scenes.",
    "REVEALED: Popular soft drink contains addictive substance designed to ensure repeat purchases.",
    "New evidence proves Shakespeare was actually a time traveler from twenty-first century.",
    "ALERT: Smart TVs are secretly recording all conversations and sending to government agencies.",
    "Scientists confirm that meditation can cure stage four cancer without any medication.",
    "BOMBSHELL REPORT: Banks have been secretly printing unlimited money for personal use.",
    "Elite families meet annually to select world leaders and plan global events in advance.",
    "Groundbreaking discovery proves that evolution is complete hoax fabricated by atheist scientists.",
    "URGENT WARNING: New currency system will eliminate all personal savings accounts immediately.",
    "Secret code hidden in national anthem reveals true identity of founding fathers conspirators.",
    "Scientist fired for discovering that vaccines cause autism in majority of children.",
    "EXPOSED: Chemists admit that sunscreen blocks vitamin D causing widespread vitamin deficiency.",
    "Underground laboratory discovered with evidence of human cloning experiments by government.",
    "BREAKING: Major city planning to ban all private car ownership within sixty days.",
    "Ancient manuscript reveals that powerful family has controlled world events for centuries.",
]

# ---------------------------------------------------------------------------
# OPTIONAL: Load real Kaggle dataset
# Uncomment and adapt if you have Fake.csv / True.csv downloaded
# ---------------------------------------------------------------------------
# fake_df = pd.read_csv("Fake.csv")[["text"]].assign(label=0)
# real_df = pd.read_csv("True.csv")[["text"]].assign(label=1)
# df = pd.concat([fake_df, real_df]).sample(frac=1, random_state=42).reset_index(drop=True)
# texts = df["text"].tolist()
# labels = df["label"].tolist()

# ---------------------------------------------------------------------------
# Build dataset from synthetic corpus
# ---------------------------------------------------------------------------
texts = REAL_NEWS + FAKE_NEWS
labels = [1] * len(REAL_NEWS) + [0] * len(FAKE_NEWS)   # 1 = Real, 0 = Fake

print(f"Dataset size: {len(texts)} samples  (Real: {sum(labels)}, Fake: {len(labels)-sum(labels)})")

# ---------------------------------------------------------------------------
# Preprocess
# ---------------------------------------------------------------------------
print("Preprocessing text...")
processed = [preprocess(t) for t in texts]

# ---------------------------------------------------------------------------
# Train / test split
# ---------------------------------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    processed, labels, test_size=0.2, random_state=42, stratify=labels
)

# ---------------------------------------------------------------------------
# Vectorize
# ---------------------------------------------------------------------------
print("Fitting TF-IDF vectorizer...")
vectorizer = TfidfVectorizer(
    max_features=10000,
    ngram_range=(1, 2),
    min_df=1,
    sublinear_tf=True,
)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec  = vectorizer.transform(X_test)

# ---------------------------------------------------------------------------
# Train model
# ---------------------------------------------------------------------------
print("Training Logistic Regression model...")
model = LogisticRegression(
    max_iter=1000,
    C=5.0,
    solver="lbfgs",
    random_state=42,
)
model.fit(X_train_vec, y_train)

# ---------------------------------------------------------------------------
# Evaluate
# ---------------------------------------------------------------------------
y_pred = model.predict(X_test_vec)
acc = accuracy_score(y_test, y_pred)
print(f"\nTest Accuracy: {acc:.2%}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=["Fake", "Real"]))

# ---------------------------------------------------------------------------
# Save artefacts
# ---------------------------------------------------------------------------
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

with open("vectorizer.pkl", "wb") as f:
    pickle.dump(vectorizer, f)

print("\n[OK] model.pkl and vectorizer.pkl saved successfully!")

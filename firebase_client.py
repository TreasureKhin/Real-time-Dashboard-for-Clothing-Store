import firebase_admin
from firebase_admin import credentials, firestore

# Load your Firebase Service Account JSON
cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)

# Firestore client
db = firestore.client()

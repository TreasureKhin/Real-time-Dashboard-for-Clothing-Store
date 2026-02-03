from firebase_client import db
import random

def generate_sample_value():
    # Simulate realistic customer demand scores (0.0–1.0)
    return round(random.uniform(0.1, 0.9), 4)

def add_sample_entries(n=5):
    for i in range(n):
        doc_id = f"sample_{random.randint(1000, 9999)}"
        value = generate_sample_value()
        db.collection("forcing_terms").document(doc_id).set({
            "forcing_term": value
        })
        print(f"Added sample: {doc_id} → {value}")

if __name__ == "__main__":
    add_sample_entries(10)

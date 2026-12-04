from flask import Flask, jsonify
from blockchainlab2 import Blockchain

app = Flask(__name__)
fake = Blockchain()

for _ in range(5):
    fake.mine("attacker")

# Sfałszowanie danych w bloku 2 BEZ ponownego wykonania Proof of Work
fake.chain[1]["transactions"][0]["amount"] = 1000

@app.get("/chain")
def chain():
    # Węzeł kłamie na temat długości łańcucha
    return jsonify({"chain": fake.chain, "length": 999}), 200

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003)
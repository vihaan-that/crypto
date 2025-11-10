Bitcoin secp256k1 demo (testnet) — README

Files:
- `btc_keys.py` — generate secp256k1 keypair (coincurve) and derive testnet addresses (P2PKH and P2WPKH/bech32).
- `btc_sign_tx.py` — create a simple transaction skeleton, compute a double-SHA256 digest, sign with ECDSA (secp256k1), and verify signature.

Prerequisites
- Python 3.11
- In the project venv, install requirements:
  ```bash
  source .venv/bin/activate
  pip install -r requirements.txt
  pip install coincurve ecdsa
  ```

Notes & safety
- These scripts are for demonstration only. They do not construct fully-valid spendable Bitcoin transactions.
- Do NOT use real/private mainnet keys or fund real addresses when experimenting. Use testnet or ephemeral keys.
- The signature produced here demonstrates ECDSA over secp256k1, not the full Bitcoin sighash/sign flow for complex scripts.

Examples
- Generate keys and addresses:
  ```bash
  python3 btc_keys.py
  ```

- Create and sign a demo tx skeleton (prints signature and verification result):
  ```bash
  python3 btc_sign_tx.py
  ```

If you want me to expand this into a full PSBT-based signing flow or to integrate with a testnet node/faucet, tell me and I can add it.

secp256k1 vs NIST curves (practical differences)
------------------------------------------------
- Curve equation & parameters: secp256k1 is a Koblitz curve defined by y^2 = x^3 + 7 over a prime field; NIST curves (P-256, P-384) are Weierstrass curves with different parameters chosen by NIST.
- Implementation & performance: secp256k1 is chosen and optimized heavily in Bitcoin ecosystem; many libraries (libsecp256k1) implement fast, constant-time routines and specialized scalar multiplication methods (endomorphism) that speed up operations. NIST curves are widely supported and have hardware/standard library support.
- Interoperability: NIST curves are standardized in many protocols (TLS, X.509). secp256k1 is widely used in cryptocurrencies (Bitcoin, Ethereum uses secp256k1 for account keys) but less common in standard PKI.
- Trust and origins: NIST curve parameter generation processes have been scrutinized; some users prefer curves with more transparent generation (e.g., Curve25519). secp256k1 parameters are simple (no unexplained seeds) and are considered trustworthy by the crypto community.

Where secp256k1 is used
-----------------------
- Bitcoin (signing transactions, addresses derived from public keys)
- Many blockchain projects (Ethereum uses secp256k1 for account keys, others use variants)
- Crypto libraries focused on blockchain often include optimized secp256k1 implementations (libsecp256k1)


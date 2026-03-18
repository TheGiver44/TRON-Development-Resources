# TRON Developer Resource Guide (Extensive)

This is a **start-here, go-build** guide for TRON development: environment setup, network basics, tooling, APIs, smart contracts, and debugging workflows. It is written to get a new dev productive immediately.

If you want the repo-specific quickstart (venv + running scripts), see `TRON/README.md`.

---

## 1) TRON concepts you need (fast but accurate)

- **Addresses**
  - TRON addresses are commonly shown as **base58** strings starting with `T...`
  - Many tools also use a **hex** representation (`41...`) internally
- **TRX vs “SUN”**
  - TRX is the native coin
  - **SUN** is the smallest unit (like wei): \(1 \text{ TRX} = 1,000,000 \text{ SUN}\)
- **Bandwidth & Energy**
  - TRON uses resource models (Bandwidth/Energy) instead of pure gas the way Ethereum does
  - Transactions can fail or become expensive if resources are insufficient
- **TRC-20**
  - TRON’s fungible token standard (similar to ERC-20)
- **Nodes / APIs**
  - You generally connect via:
    - **TronGrid** (hosted endpoints + REST API + API keys)
    - your own node / third-party node provider

---

## 2) Networks, testnets, and endpoints

### Mainnet

- **TronGrid mainnet**: `https://api.trongrid.io`

### Nile testnet (recommended)

- **TronGrid Nile**: `https://nile.trongrid.io`

Nile is the practical default for testing deployments and transactions without risking real funds.

---

## 3) Tooling choices (what to use when)

### Python (this repo): TronPy

Use **TronPy** when you want:

- simple account generation
- signing and sending transactions
- interacting with TRC-20 contracts from Python
- integrating with bots/services quickly

Docs: `https://tronpy.readthedocs.io/`

### JavaScript: TronWeb

Use **TronWeb** when you want:

- frontend / browser integrations
- interacting with wallets like **TronLink**
- JS/TS service tooling

Docs hub: `https://developers.tron.network/`

### Explorers & debugging

- **Tronscan**: transaction/account inspection and contract reads
- **Contract ABI decoding**: use TronScan + tool-specific decoders

---

## 4) TronGrid (provider + REST API) essentials

TronGrid provides:

- **RPC-like** node access for libraries (TronPy/TronWeb)
- **REST endpoints** for convenient data queries (events, accounts, etc.)

### API keys

TronGrid often requires an API key for reasonable rate limits.

- Header name: `TRON-PRO-API-KEY`
- Never commit the key; store it in env vars (e.g. `TRONGRID_API_KEY`)

TronGrid docs:

- `https://developers.tron.network/docs/trongrid`
- Faucet page (also where you’ll see developer onboarding): `https://www.trongrid.io/faucet`

---

## 5) Minimal “first day” TRON tasks

### Task A: create a wallet

TronPy:

```python
from tronpy.keys import PrivateKey

pk = PrivateKey.random()
print("address:", pk.public_key.to_base58check_address())
print("private_key_hex:", pk.hex())
```

### Task B: fund your wallet on Nile

Steps:

- switch your endpoint to `https://nile.trongrid.io`
- request test TRX from a Nile faucet
- verify the incoming transfer on an explorer

Faucets vary over time; start here:

- `https://www.trongrid.io/faucet`

### Task C: query TRX balance

```python
from tronpy import Tron
from tronpy.providers import HTTPProvider

client = Tron(provider=HTTPProvider("https://nile.trongrid.io"))
balance_trx = client.get_account_balance("T...base58...")
print(balance_trx)
```

### Task D: interact with a TRC-20 contract

High-level steps:

- get the TRC-20 contract address (base58)
- load contract with ABI (or use known TRC-20 ABI)
- call `balanceOf(address)` / `decimals()` / `symbol()`
- for transfers, ensure you understand Bandwidth/Energy costs and signing

---

## 6) Smart contract development on TRON (practical overview)

TRON smart contracts are EVM-like but with TRON-specific tooling and resource models.

### Recommended path (for most developers)

- **Write Solidity**
- **Compile**
- **Deploy to Nile**
- **Verify and test on TronScan**
- **Integrate with TronWeb/TronPy**

### Tooling you’ll encounter

- **TronBox**: TRON-focused dev framework (Truffle-like)
- **TronWeb**: deploy + interact via JS
- **ABI + bytecode**: same concept as EVM networks

The official docs hub is the best starting point:

- `https://developers.tron.network/`

---

## 7) Events, logs, and indexing (how to actually monitor activity)

You have three common approaches:

### A) TronGrid REST events endpoint (simplest)

Example pattern:

- GET `/v1/contracts/{contract}/events`
- optionally filter by event name / block ranges (depends on endpoint capabilities)

In this repo, both `TRON/testbot_tron_exp.py` and `TRON/testbot_tron.py` experiment with this approach.

### B) Library-level event subscriptions (TronWeb/TronPy)

Better for:

- live monitoring
- structured decoding

### C) External indexers

Best for:

- historical queries
- analytics
- reliable backfills

---

## 8) Wallets and signing (what’s safe)

### TronLink

Great for:

- manual testing
- dapp integration
- user custody (browser extension / mobile)

### Server-side signing (bots/services)

If you sign transactions in Python:

- do not hardcode keys
- use env var injection + secret storage (Keychain, vault, or a secure secret manager)
- consider “hot wallet” limits and operational controls

**Rule of thumb:** keep *small operational balances* in hot wallets; move treasury funds elsewhere.

---

## 9) Common pitfalls and how to avoid them

- **Base58 vs hex address confusion**
  - Confirm what your tool expects (TronPy typically accepts base58 in higher-level APIs)
- **Decimals**
  - TRC-20 transfers use integer amounts; convert using `decimals()`
- **Resources**
  - Transactions may fail if Bandwidth/Energy is insufficient; understand staking/freezing and fee behaviors
- **Rate limits**
  - TronGrid endpoints can rate limit; add retries and backoff for production monitors
- **Telegram bot library mismatch**
  - Legacy `Updater` scripts require `python-telegram-bot==13.x`; v20+ is a different API

---

## 10) Recommended learning sequence (2–3 hours to competence)

- **Read**: TRON “connect to network” docs
- **Do**: create wallet, fund on Nile, read balance
- **Do**: read TRC-20 `symbol/decimals/balanceOf`
- **Do**: submit a small transfer on Nile
- **Do**: deploy a minimal Solidity contract to Nile, call a function, read events

---

## 11) Repo-specific notes (what to fix before using in production)

The current scripts in `TRON/` are POCs. Before production use:

- move provider URL / API key / Telegram token / private key to env vars
- add structured logging and error handling
- add retry/backoff for HTTP calls
- create a reusable module (suggested name: `TRON/tron.py`) for:
  - `Tron(...)` client setup
  - network selection (mainnet vs Nile)
  - key loading (never from source control)

---

## 12) Handy links (start here)

- **TRON developer portal**: `https://developers.tron.network/`
- **Connect to the TRON network**: `https://developers.tron.network/docs/connect-to-the-tron-network`
- **TronGrid docs**: `https://developers.tron.network/docs/trongrid`
- **TronPy docs**: `https://tronpy.readthedocs.io/`
- **TronGrid faucet / onboarding**: `https://www.trongrid.io/faucet`


# TRON Development (Quickstart)

This folder contains **experimental TRON scripts** using:

- **TronPy** (`tronpy`) for client/wallet/contract interaction
- **TronGrid** (HTTP API / RPC) as the default provider
- **Telegram bot** experiments (older `python-telegram-bot` "Updater" style)

If you’re new to TRON, start here, then jump to `RESOURCE_GUIDE.md` for the full ecosystem map.

---

## What’s in this folder

- `testbot_tron_exp.py`: Telegram bot POC (wallet create/sync, balance check, event polling via TronGrid REST)
- `testbot_tron.py`: Contract/event interaction POC (SunSwap / router ABI experiments, TronGrid event fetch)

There is **no `tron.py` in the repo yet**. In the guide below, “`tron.py`” refers to a recommended *local helper module* you can create (optional) to centralize client setup and keep scripts clean.

---

## Prereqs

- Python 3.9+ (3.10+ recommended)
- A TRON RPC provider (TronGrid is simplest to start)
- (Optional) Telegram bot token if you run Telegram flows

**Security note:** Do **not** hardcode private keys, API keys, or bot tokens in code. Use environment variables + a `.env` file that is **never committed**.

---

## Setup: virtual environment (macOS / Linux)

From repo root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Install the repo’s base deps, plus TRON-specific deps:

```bash
pip install -r requirements.txt
pip install tronpy
```

### Telegram dependency (only if you run `testbot_tron_exp.py`)

The TRON Telegram scripts use the *legacy* `Updater` API, which corresponds to older `python-telegram-bot` versions.

```bash
pip install "python-telegram-bot==13.15"
```

If you prefer modern `python-telegram-bot` (v20+), you’ll need to update the scripts to the new Application/async API first.

---

## Environment variables

Create a local `.env` (do not commit):

```bash
TRON_NETWORK=mainnet
TRONGRID_API_KEY=replace_me
TRON_FULLNODE_URL=https://api.trongrid.io

# Only if you run the telegram bot experiment
TELEGRAM_BOT_TOKEN=replace_me

# Only if you’re signing tx locally (never commit)
TRON_PRIVATE_KEY_HEX=replace_me
```

**Recommended endpoints**

- **Mainnet**: `https://api.trongrid.io`
- **Nile testnet**: `https://nile.trongrid.io`

---

## Recommended local helper: `TRON/tron.py`

Create `TRON/tron.py` to avoid repeating provider setup across scripts. Example:

```python
import os
from tronpy import Tron
from tronpy.providers import HTTPProvider


def tron_client() -> Tron:
    fullnode = os.environ.get("TRON_FULLNODE_URL", "https://api.trongrid.io")
    api_key = os.environ.get("TRONGRID_API_KEY")
    provider = HTTPProvider(fullnode, api_key=api_key) if api_key else HTTPProvider(fullnode)
    return Tron(provider=provider)
```

Then in scripts:

```python
from TRON.tron import tron_client

client = tron_client()
```

---

## Quickstart workflows (copy/paste)

### 1) Generate a wallet (TronPy)

```bash
python -c "from tronpy.keys import PrivateKey; pk=PrivateKey.random(); print('address=', pk.public_key.to_base58check_address()); print('private_key_hex=', pk.hex())"
```

### 2) Check TRX balance

```bash
python - <<'PY'
import os
from tronpy import Tron
from tronpy.providers import HTTPProvider

addr = os.environ["TRON_ADDRESS_BASE58"]
fullnode = os.environ.get("TRON_FULLNODE_URL", "https://api.trongrid.io")
api_key = os.environ.get("TRONGRID_API_KEY")

client = Tron(provider=HTTPProvider(fullnode, api_key=api_key) if api_key else HTTPProvider(fullnode))
print(client.get_account_balance(addr), "TRX")
PY
```

### 3) Fetch recent contract events (TronGrid REST)

```bash
python - <<'PY'
import os, requests

contract = os.environ["TRON_CONTRACT_BASE58"]
api_key = os.environ.get("TRONGRID_API_KEY")
base = os.environ.get("TRON_FULLNODE_URL", "https://api.trongrid.io").rstrip("/")

url = f"{base}/v1/contracts/{contract}/events"
headers = {"TRON-PRO-API-KEY": api_key} if api_key else {}
r = requests.get(url, headers=headers, timeout=30)
r.raise_for_status()
data = r.json().get("data", [])
print("events:", len(data))
print(data[0] if data else "no events")
PY
```

---

## Running the TRON scripts in this repo

### `testbot_tron.py`

This is currently a scratchpad for:

- instantiating contracts
- querying events
- experimenting with SunSwap-style routers

Run:

```bash
python TRON/testbot_tron.py
```

### `testbot_tron_exp.py` (Telegram bot POC)

Install `python-telegram-bot==13.15`, set `TELEGRAM_BOT_TOKEN`, then:

```bash
python TRON/testbot_tron_exp.py
```

---

## Demo assets (screenshot + .mov)

This repo already includes a demo screenshot and recording:

![TRON demo screenshot](screenshot.png)

Demo video: `demo.mov`

If you want to organize assets into a subfolder later, move these into `TRON/assets/` and update the paths.

---

## Sun Launch Pad / SunPump ABI notes (from `testbot_tron.py`)

The current POC script includes embedded ABIs and addresses for:

- **Sun Launch Pad Proxy**
  - Address: `TTfvyrAz86hbZk5iDpKD78pqLGgi8C7AAw`
  - ABI var: `sun_launch_pad_proxy_abi`
- **SunPump Swap Router**
  - Address: `TZFs5ch1R1C4mmjwrrmZqeqbUgGpxY1yWB`
  - ABI var: `sun_pump_swap_router_abi`

You can use these with TronPy’s `client.get_contract(address)` + `contract.abi = ...` pattern (see `TRON/testbot_tron.py`).

---

## Troubleshooting

- **403/401 from TronGrid**: your `TRONGRID_API_KEY` is missing/invalid or rate-limited.
- **Event query returns empty**: contract may have no recent events on that endpoint; try Nile testnet vs mainnet, confirm contract address base58, and confirm the event exists.
- **`python-telegram-bot` errors**: your installed version likely doesn’t match the legacy `Updater` API; use `python-telegram-bot==13.15` for the current scripts.


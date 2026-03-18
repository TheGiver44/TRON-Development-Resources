import os
import requests
from tronpy import Tron
from tronpy.keys import PrivateKey
from tronpy.providers import HTTPProvider
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters
import json 


# Initialize Tron Client
fullnode_url = os.environ.get("TRON_FULLNODE_URL", "https://api.trongrid.io")
trongrid_api_key = os.environ.get("TRONGRID_API_KEY")
client = Tron(
    provider=HTTPProvider(fullnode_url, api_key=trongrid_api_key) if trongrid_api_key else HTTPProvider(fullnode_url)
)

# Telegram Bot Token
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')

# Initialize Telegram bot
if not TELEGRAM_TOKEN:
    raise RuntimeError("Missing TELEGRAM_BOT_TOKEN environment variable.")
updater = Updater(TELEGRAM_TOKEN, use_context=True)
dispatcher = updater.dispatcher

# Command to start the bot
def start(update, context):
    update.message.reply_text("Welcome to TronBot! You can create a wallet, check balances, and more.")

# Command to create a new Tron wallet
def create_wallet(update, context):
    private_key = PrivateKey.random()
    public_key = private_key.public_key.to_base58check_address()
    private_key_hex = private_key.hex()
    
    context.user_data['private_key'] = private_key_hex
    context.user_data['public_key'] = public_key
    
    update.message.reply_text(f"New Tron Wallet created!\nPublic Address: {public_key}\nPrivate Key (save this!): {private_key_hex}")

# Command to sync an existing Tron wallet
def sync_wallet(update, context):
    if len(context.args) != 2:
        update.message.reply_text("Please provide both your private key and public address in this format: /sync_wallet <private_key> <public_address>")
        return
    
    private_key = context.args[0]
    public_address = context.args[1]

    try:
        PrivateKey(bytes.fromhex(private_key))  # Validate private key format
        context.user_data['private_key'] = private_key
        context.user_data['public_key'] = public_address
        update.message.reply_text(f"Wallet synced successfully!\nPublic Address: {public_address}")
    except Exception as e:
        update.message.reply_text(f"Error syncing wallet: {str(e)}")

# Command to check the balance of a Tron wallet
def check_balance(update, context):
    if 'public_key' not in context.user_data:
        update.message.reply_text("Please create a wallet first using /create_wallet.")
        return
    
    public_key = context.user_data['public_key']
    try:
        balance = client.get_account_balance(public_key)
        update.message.reply_text(f'TRX Balance for {public_key}: {balance} TRX')
    except Exception as e:
        update.message.reply_text(f"Error fetching balance: {str(e)}")

def monitor_tokens(update, context):
    print("Monitoring tokens...")
    
    if 'public_key' not in context.user_data:
        update.message.reply_text("Please create or sync a wallet first using /create_wallet or /sync_wallet.")
        return

    contract_address = 'TXk8rQSAvPvBBNtqSoY6nCfsXWCSSpTVQF'  # The contract address to monitor

    def fetch_and_notify_events(contract_address):
        base = os.environ.get("TRON_FULLNODE_URL", "https://api.trongrid.io").rstrip("/")
        url = f"{base}/v1/contracts/{contract_address}/events"
        api_key = os.environ.get("TRONGRID_API_KEY")
        headers = {"TRON-PRO-API-KEY": api_key} if api_key else {}

        response = requests.get(url, headers=headers, timeout=30)
        
        if response.status_code == 200:
            events = response.json()["data"]
            print(f"Fetched {len(events)} events:")
            
            for event in events:
                print("Event data:", event)  # Debug: Print the full event data to inspect
                
                try:
                    # Accessing the correct fields for NewExchange event
                    token_address = event['result'].get('token', 'N/A')
                    exchange_address = event['result'].get('exchange', 'N/A')
                    print(f"NewExchange Event - Token: {token_address}, Exchange: {exchange_address}")
                    update.message.reply_text(
                        f"NewExchange Event - Token: {token_address}, Exchange: {exchange_address}"
                    )
                except KeyError as e:
                    print(f"Missing expected key: {str(e)} in event {event}")
                except Exception as e:
                    print(f"Error processing event: {str(e)}")
        else:
            update.message.reply_text(f"Failed to fetch events: {response.status_code} - {response.text}")

    try:
        fetch_and_notify_events(contract_address)
    
    except Exception as e:
        update.message.reply_text(f"Error monitoring tokens: {str(e)}")


# Command to help the user
def help_command(update, context):
    update.message.reply_text("""
    Available Commands:
    /start - Start the bot
    /create_wallet - Create a new Tron wallet
    /check_balance - Check the balance of your Tron wallet
    """)

# Add command handlers to dispatcher
dispatcher.add_handler(CommandHandler("start", start))
dispatcher.add_handler(CommandHandler("create_wallet", create_wallet))
dispatcher.add_handler(CommandHandler("check_balance", check_balance))
dispatcher.add_handler(CommandHandler("help", help_command))
dispatcher.add_handler(CommandHandler("monitor_tokens", monitor_tokens))
dispatcher.add_handler(CommandHandler("sync_wallet", sync_wallet))



# Start the bot
if __name__ == '__main__':
    updater.start_polling()
    updater.idle()


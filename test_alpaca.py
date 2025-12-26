from alpaca.trading.client import TradingClient
from alpaca.trading.requests import GetAccountActivitiesRequest
from alpaca.trading.enums import ActivityType

# === 1. PUT YOUR KEYS HERE (for now) ===
API_KEY = "YOUR_API_KEY_ID"
SECRET_KEY = "YOUR_API_SECRET_KEY"

# === 2. Create a trading client in PAPER mode ===
trading_client = TradingClient(API_KEY, SECRET_KEY, paper=True)

# === 3. Fetch and print basic account info ===
account = trading_client.get_account()

print("Account ID      :", account.id)
print("Account status  :", account.status)
print("Buying power    :", account.buying_power)
print("Portfolio value :", account.portfolio_value)

# === 4. (Optional) show last few account activities (if any) ===
request = GetAccountActivitiesRequest(activity_types=[ActivityType.FILL])
activities = trading_client.get_account_activities(request)

print("\nRecent fills (paper):")
for act in activities[:5]:
    print(act)


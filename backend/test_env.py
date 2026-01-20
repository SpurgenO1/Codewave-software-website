from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

print("Testing .env file...")
print("=" * 40)

# Check if variables are loaded
variables = ['SECRET_KEY', 'DEBUG', 'PORT', 'DATABASE_PATH']

for var in variables:
    value = os.getenv(var)
    if value:
        print(f"✅ {var} = {value}")
    else:
        print(f"❌ {var} is not set")

print("=" * 40)
print("If you see ✅ above, .env is in correct location!")
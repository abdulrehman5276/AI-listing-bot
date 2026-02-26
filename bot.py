"""
Daraz AI Auto-Lister
--------------------
AI controls EVERYTHING: navigation, clicks, dropdowns, category search, typing.
Uses Gemini via Google AI Studio (Free).

HOW TO GET A FREE API KEY (30 seconds):
  1. Go to: https://aistudio.google.com/apikey
  2. Click "Create API Key"
  3. Copy the key and paste it below as GOOGLE_API_KEY

RUN: python bot.py
EDIT PRODUCTS: products.py
"""

import asyncio
import os

from browser_use import Agent, Browser, ChatGoogle
from products import PRODUCTS

# ==========================================================================
# PASTE YOUR GOOGLE API KEY HERE
# Get one free at: https://aistudio.google.com/apikey
# ==========================================================================
GOOGLE_API_KEY = "AIzaSyBWxqGGp4UGR06BLekrpxHmJkv1frQUbS8"

# Config
CHROME_PROFILE = "Profile 6"   # Your logged-in Chrome profile
HEADLESS       = False          # Set True for background mode
SUBMIT         = False          # True = publish product. False = fill & stop for review.

ADD_PRODUCT_URL = "https://sellercenter.daraz.pk/apps/home/new"


# ==========================================================================
def build_task(product: dict) -> str:
    submit_line = (
        "When all fields are filled, click the Submit button to publish."
        if SUBMIT else
        "Do NOT click Submit. Stop after filling all fields so I can review."
    )
    return f"""
You are an AI assistant in Daraz Seller Center.
You are already logged in. Start at the Home page: {ADD_PRODUCT_URL}

Complete ALL of these steps in order:

STEP 1: Navigate to the "Add Product" page. Look for a 'Products' menu on the left and click 'Add Products'.

STEP 2 - Fill Product Name:
  Type exactly: {product['name']}

STEP 3 - Select Category:
  Click the category field / "Select Category" button
  Search for: {product['category']}
  Click the best matching result

STEP 4 - Select Brand:
  Click the brand field / "Please select Brand"
  Search for: {product['brand']}
  Click the matching option

STEP 5 - Fill Description:
  Find the description box and type: {product['description']}

STEP 6 - Set Price:
  Find the Sale Price field and type: {product['price']}

STEP 7 - Set Stock:
  Find the Stock or Quantity field and type: {product['stock']}

STEP 8 - Set Weight:
  Find the Weight field and type: {product['weight_kg']}

STEP 9 - Set Warranty:
  Find the Warranty Type dropdown
  Select: No Warranty

STEP 10 - {submit_line}

IMPORTANT RULES:
- Scroll down if a field is not visible
- Click dropdowns BEFORE selecting values
- Fill every mandatory field (marked with red star)
- If a popup or modal appears, interact with it to select the value
""".strip()


# ==========================================================================
async def list_product(product: dict) -> None:
    print(f"\n{'='*55}")
    print(f"  Listing: {product['name']}")
    print(f"{'='*55}")

    llm = ChatGoogle(
        model   = "gemini-2.0-flash",
        api_key = GOOGLE_API_KEY,
    )

    try:
        browser = Browser.from_system_chrome(
            profile_directory = CHROME_PROFILE,
            headless          = HEADLESS,
        )
    except Exception as e:
        print(f"  Using explicit Chrome path (auto-detect failed: {e})")
        from browser_use.browser import BrowserSession
        browser = BrowserSession(
            executable_path   = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            user_data_dir     = os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data"),
            profile_directory = CHROME_PROFILE,
            headless          = HEADLESS,
        )

    agent = Agent(
        task                 = build_task(product),
        llm                  = llm,
        browser              = browser,
        max_actions_per_step = 3,
    )

    try:
        await agent.run(max_steps=35)
        print(f"\n  [DONE] {product['name']}")
    except Exception as exc:
        print(f"\n  [ERROR] {exc}")
    finally:
        try:
            await browser.kill()
        except Exception:
            pass


# ==========================================================================
async def main() -> None:
    # Check API key is set
    if GOOGLE_API_KEY == "PASTE_YOUR_API_KEY_HERE" or not GOOGLE_API_KEY:
        print("\n" + "!"*55)
        print("  ERROR: No API key set!")
        print("  Get a FREE key at: https://aistudio.google.com/apikey")
        print("  Then paste it in bot.py on the GOOGLE_API_KEY line.")
        print("!"*55 + "\n")
        return

    print("\n" + "="*55)
    print("  DARAZ AI AUTO-LISTER")
    print("  AI: Gemini 2.0 Flash  |  Browser: Chrome (logged in)")
    print("="*55)
    print(f"\n  Products: {len(PRODUCTS)}")
    for i, p in enumerate(PRODUCTS, 1):
        print(f"    {i}. {p['name']}  --  PKR {p['price']}")
    print(f"\n  Mode: {'PUBLISH (will submit!)' if SUBMIT else 'REVIEW (no submit)'}")
    print(f"\n  Close Chrome if it is open, then press ENTER to start...")
    input()

    for i, product in enumerate(PRODUCTS):
        if i > 0:
            print(f"\n  Pausing 20s before next product...")
            await asyncio.sleep(20)
        await list_product(product)

    print("\n" + "="*55)
    print("  All done! Check Daraz Seller Center.")
    print("="*55 + "\n")


if __name__ == "__main__":
    asyncio.run(main())

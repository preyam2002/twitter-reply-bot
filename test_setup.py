import asyncio
import os
from playwright.async_api import async_playwright
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

async def test_setup():
    print("--- Diagnostic Test ---")
    
    # 1. Check API Key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "YOUR_ACTUAL_API_KEY_HERE":
        print("[FAIL] Gemini API Key is missing or default in .env")
        print("       Please edit .env and add your key.")
    else:
        print(f"[PASS] Gemini API Key found: {api_key[:4]}...{api_key[-4:]}")
        
        # 2. Test Gemini API
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content("Hello, are you working?")
            print(f"[PASS] Gemini API Response: {response.text}")
        except Exception as e:
            print(f"[FAIL] Gemini API Error: {e}")

    # 3. Test Playwright Browser
    try:
        async with async_playwright() as p:
            print("[INFO] Launching Chromium (Headless)...")
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto("https://google.com")
            title = await page.title()
            print(f"[PASS] Browser launched successfully. Page Title: {title}")
            await browser.close()
    except Exception as e:
        print(f"[FAIL] Playwright Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_setup())

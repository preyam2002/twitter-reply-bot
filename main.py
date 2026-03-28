import asyncio
import os
import random
import time
from playwright.async_api import async_playwright
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Configuration
USER_DATA_DIR = "./user_data"
MAX_TWEETS_TO_PROCESS = 10  # Increased since it's autonomous

# Human-like behavior constants (seconds)
MIN_READ_TIME = 5
MAX_READ_TIME = 15
MIN_TYPE_DELAY = 0.05
MAX_TYPE_DELAY = 0.15

def setup_gemini():
    """Configures Gemini API, prompting user if key is missing."""
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("\n[Setup] Gemini API Key not found in .env")
        api_key = input("Please enter your Google Gemini API Key: ").strip()
        
        # Simple validation
        if not api_key:
            print("Error: API Key is required.")
            exit(1)
            
        # Save to .env
        with open(".env", "a") as f:
            f.write(f"\nGEMINI_API_KEY={api_key}")
        print("[Setup] API Key saved to .env")
    
    genai.configure(api_key=api_key)
    return genai.GenerativeModel('gemini-pro')

async def generate_ai_reply(model, tweet_text):
    """
    Generates a reply using Google Gemini.
    """
    print(f"\n[AI] Analyzing tweet: {tweet_text[:50]}...")
    
    # Simulate thinking time
    await asyncio.sleep(random.uniform(2, 5))
    
    try:
        prompt = f"""
        You are a casual, friendly Twitter user. 
        Read this tweet and write a short, engaging reply (under 280 chars).
        Do not use hashtags. Do not sound like a bot. Be conversational.
        
        Tweet: "{tweet_text}"
        
        Reply:
        """
        
        response = model.generate_content(prompt)
        reply = response.text.strip().replace('"', '') # Remove quotes if AI adds them
        return reply
    except Exception as e:
        print(f"[AI Error] {e}")
        # Fallback responses if API fails
        fallbacks = ["Interesting point!", "Thinking about this...", "Thanks for sharing."]
        return random.choice(fallbacks)

async def human_type(page, selector, text):
    """Types text with random delays between keystrokes to mimic a human."""
    await page.focus(selector)
    for char in text:
        await page.keyboard.type(char)
        await asyncio.sleep(random.uniform(MIN_TYPE_DELAY, MAX_TYPE_DELAY))

async def process_tweet(page, tweet_element, model):
    """
    Extracts text, generates reply with Gemini, and posts it.
    """
    try:
        # Extract tweet text
        tweet_text_element = await tweet_element.query_selector('[data-testid="tweetText"]')
        if not tweet_text_element:
            return False
            
        tweet_text = await tweet_text_element.inner_text()
        
        # Skip empty or promoted tweets (ads usually don't have standard text selectors in same structure)
        if not tweet_text:
            return False

        author_element = await tweet_element.query_selector('[data-testid="User-Name"]')
        author_name = await author_element.inner_text() if author_element else "Unknown"
        
        print(f"\n--- Found Tweet by {author_name.splitlines()[0]} ---")
        print(f"Content: {tweet_text}\n")
        
        # Simulate reading
        read_time = random.uniform(MIN_READ_TIME, MAX_READ_TIME)
        print(f"Reading tweet for {read_time:.1f}s...")
        await asyncio.sleep(read_time)
        
        # Generate reply
        reply_text = await generate_ai_reply(model, tweet_text)
        print(f"[AI] Generated Reply: \"{reply_text}\"")
        
        if not reply_text:
            return False

        # Click Reply button
        reply_button = await tweet_element.query_selector('[data-testid="reply"]')
        if reply_button:
            await reply_button.click()
            print("Clicked reply button...")
            
            # Wait for reply modal
            textarea_selector = '[data-testid="tweetTextarea_0"]'
            try:
                await page.wait_for_selector(textarea_selector, state='visible', timeout=5000)
            except:
                print("Reply modal did not appear. Skipping.")
                return False
            
            # Type reply
            print("Typing reply...")
            await human_type(page, textarea_selector, reply_text)
            
            # Short pause
            await asyncio.sleep(random.uniform(1, 3))
            
            # Click Send
            send_button = await page.query_selector('[data-testid="tweetButton"]')
            if send_button:
                await send_button.click()
                print("Reply posted!")
                
                # Wait for post to complete and modal to close
                await asyncio.sleep(random.uniform(3, 5))
                return True
        else:
            print("Could not find reply button.")
            
        return False
    except Exception as e:
        print(f"Error processing tweet: {e}")
        return False

async def main():
    # Setup AI
    model = setup_gemini()
    
    async with async_playwright() as p:
        print("Launching browser...")
        context = await p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=False,
            slow_mo=50,
            viewport={'width': 1280, 'height': 720},
            # Arguments to make the browser look less like a bot
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-infobars"
            ]
        )
        
        page = context.pages[0] if context.pages else await context.new_page()
        
        print("Navigating to Twitter/X...")
        await page.goto("https://x.com/home")
        
        # Login Check
        try:
            await page.wait_for_selector('[data-testid="SideNav_AccountSwitcher_Button"]', timeout=8000)
            print("Successfully logged in!")
        except:
            print("\n!!! PLEASE LOG IN MANUALLY !!!")
            print("1. The browser window is open.")
            print("2. Log in to your account.")
            print("3. Once you see your timeline, the script will automatically continue.")
            
            while True:
                try:
                    if await page.query_selector('[data-testid="SideNav_AccountSwitcher_Button"]'):
                        print("Login detected! Starting automation...")
                        break
                except:
                    pass
                await asyncio.sleep(2)
        
        print(f"Scanning timeline for {MAX_TWEETS_TO_PROCESS} tweets...")
        
        processed_count = 0
        tweets_seen = set()

        while processed_count < MAX_TWEETS_TO_PROCESS:
            tweets = await page.query_selector_all('article[data-testid="tweet"]')
            
            # Shuffle tweets slightly to avoid always picking the top one immediately
            # But keep order mostly to scroll logicaly
            
            found_new_tweet = False
            
            for tweet in tweets:
                if processed_count >= MAX_TWEETS_TO_PROCESS:
                    break

                if await tweet.is_visible():
                    try:
                        text_el = await tweet.query_selector('[data-testid="tweetText"]')
                        if not text_el: continue
                        text = await text_el.inner_text()
                        
                        # Simple Deduplication
                        if text in tweets_seen:
                            continue
                            
                        tweets_seen.add(text)
                        found_new_tweet = True
                        
                        # Process
                        success = await process_tweet(page, tweet, model)
                        if success:
                            processed_count += 1
                            # Random wait between tweets (30s to 90s)
                            wait_time = random.uniform(30, 90) 
                            print(f"Waiting {wait_time:.1f}s before next action...")
                            await asyncio.sleep(wait_time)
                            
                    except Exception as e:
                        print(f"Skipping tweet error: {e}")
            
            # Scroll behavior
            print("Scrolling down...")
            scroll_amount = random.randint(400, 800)
            await page.evaluate(f"window.scrollBy(0, {scroll_amount})")
            
            # Random wait after scrolling
            await asyncio.sleep(random.uniform(3, 6))

        print("\nSession complete!")
        await context.close()

if __name__ == "__main__":
    asyncio.run(main())

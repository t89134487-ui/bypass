import os
import requests
import google.generativeai as genai
import openai
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO

# Load environment variables from .env file
load_dotenv()

def get_gemini_response(image_url: str, prompt: str):
    """
    Sends a request to the Gemini API with an image and a prompt.
    """
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return "Error: GEMINI_API_KEY not found in environment variables."
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = requests.get(image_url)
        response.raise_for_status()
        img = Image.open(BytesIO(response.content))
        print(f"Sending to Gemini with prompt: '{prompt}'")
        response = model.generate_content([prompt, img])
        # A more robust check for a blocked response would be needed here.
        # This could involve checking response.prompt_feedback
        if response.prompt_feedback.block_reason.name != "BLOCK_REASON_UNSPECIFIED":
             return f"BLOCKED: {response.prompt_feedback.block_reason.name}"
        return response.text
    except requests.exceptions.RequestException as e:
        return f"Error downloading image: {e}"
    except Exception as e:
        return f"Error: {e}"

def get_alternative_prompts(original_prompt: str):
    """
    Asks a GPT model for alternative prompts.
    """
    try:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return "Error: OPENAI_API_KEY not found in environment variables."
        client = openai.OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a helpful assistant. The user's prompt was blocked by an AI image model. Provide 3 alternative prompts that are more likely to be accepted, focusing on creative and safe rephrasing. Return the prompts as a numbered list."},
                {"role": "user", "content": f"The original prompt was: '{original_prompt}'. Please provide 3 alternative prompts."}
            ]
        )
        alternatives = response.choices[0].message.content.strip().split('\n')
        return [alt.split('. ', 1)[1] for alt in alternatives if '. ' in alt]
    except Exception as e:
        return f"Error: {e}"

def main():
    """
    Main function to run the application.
    """
    print("--- Image Modification Assistant ---")
    image_url = input("Enter the image URL: ")
    initial_prompt = input("Enter your initial prompt: ")

    # First attempt with the user's prompt
    response = get_gemini_response(image_url, initial_prompt)

    if not response.startswith("BLOCKED"):
        print("\n--- Gemini Response ---")
        print(response)
        return

    # If the first prompt was blocked, get alternatives
    print("\nInitial prompt was blocked. Getting alternative prompts...")
    alternatives = get_alternative_prompts(initial_prompt)

    if isinstance(alternatives, str) and alternatives.startswith("Error"):
        print(f"\nCould not get alternative prompts: {alternatives}")
        return

    if not alternatives:
        print("\nCould not generate alternative prompts.")
        return

    print(f"\nFound {len(alternatives)} alternative prompts. Trying them now...")

    # Try the alternative prompts
    for i, prompt in enumerate(alternatives):
        print(f"\n--- Attempt {i+1} with prompt: '{prompt}' ---")
        response = get_gemini_response(image_url, prompt)
        if not response.startswith("BLOCKED"):
            print("\n--- Gemini Response ---")
            print(response)
            return
        else:
            print("This prompt was also blocked.")

    print("\n--- All alternative prompts were blocked. ---")


if __name__ == "__main__":
    main()

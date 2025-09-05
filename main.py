import os
import requests
from google import genai
from google.genai import types
from google.genai import errors
import openai
from dotenv import load_dotenv
from io import BytesIO
import mimetypes

# Load environment variables from .env file
load_dotenv()

def get_gemini_response(image_url: str, prompt: str):
    """
    Sends a request to the Gemini API with an image and a prompt using the google-genai library.
    """
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return "Error: GEMINI_API_KEY not found in environment variables."

        client = genai.Client(api_key=api_key)

        # Download the image from the URL
        response = requests.get(image_url)
        response.raise_for_status()

        # Get the mime type
        content_type = response.headers.get('content-type')
        if content_type:
            mime_type = content_type.split(';')[0]
        else:
            # Guess mime type from URL if not in headers
            mime_type, _ = mimetypes.guess_type(image_url)
            if mime_type is None:
                # Default to jpeg if all else fails
                mime_type = 'image/jpeg'

        image_bytes = BytesIO(response.content).read()
        image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)

        print(f"Sending to Gemini with prompt: '{prompt}'")
        # Using a model that supports vision, as per the new library's docs
        model = 'gemini-1.5-flash'
        response = client.models.generate_content(
            model=model,
            contents=[prompt, image_part]
        )

        # Based on the new library, a blocked prompt might not raise an error
        # but return a response with no text. We'll check for that.
        if response.text:
            return response.text
        else:
            # This is an assumption. A more robust check might be needed.
            # Looking for safety ratings in the response would be better.
            # Example: if response.candidates[0].finish_reason == 'SAFETY':
            return "BLOCKED: The prompt was blocked for safety reasons."

    except requests.exceptions.RequestException as e:
        return f"Error downloading image: {e}"
    except errors.APIError as e:
        return f"Error from Gemini API: {e}"
    except Exception as e:
        return f"An error occurred: {e}"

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

    if not (isinstance(response, str) and response.startswith("BLOCKED")):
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
        if not (isinstance(response, str) and response.startswith("BLOCKED")):
            print("\n--- Gemini Response ---")
            print(response)
            return
        else:
            print("This prompt was also blocked.")

    print("\n--- All alternative prompts were blocked. ---")


if __name__ == "__main__":
    main()

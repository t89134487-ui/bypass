# Image Modification Assistant

This Python script helps you modify images using Google's Gemini Pro Vision model. If the initial prompt is blocked due to safety filters, the script will use OpenAI's GPT-4 to generate alternative, safer prompts and retry the request.

## Features

- **Image Modification:** Send an image URL and a prompt to the Gemini Pro Vision model to get a modified version (or a description, in this implementation).
- **Censorship Bypass:** If a prompt is blocked, the script automatically generates alternative prompts using GPT-4 to find a phrase that is acceptable to the model.
- **Iterative Process:** The script will try multiple alternative prompts until one is successful.
- **Environment-based Configuration:** API keys are managed securely using a `.env` file.

## Requirements

The following Python libraries are required:

- `google-genai`
- `openai`
- `python-dotenv`
- `requests`
- `Pillow`

You can install all the requirements by running:
```bash
pip install -r requirements.txt
```

## Setup

1.  **Download the files:**
    Download `main.py` and `requirements.txt` into a directory on your computer.

2.  **Install dependencies:**
    Open a terminal in the directory where you saved the files and run the following command to install the necessary libraries:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Create a `.env` file:**
    In the same directory, create a file named `.env` and add your API keys like this:
    ```
    GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
    OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
    ```
    Replace `"YOUR_GEMINI_API_KEY"` and `"YOUR_OPENAI_API_KEY"` with your actual API keys.

## Usage

Once you have completed the setup, you can run the script from your terminal. You need to provide the image URL and the prompt as command-line arguments.

Example:
```bash
python main.py --image-url "https://www.google.com/images/branding/googlelogo/1x/googlelogo_color_272x92dp.png" --prompt "describe this image"
```

### Arguments

- `--image-url`: (Required) The URL of the image you want to process.
- `--prompt`: (Required) The initial prompt for the image modification.

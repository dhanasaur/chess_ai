import os
from huggingface_hub import InferenceClient

# Ensure HF_TOKEN is set
if "HF_TOKEN" not in os.environ:
    print("Warning: HF_TOKEN environment variable is not set.")
    # You might want to load from .env here if you have one
    # from dotenv import load_dotenv
    # load_dotenv()

try:
    client = InferenceClient(
        provider="fal-ai",
        api_key=os.environ.get("HF_TOKEN"),
    )

    print("Generating image...")
    # output is a PIL.Image object
    image = client.text_to_image(
        "Astronaut riding a horse",
        model="Tongyi-MAI/Z-Image",
    )
    
    output_file = "astronaut.png"
    image.save(output_file)
    print(f"Image saved to {output_file}")

except Exception as e:
    print(f"An error occurred: {e}")

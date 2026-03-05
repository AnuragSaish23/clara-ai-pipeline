import os
from dotenv import load_dotenv
from google import genai
import sys

def transcribe():
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found in .env")
        sys.exit(1)
        
    client = genai.Client(api_key=api_key)
    
    audio_path = "audio1975518882.m4a"
    print(f"Uploading {audio_path} to Gemini...")
    
    # Upload the audio file
    uploaded_file = client.files.upload(file=audio_path)
    print("Upload complete. Generating transcript...")
    
    # Generate content
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=[
            uploaded_file,
            "Please provide a highly accurate, verbatim transcript of this audio recording. This is a customer onboarding call for an AI receptionist service. Important details like business hours, routing logic, and emergency definitions are discussed. Format it clearly, separating different speakers."
        ]
    )
    
    # Save the output
    out_path = "Onboarding_Transcript.txt"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(response.text)
        
    print(f"Transcription saved to {out_path}!")

if __name__ == "__main__":
    transcribe()

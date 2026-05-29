from google import genai

def model(prompt):
    client = genai.Client()

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=str(prompt)
    )
    return response.text 

# print(model("hi how are u"))
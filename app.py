from flask import Flask, render_template_string, request
import os
import requests
from dotenv import load_dotenv

def load_env_vars():
    load_dotenv()
    openrouter_api_key = os.getenv('OPENROUTER_API_KEY')
    stability_api_key = os.getenv('STABILITY_API_KEY')
    if not openrouter_api_key or not stability_api_key:
        raise ValueError('API keys not found in .env file.')
    return openrouter_api_key, stability_api_key

def refine_prompt(prompt, openrouter_api_key):
    url = 'https://openrouter.ai/api/v1/chat/completions'
    headers = {
        'Authorization': f'Bearer {openrouter_api_key}',
        'Content-Type': 'application/json'
    }
    data = {
        "model": "openai/gpt-3.5-turbo",
        "messages": [
            {"role": "system", "content": "Refine the following prompt for image generation."},
            {"role": "user", "content": prompt}
        ]
    }
    response = requests.post(url, json=data, headers=headers)
    print('OpenRouter API response:', response.text)  # Debug print
    if response.status_code == 200:
        resp_json = response.json()
        choices = resp_json.get('choices', [])
        if choices and 'message' in choices[0]:
            return choices[0]['message'].get('content', prompt)
        return prompt
    else:
        return f'OpenRouter API error: {response.status_code}\n{response.text}'

def generate_image(prompt, stability_api_key):
    engine_id = "stable-diffusion-xl-1024-v1-0"
    url = f'https://api.stability.ai/v1/generation/{engine_id}/text-to-image'
    headers = {
        'Authorization': f'Bearer {stability_api_key}',
        'Content-Type': 'application/json'
    }
    data = {
        'text_prompts': [ {'text': prompt} ],
        'cfg_scale': 7,
        'clip_guidance_preset': 'FAST_BLUE',
        'height': 1024,
        'width': 1024,
        'samples': 1,
        'steps': 30
    }
    response = requests.post(url, json=data, headers=headers)
    print('Stability API response:', response.text)  # Debug print
    if response.status_code == 200:
        try:
            resp_json = response.json()
            # Stability API returns images as base64 in 'artifacts' list
            artifacts = resp_json.get('artifacts', [])
            if artifacts and 'base64' in artifacts[0]:
                img_b64 = artifacts[0]['base64']
                return {'img_b64': img_b64}
            else:
                return 'No image data found in response.'
        except Exception as e:
            return f'Error parsing Stability response: {e}\nRaw: {response.text}'
    else:
        return f'Stability API error: {response.status_code}\n{response.text}'
    print('Stability API response:', response.text)  # Debug print
    if response.status_code == 200:
        try:
            # This is a placeholder. Adjust to handle actual image data from API.
            return 'Image generated successfully! (Handle image data here)'
        except Exception as e:
            return f'Error parsing Stability response: {e}\nRaw: {response.text}'
    else:
        return f'Stability API error: {response.status_code}\n{response.text}'

app = Flask(__name__)

HTML = '''
<!doctype html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Image Generator</title>
    <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@700&family=Roboto:wght@400;500&display=swap" rel="stylesheet">
    <style>
        body {
            background: linear-gradient(135deg, #0f2027 0%, #2c5364 100%);
            min-height: 100vh;
            margin: 0;
            font-family: 'Roboto', Arial, sans-serif;
            color: #e0e6ed;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .container {
            background: rgba(20, 30, 48, 0.95);
            border-radius: 24px;
            box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
            padding: 40px 32px 32px 32px;
            max-width: 480px;
            width: 100%;
            text-align: center;
            border: 1.5px solid #2d9cdb33;
        }
        h2 {
            font-family: 'Orbitron', Arial, sans-serif;
            font-size: 2.2rem;
            letter-spacing: 2px;
            color: #00fff7;
            margin-bottom: 18px;
            text-shadow: 0 0 8px #00fff7cc;
        }
        label {
            font-size: 1.1rem;
            color: #b2becd;
        }
        input[type="text"] {
            width: 90%;
            padding: 10px 12px;
            margin: 16px 0 20px 0;
            border: none;
            border-radius: 8px;
            font-size: 1rem;
            background: #232b3a;
            color: #e0e6ed;
            box-shadow: 0 2px 8px #00fff733;
            outline: none;
            transition: box-shadow 0.2s;
        }
        input[type="text"]:focus {
            box-shadow: 0 0 0 2px #00fff7;
        }
        input[type="submit"] {
            background: linear-gradient(90deg, #00fff7 0%, #2d9cdb 100%);
            color: #181f2a;
            font-weight: 600;
            border: none;
            border-radius: 8px;
            padding: 10px 28px;
            font-size: 1.1rem;
            cursor: pointer;
            margin-bottom: 18px;
            box-shadow: 0 2px 8px #00fff733;
            transition: background 0.2s, color 0.2s;
        }
        input[type="submit"]:hover {
            background: linear-gradient(90deg, #2d9cdb 0%, #00fff7 100%);
            color: #0f2027;
        }
        .result-block {
            background: #232b3a;
            border-radius: 12px;
            padding: 18px 12px;
            margin-top: 18px;
            margin-bottom: 18px;
            color: #e0e6ed;
            font-size: 1.05rem;
            word-break: break-word;
            box-shadow: 0 2px 8px #00fff733;
        }
        .ai-image {
            margin: 18px auto 10px auto;
            display: block;
            max-width: 100%;
            max-height: 340px;
            border-radius: 16px;
            box-shadow: 0 4px 24px #00fff733;
            border: 1.5px solid #2d9cdb33;
        }
        .download-btn {
            display: inline-block;
            margin-top: 10px;
            background: linear-gradient(90deg, #00fff7 0%, #2d9cdb 100%);
            color: #181f2a;
            font-weight: 600;
            border: none;
            border-radius: 8px;
            padding: 10px 28px;
            font-size: 1.1rem;
            cursor: pointer;
            text-decoration: none;
            box-shadow: 0 2px 8px #00fff733;
            transition: background 0.2s, color 0.2s;
        }
        .download-btn:hover {
            background: linear-gradient(90deg, #2d9cdb 0%, #00fff7 100%);
            color: #0f2027;
        }
    </style>
</head>
<body>
    <div class="container">
        <h2>AI Image Generator</h2>
        <form method=post>
            <label for=prompt>Enter your image prompt:</label><br>
            <input type=text name=prompt size=60 required><br>
            <input type=submit value=Generate>
        </form>
        {% if result %}
            <div class="result-block">{{ result }}</div>
        {% endif %}
        {% if img_b64 %}
            <img class="ai-image" src="data:image/png;base64,{{ img_b64 }}" alt="Generated Image" />
            <br>
            <a class="download-btn" download="generated_image.png" href="data:image/png;base64,{{ img_b64 }}">Download Image</a>
        {% endif %}
    </div>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    img_b64 = None
    if request.method == 'POST':
        prompt = request.form['prompt']
        try:
            openrouter_api_key, stability_api_key = load_env_vars()
            refined = refine_prompt(prompt, openrouter_api_key)
            result = f'Refined prompt: {refined}\n'
            # Only pass the string prompt to generate_image
            if isinstance(refined, str):
                img_result = generate_image(refined, stability_api_key)
                if isinstance(img_result, dict) and 'img_b64' in img_result:
                    img_b64 = img_result['img_b64']
                    result += 'Image generated successfully!'
                else:
                    result += str(img_result)
            else:
                result += 'Error: Refined prompt is not a string.'
        except Exception as e:
            result = f'Error: {e}'
    return render_template_string(HTML, result=result, img_b64=img_b64)

if __name__ == '__main__':
    app.run(debug=True)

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
    """
    Refine the prompt using OpenRouter API.
    Replace the endpoint and payload as needed for your use case.
    """
    url = 'https://openrouter.ai/api/v1/chat/completions'
    headers = {
        'Authorization': f'Bearer {openrouter_api_key}',
        'Content-Type': 'application/json'
    }
    data = {
        "model": "openai/gpt-3.5-turbo",  # Specify a valid model
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }
    response = requests.post(url, json=data, headers=headers)
    if response.status_code == 200:
        choices = response.json().get('choices', [])
        if choices and 'message' in choices[0]:
            return choices[0]['message'].get('content', prompt)
        return prompt
    else:
        print('Prompt refinement failed:', response.text)
        return prompt

def generate_image(prompt, stability_api_key):
    """
    Generate an image using the Stability API.
    """
    url = 'https://api.stability.ai/v1/generation/stable-diffusion-512-v2-1/text-to-image'  # Correct engine ID
    headers = {
        'Authorization': f'Bearer {stability_api_key}',
        'Content-Type': 'application/json'
    }
    data = {
        'text_prompts': [
            {'text': prompt}
        ],
        'cfg_scale': 7,
        'clip_guidance_preset': 'FAST_BLUE',
        'height': 512,
        'width': 512,
        'samples': 1,
        'steps': 30
    }
    response = requests.post(url, json=data, headers=headers)
    if response.status_code == 200:
        print('Image generated successfully!')
        # Example: save image if response contains image data
        # with open('output.png', 'wb') as f:
        #     f.write(response.content)
    else:
        print('Image generation failed:', response.text)

def main():
    openrouter_api_key, stability_api_key = load_env_vars()
    user_prompt = input('Enter your image prompt: ')
    refined_prompt = refine_prompt(user_prompt, openrouter_api_key)
    print(f'Refined prompt: {refined_prompt}')
    generate_image(refined_prompt, stability_api_key)

if __name__ == '__main__':
    main()

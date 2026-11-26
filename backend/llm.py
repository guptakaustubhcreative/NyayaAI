import os, json, requests

def generate(prompt, payload):
    messages=[{'role':'system','content':prompt},{'role':'user','content':json.dumps(payload)}]
    if os.getenv('CLOUD_MODE')=='1' or os.getenv('GROQ_API_KEY'):
        key=os.environ.get('GROQ_API_KEY')
        if not key: raise RuntimeError('Missing Groq key')
        r=requests.post('https://api.groq.com/openai/v1/chat/completions',headers={'Authorization':'Bearer '+key},json={'model':os.getenv('GROQ_MODEL','llama-3.1-8b-instant'),'messages':messages,'response_format':{'type':'json_object'},'temperature':0.1,'max_tokens':1024},timeout=60)
        r.raise_for_status()
        return json.loads(r.json()['choices'][0]['message']['content'])
    r=requests.post(os.getenv('OLLAMA_URL','http://127.0.0.1:11434')+'/api/chat',json={'model':os.getenv('OLLAMA_MODEL','llama3.2'),'stream':False,'format':'json','messages':messages},timeout=120)
    r.raise_for_status()
    return json.loads(r.json()['message']['content'])

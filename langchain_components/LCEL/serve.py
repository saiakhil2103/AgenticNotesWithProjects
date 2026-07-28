from fastapi import FastAPI 
from langchain_core.prompts import ChatPromptTemplate 
from langchain_core.output_parsers import StrOutputParser 
from langchain_groq import ChatGroq 
from langserve import add_routes
import os 
from dotenv import load_dotenv 

load_dotenv() 

groq_api_key = os.getenv('GROQ_API_KEY')
llm = ChatGroq(model='gemma2-9b-it', groq_api_key=groq_api_key) 

system_template = 'Translate the following into {language}.'
prompt_template = ChatPromptTemplate.from_messages([
    ('system', system_template),
    ('user', '{text}'),
])

output_parser = StrOutputParser()
chain = prompt_template | llm | output_parser 

# App definition 
app = FastAPI(
    title='Langchain Server',
    version='1.0',
    description='A simple API server using Langchain runnable interface',
    openapi_url='/openapi.json',
    docs_url='/docs'
)

# adding chain routes
add_routes(
    app,
    chain,
    path='/chain'
)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=8000)

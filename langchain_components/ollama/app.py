import os 
from dotenv import load_dotenv

from langchain_community.llms import Ollama 
import streamlit as st 
from langchain_core.prompts import ChatPromptTemplate 
from langchain_core.output_parsers import StrOutputParser 

load_dotenv()

# langsmith tracking 
os.environ['LANGCHAIN_API_KEY'] = os.getenv('LANGCHAIN_API_KEY')
os.environ['LANGCHAIN_TRACING_V2'] = 'true'
os.environ['LANGCHAIN_PROJECT'] = os.getenv('LANGCHAIN_PROJECT')

# PromptTemplate 
prompt = ChatPromptTemplate.from_messages([
    ('system', 'You are a helpful assistant. Please respond to the question asked.'),
    ('user', 'Question: {question}')
])

# Streamlit framework design 
st.title('Langchain With LLAMA 3.2 1B')
input_text = st.text_input('What question you have in mind?')

# Ollama llama2 model 
llm = Ollama(model='llama3.2:1b')
output_parser = StrOutputParser()
chain = prompt | llm | output_parser 

if input_text:
    st.write(chain.invoke({'question': input_text}))
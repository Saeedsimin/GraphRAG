import streamlit as st
import pandas as pd
import nltk
import json
import openai
import requests
import neo4j
import os
import dotenv

from graphrag.graph_traverse import traverse_graph
from graphrag.detect_entities import detect_entities
from graphrag.planner import planner
from graphrag.build_cypher import build_cypher
from graphrag.validate import validate
from graphrag.validate import validate_graph
from graphrag.build_prompt import build_prompt
from graphrag.llm import llm

load_status = dotenv.load_dotenv("Neo4j-bad65ea6-Created-2026-07-02.txt")
if load_status is False:
    raise RuntimeError('Environment variables not loaded.')
URI = os.getenv("NEO4J_URI")
AUTH = (os.getenv("NEO4J_USERNAME"), os.getenv("NEO4J_PASSWORD"))
DATABASE = os.getenv("NEO4J_DATABASE")



# =========================
# Streamlit UI
# =========================

if "messages" not in st.session_state:
    st.session_state.messages = []

st.set_page_config(page_title="Crime Investigation AI", layout="wide")
st.title("🛠️ Crime Investigation AI ")
# select the openAI model
openai_model = st.selectbox("OpenAI Model:", options=["gpt-5-nano","gemini-2.0-flash-001"])


if question := st.chat_input("Ask me about the crime investigation..."):
    if True:
        with st.chat_message("assistant"):
            # Ph3: Optimized Context Injection
            # We wrap the JSON in a system-style prompt so the small LLM understands its role


            full_prompt = f"""
            TECHNICAL CONTEXT FOR ROW {row_idx}:
            {context_json}
            
            USER QUESTION:
            {question}
            
            """

            if not 'nano' in openai_model:
                from dotenv import load_dotenv
                load_dotenv()

                api_key = os.getenv("OPENROUTER_API_KEY")

                client = openai.OpenAI(
                    base_url="https://openrouter.ai/api/v1",
                    api_key=api_key
                )
                try:
                    with st.spinner("Thinking ..."):
                        gpt_response = client.chat.completions.create(
                            model=f"google/{openai_model}",
                            messages=[
                                {"role": "system", "content": " You are a Detective. " },
                                {"role": "user", "content": f" List all the findings from traversed graph: {full_prompt}"}
                            ],
                        )                
                except Exception as e:
                    print(e)
            else:
                from dotenv import load_dotenv
                load_dotenv()
                api_key = os.getenv("OPENAI_API_KEY")
                client = openai.OpenAI(api_key=api_key)
                with st.spinner("Thinking ..."):
                    gpt_response = client.chat.completions.create(
                        model=openai_model, # "gpt-5-nano"/ "gpt-4.1-nano" / "o4-mini" / "gpt-4o-mini"
                        messages=[
                            {"role": "system", "content": " You are a Detective. " },
                            {"role": "user", "content": f" List all the findings from traversed graph: {full_prompt}"}
                        ],
                        # response_format={"type": "json_object"}
                    )


            # --- PLACEHOLDER FOR YOUR LLM CALL ---
            # response = call_your_small_llm(full_prompt) 
            response = f"SAEED.AI Explanation:\n"
            response += gpt_response.choices[0].message.content
            
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})# --- Future Chatbot Interface at the bottom ---


    if False:
        entities = detect_entities(question)

        plan = planner.create_plan(
            question,
            entities
        )

        cypher = build_cypher(plan)

        validate(cypher)

        graph = neo4j.query(cypher)

        validated = validate_graph(graph)

        prompt = build_prompt(
            question,
            validated
        )

        answer = llm.generate(prompt)

        print(answer)

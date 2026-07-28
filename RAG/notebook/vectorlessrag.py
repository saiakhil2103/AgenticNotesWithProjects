import os 
import time 
import json 
import asyncio 
import requests 
from pageindex import PageIndexClient 
import pageindex.utils as utils 
import openai 
from dotenv import load_dotenv 

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PAGEINDEX_API_KEY = os.getenv("PAGEINDEX_API_KEY")

PDF_URL = "https://arxiv.org/pdf/2501.12948.pdf"
DOWNLOAD_DIR = "./data"

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

pi_client = PageIndexClient(api_key=PAGEINDEX_API_KEY)
openai.api_key = OPENAI_API_KEY

async def call_llm(prompt: str, model: str="gpt-4o-mini", temperature: float=0.0) -> str:
    client = openai.AsyncOpenAI(api_key=OPENAI_API_KEY)
    response = await client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature
    )
    return response.choices[0].message.content.strip() 

async def main():
    pdf_path = os.path.join(DOWNLOAD_DIR, PDF_URL.split("/")[-1])
    if not os.path.exists(pdf_path):
        print("Downloading", PDF_URL)
        r = requests.get(PDF_URL, timeout=30)
        r.raise_for_status()
        with open(pdf_path, "wb") as f:
            f.write(r.content)
        print("Saved to", pdf_path)
    else:
        print("PDF already exists:", pdf_path)
    
    print("Submitting document to PageIndex...")

    # submit_resp = pi_client.submit_document(pdf_path)
    # doc_id = submit_resp.get("doc_id") or submit_resp.get("id") or submit_resp
    # print("Submitted. doc_id:", doc_id)
    # print("Waiting for page index tree generation (polling)...")
    # for i in range(60):
    #     ready = pi_client.is_retrieval_ready(doc_id)
    #     if ready:
    #         print("Tree ready")
    #         break 
    #     print(f"Not ready yet... sleeping 5 sec ({i+1}/60)")
    #     time.sleep(5)
    # else:
    #     raise RuntimeError("Timed out waiting for PageIndex tree generation")
    doc_id = "pi-cmqq7789w01at01qtts5t6sfn"
    tree_resp = pi_client.get_tree(doc_id, node_summary=True)
    tree = tree_resp.get("result") if isinstance(tree_resp, dict) and "result" in tree_resp else tree_resp
    print("Fetched tree. Top-level nodes:", len(tree))
    node_map = utils.create_node_mapping(tree)
    query = "What are the conclusions in the document?"
    tree_without_text = utils.remove_fields(tree.copy(), fields=["text"])
    search_prompt = f"""
You are given a question and a tree structure of a document.
Each node contains a node id, node title, and a corresponding summary.
Your task is to find all nodes that are likely to contain the answer to the question.
Question: {query}
Document tree structure:
{json.dumps(tree_without_text, indent=2)}
Please reply in the following JSON format:
{{
    "thinking": "<Your thinking process on which nodes are relevant to the question>",
    "node_list": ["node_id_1", "node_id_2"]
}}
Directly return the final JSON structure. Do not output anything else.
"""
    print("Asking LLM to search the tree for relevant nodes...")
    tree_search_result_text = await call_llm(search_prompt)
    tree_search_result = json.loads(tree_search_result_text)
    print("\n=== LLM reasoning (condensed) ===")
    print(tree_search_result.get("thinking", "")[:1000], "\n")
    print("Node IDs returned:", tree_search_result.get("node_list"))

    retrieved_node_ids = tree_search_result.get("node_list", [])
    retrieved_texts = []
    for nid in retrieved_node_ids:
        node = node_map.get(nid)
        if not node:
            continue
        # node['text'] might be a list of page-level strings or a string
        node_text = node.get("text") or ""
        if isinstance(node_text, list):
            node_text = "\n\n".join(node_text)
        retrieved_texts.append(f"--- Node {nid}: {node.get('title')} ---\n{node_text}")
    combined_context = "\n\n".join(retrieved_texts) or "No context retrieved."

    answer_prompt = f"""
Answer the question based only on the context below.
Question: {query}
Context:
{combined_context}
Provide a concise, grounded answer and include the node IDs you used.
"""

    final_answer = await call_llm(answer_prompt)
    print("\n=== Final answer ===\n")
    print(final_answer)


if __name__ == "__main__":
    asyncio.run(main())
# A streamlit frontend for RAG with Groq API and OpenAI
import streamlit as st
import os
from ragengine import RAGEngine
from dotenv import load_dotenv
#from langchain_groq import ChatGroq
#from langchain_groq import ChatGroq

load_dotenv()


st.set_page_config(
    page_title="RAG with Groq API and OpenAI", 
    layout="wide",
)

# ##Initialize RAG Engine
# rag_engine = RAGEngine()
# with st.spinner("Initializing RAG Engine..."):
#     rag_engine.initialize()
# st.success("RAG Engine initialized successfully!")
# st.write("Ask a question based on the loaded documents.")
# question = st.text_input("Enter your question here:")
# if st.button("Get Answer"):
#     if question.strip() == "":
#         st.warning("Please enter a valid question.")
#     else:
#         with st.spinner("Getting answer..."):
#             response = rag_engine.answer_query(question)
#         st.subheader("Answer:")
#         st.write(response["answer"])
        
#         st.subheader("Source Documents:")
#         for i, doc in enumerate(response["source_documents"]):
#             st.markdown(f"**Document {i+1}:**")
#             st.write(doc["content"])
#             st.markdown(f"*Metadata: {json.dumps(doc['metadata'])}*")




@st.cache_resource
def initialize_rag_engine():
    rag_engine = RAGEngine("data.json")
    rag_engine.initialize()
    return rag_engine

## main app
def main():
    rag_engine = None

    st.sidebar.title("RAG with Groq API and OpenAI")
    if st.sidebar.button("Initialize RAG Engine"):
        with st.spinner("Initializing RAG Engine..."):
            rag_engine = initialize_rag_engine()
        st.sidebar.success("RAG Engine initialized successfully!")

    if rag_engine:
        question = st.text_input("Enter your question here:")
        if st.button("Get Answer"):
            if question.strip() == "":
                st.warning("Please enter a valid question.")
            else:
                with st.spinner("Getting answer..."):
                    response = rag_engine.answer_query(question)
                st.subheader("Answer:")
                st.write(response["answer"])
                
                st.subheader("Source Documents:")
                for i, doc in enumerate(response["source_documents"]):
                    st.markdown(f"**Document {i+1}:**")
                    st.write(doc["content"])
                    st.markdown(f"*Metadata: {json.dumps(doc['metadata'])}*")
    else:
        st.info("Please initialize the RAG Engine from the sidebar.")


if __name__ == "__main__":
    main()
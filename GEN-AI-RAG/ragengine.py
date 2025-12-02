## this is a base class for rag engine implementation


import pysqlite3
import sys
sys.modules['sqlite3'] = sys.modules.pop('pysqlite3') 

import os
import json
#from langchain_huggingface import HuggingFaceEmbeddings
#from langchain_huggingface import HuggingFaceEmbeddings
#from langchain_community.embeddings import HuggingFaceEmbeddings
from sentence_transformers import SentenceTransformer
#from langchain_community.vectorstores import Chroma
from langchain_chroma import Chroma
#from langchain_groq import ChatGroq
#from langchain_groq.chat_models import ChatGroq
from langchain.chains import RetrievalQA
#from langchain.docstore.document import Document
from langchain.schema import Document
from typing import List, Dict
from langchain.text_splitter import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
from langchain.prompts import PromptTemplate
print("no error in imports")

load_dotenv()

class RAGEngine:
    def __init__(self, json_path: str = "data.json", embeddings: str = "all-MiniLM-L6-v2"):
        self.json_path = json_path
        #self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2", model_kwargs={"device": "cpu"})
        self.embeddings = SentenceTransformer("all-MiniLM-L6-v2")
        self.vector_store = None
        self.qa_chain = None

    def load_document(self):
        """Load document from JSON file."""
        with open(self.json_path, 'r') as file:
            data = json.load(file)
        
        document = []

        for item in data:
            doc = Document(page_content=item['text'], metadata={"id": item.get('id')})
            document.append(doc)
        return document
    
    def create_vectorstore(self, documents: List[Document]):
        """Create a vector store from documents."""
        text_splits = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50, separators=["\n\n", "\n", ". ", " "])
        splitteed_documents = text_splits.split_documents(documents)

        # self.vector_store = Chroma.from_documents(
        #     documents=splitteed_documents,
        #     embeddings = self.embeddings,
        #     collection_name="./chroma_db"
        #     )
        vector_store = Chroma(
        collection_name="example_collection",
        embedding_function=self.embeddings,
        persist_directory="./chroma_langchain_db",  # Where to save data locally, remove if not necessary
        )
        return self.vector_store
    
    def setup_qa_chain(self):
        """Setup QA chain with GROQ    """
        groq_api_key = os.getenv("groq_api_key")
        # llm = ChatGroq(
        #     api_key=groq_api_key,
        #     model="openai/gpt-oss-120b", 
        #     temperature=1,
        #     )
        from groq import Groq
        llm = Groq(
            api_key=groq_api_key,
            model="openai/gpt-oss-120b", 
            temperature=1,
            )
        
        prompt_template = """Use the following context to answer the question, if you dont know the answer, just say that you don't know, don't make up an answer.
        Context: {context}
        Question: {question}
        Answer:"""

        PROMPT = PromptTemplate(
            input_variables=["context", "question"],
            template=prompt_template
        )

        retriever = self.vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 3})
        chain_type_kwargs = {"prompt": PROMPT}
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=retriever,
            chain_type_kwargs=chain_type_kwargs,
            return_source_documents=True
        )
        return self.qa_chain
    
    def initialize(self):
        """Initialize the RAG engine."""
        documents = self.load_document()
        self.create_vectorstore(documents)
        self.setup_qa_chain()
        print("RAG Engine initialized successfully.")

    def answer_query(self, question: str) -> Dict:
        """Answer a query using the QA chain."""
        if not self.qa_chain:
            raise ValueError("QA chain is not initialized. Call initialize() first.")
        
        result = self.qa_chain.invoke({"query": question})
        
        return {
            "answer": result["result"],
            "source_documents": [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata
                }
                for doc in result["source_documents"]
            ]
        }
    


import os
import re
import fitz  # PyMuPDF for PDF parsing
import docx  # python-docx for DOCX parsing
import spacy
from spacy.lang.en import English
from nltk.tokenize import sent_tokenize
import requests  # for API calls
import json

# Load the small English language model for SpaCy
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("SpaCy model 'en_core_web_sm' not found.")
    print("Please run 'python -m spacy download en_core_web_sm' from your terminal.")
    exit()

# Your Perplexity API key here (replace with your actual API key)
PERPLEXITY_API_KEY = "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"
PERPLEXITY_API_URL = "https://api.perplexity.ai/v1/ask"  # Replace with actual Perplexity API endpoint if different

def read_document(file_path):
    # (Keep this function unchanged)
    _, file_extension = os.path.splitext(file_path)
    text = ""
    file_extension = file_extension.lower()

    if file_extension == ".pdf":
        try:
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text()
            doc.close()
        except Exception as e:
            print(f"Error reading PDF file: {e}")
            return None
    elif file_extension == ".docx":
        try:
            doc = docx.Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            print(f"Error reading DOCX file: {e}")
            return None
    elif file_extension == ".txt":
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                text = file.read()
        except Exception as e:
            print(f"Error reading TXT file: {e}")
            return None
    else:
        print("Unsupported file type. Please use .pdf, .docx, or .txt.")
        return None
    
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()

    return text

def find_relevant_sentences(query, sentences):
    # (Keep this function unchanged)
    query_doc = nlp(query.lower())
    scores = []
    for sentence in sentences:
        sentence_doc = nlp(sentence.lower())
        similarity = query_doc.similarity(sentence_doc)
        scores.append(similarity)

    if scores:
        best_match_index = scores.index(max(scores))
        if scores[best_match_index] > 0.6:
            return sentences[best_match_index]
    return "I'm sorry, I couldn't find a relevant answer in the document."

def query_perplexity_api(question):
    """
    Sends the question to Perplexity API and returns the response.
    """
    headers = {
        "Authorization": f"Bearer {PERPLEXITY_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "query": question  # Adapt according to Perplexity API spec
    }
    try:
        response = requests.post(PERPLEXITY_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        # Parse response according to API spec - example assumes 'answer' key:
        answer = data.get("answer", "No answer found from Perplexity API.")
        return answer
    except Exception as e:
        return f"Error querying Perplexity API: {e}"

def main():
    print("--- LegalMitra: Your Legal Demystifier ---")
    print("I can parse a document and answer your questions based on its content and Perplexity AI.")
    
    file_path = input("Please enter the path to your document (.pdf, .docx, or .txt): ")

    if not os.path.exists(file_path):
        print("Error: The file path does not exist.")
        return

    print(f"\nParsing document: {file_path}")
    document_text = read_document(file_path)

    if document_text is None:
        return

    sentences = sent_tokenize(document_text)
    print("Document parsed successfully. You can now ask questions.")

    while True:
        user_query = input("\nAsk a question (or type 'exit' to quit): ")
        if user_query.lower() == 'exit':
            break

        relevant_answer = find_relevant_sentences(user_query, sentences)

        # Query Perplexity API as well
        perplexity_answer = query_perplexity_api(user_query)

        print("\n--- Local Document Answer ---")
        print(relevant_answer)
        print("\n--- Perplexity AI Answer ---")
        print(perplexity_answer)
        print("--------------")

if __name__ == "__main__":
    main()

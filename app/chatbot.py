from flask import Blueprint, request, jsonify
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import json
import string

chatbot_bp = Blueprint('chatbot', __name__)

class TaxChatbot:
    def __init__(self):
        nltk.download('punkt')
        nltk.download('stopwords')
        nltk.download('wordnet')
        nltk.download('averaged_perceptron_tagger')
        
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        # Load tax-related QA pairs
        with open('app/static/tax_qa.json', 'r') as f:
            data = json.load(f)
            self.qa_pairs = data.get('qa_pairs', [])
    
    def preprocess(self, text):
        # Tokenize and convert to lowercase
        tokens = word_tokenize(text.lower())
        
        # Remove punctuation and stopwords
        tokens = [token for token in tokens 
                 if token not in string.punctuation 
                 and token not in self.stop_words]
        
        # Lemmatize tokens
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens]
        
        return tokens
    
    def get_response(self, user_input):
        preprocessed_input = self.preprocess(user_input)
        
        best_match = None
        highest_score = 0
        
        # Store the question that best matches for feedback
        best_matching_question = None
        
        for qa in self.qa_pairs:
            question_tokens = self.preprocess(qa['question'])
            
            # Calculate similarity score
            common_tokens = set(preprocessed_input) & set(question_tokens)
            
            # Improve scoring by considering sequence length
            total_tokens = len(set(preprocessed_input + question_tokens))
            if total_tokens > 0:
                score = len(common_tokens) / total_tokens
                
                # Give higher weight to better token coverage
                coverage = len(common_tokens) / len(preprocessed_input) if preprocessed_input else 0
                score = (score + coverage) / 2
                
                if score > highest_score:
                    highest_score = score
                    best_match = qa['answer']
                    best_matching_question = qa['question']
        
        # Threshold increased to 0.4 for better accuracy
        if highest_score > 0.4:
            return {
                'answer': best_match,
                'confidence': highest_score,
                'found': True
            }
        else:
            # Return a more detailed response for unmatched questions
            return {
                'answer': (
                    "I apologize, but I don't have specific information about this query in my knowledge base. "
                    "To help you better, please:\n\n"
                    "1. Try rephrasing your question, or\n"
                    "2. Contact our development team at support@taxbot.com with your question.\n\n"
                    "This will help us expand our knowledge base to better assist you in the future."
                ),
                'confidence': highest_score,
                'found': False,
                'original_question': user_input
            }

chatbot = TaxChatbot()

@chatbot_bp.route('/ask', methods=['POST'])
def ask_question():
    data = request.get_json()
    
    if not data or 'question' not in data:
        return jsonify({'error': 'No question provided'}), 400
    
    response_data = chatbot.get_response(data['question'])
    return jsonify(response_data)
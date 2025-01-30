import spacy
import en_core_web_sm

# Load spaCy model
nlp = spacy.load("en_core_web_sm")

def extract_legal_entities(text):
    """
    Extract legal entities and concepts from case text.
    """
    if not text:
        return {
            'Legal References': [],
            'Organizations': [],
            'Key Terms': []
        }
    
    doc = nlp(text)
    
    # Extract entities
    legal_refs = []
    organizations = []
    key_terms = []
    
    # Legal reference patterns
    legal_patterns = [
        r'\[\d{4}\]\s*EWHC\s*\d+',  # Case citations
        r'Section\s+\d+',            # Statute sections
        r'Article\s+\d+',            # Legal articles
        r'Schedule\s+\d+'            # Schedules
    ]
    
    # Construction contract terms
    construction_terms = [
        'JCT', 'NEC', 'FIDIC', 'adjudication', 'variation',
        'practical completion', 'liquidated damages', 'defects',
        'extension of time', 'payment notice', 'retention'
    ]
    
    for ent in doc.ents:
        if ent.label_ == 'ORG':
            organizations.append(ent.text)
        
    # Extract construction-specific terms
    for term in construction_terms:
        if term.lower() in text.lower():
            key_terms.append(term)
    
    return {
        'Legal References': list(set(legal_refs)),
        'Organizations': list(set(organizations)),
        'Key Terms': list(set(key_terms))
    }

def analyze_case_text(text):
    """
    Perform basic analysis of case text.
    """
    if not text:
        return {
            'topics': [],
            'sentiment': 'Unknown'
        }
    
    doc = nlp(text)
    
    # Extract main topics (using noun chunks)
    topics = []
    for chunk in doc.noun_chunks:
        if len(chunk.text.split()) > 1:  # Only multi-word phrases
            topics.append(chunk.text)
    
    # Basic sentiment analysis
    positive_words = ['granted', 'allowed', 'succeeded', 'upheld']
    negative_words = ['dismissed', 'rejected', 'failed', 'denied']
    
    sentiment = 'Neutral'
    text_lower = text.lower()
    
    if any(word in text_lower for word in positive_words):
        sentiment = 'Positive'
    elif any(word in text_lower for word in negative_words):
        sentiment = 'Negative'
    
    return {
        'topics': list(set(topics))[:5],  # Top 5 unique topics
        'sentiment': sentiment
    }

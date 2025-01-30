import spacy
import logging
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize spaCy model with error handling
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    logger.error("Downloading spaCy model...")
    spacy.cli.download("en_core_web_sm")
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

    try:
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

        # Find legal references using patterns
        for pattern in legal_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            legal_refs.extend(match.group() for match in matches)

        # Construction contract terms
        construction_terms = [
            'JCT', 'NEC', 'FIDIC', 'adjudication', 'variation',
            'practical completion', 'liquidated damages', 'defects',
            'extension of time', 'payment notice', 'retention'
        ]

        # Extract named entities
        for ent in doc.ents:
            if ent.label_ == 'ORG':
                organizations.append(ent.text)
            elif ent.label_ in ['LAW', 'GPE']:
                legal_refs.append(ent.text)

        # Extract construction-specific terms
        text_lower = text.lower()
        for term in construction_terms:
            if term.lower() in text_lower:
                key_terms.append(term)

        logger.info(f"Extracted {len(legal_refs)} legal references, {len(organizations)} organizations, {len(key_terms)} key terms")

        return {
            'Legal References': list(set(legal_refs)),
            'Organizations': list(set(organizations)),
            'Key Terms': list(set(key_terms))
        }
    except Exception as e:
        logger.error(f"Error extracting legal entities: {str(e)}")
        return {
            'Legal References': [],
            'Organizations': [],
            'Key Terms': []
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

    try:
        doc = nlp(text)

        # Extract main topics (using noun chunks and named entities)
        topics = []

        # Add relevant named entities as topics
        for ent in doc.ents:
            if ent.label_ in ['ORG', 'LAW', 'GPE'] and len(ent.text.split()) > 1:
                topics.append(ent.text)

        # Add noun chunks as topics
        for chunk in doc.noun_chunks:
            if len(chunk.text.split()) > 1:  # Only multi-word phrases
                topics.append(chunk.text.strip())

        # Basic sentiment analysis
        positive_words = ['granted', 'allowed', 'succeeded', 'upheld', 'accepted']
        negative_words = ['dismissed', 'rejected', 'failed', 'denied', 'refused']

        sentiment = 'Neutral'
        text_lower = text.lower()

        if any(word in text_lower for word in positive_words):
            sentiment = 'Positive'
        elif any(word in text_lower for word in negative_words):
            sentiment = 'Negative'

        # Remove duplicates and limit to top 5 most relevant topics
        unique_topics = list(set(topics))
        relevant_topics = [topic for topic in unique_topics 
                         if any(term in topic.lower() 
                               for term in ['contract', 'construction', 'claim', 'damage', 'breach', 'payment'])]

        logger.info(f"Extracted {len(relevant_topics)} relevant topics")

        return {
            'topics': relevant_topics[:5],  # Top 5 relevant topics
            'sentiment': sentiment
        }
    except Exception as e:
        logger.error(f"Error analyzing case text: {str(e)}")
        return {
            'topics': [],
            'sentiment': 'Error in analysis'
        }
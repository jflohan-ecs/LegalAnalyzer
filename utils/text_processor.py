import spacy
import logging
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize spaCy model with error handling
try:
    nlp = spacy.load("en_core_web_sm")
    logger.info("Successfully loaded spaCy model")
except OSError as e:
    logger.error(f"Error loading spaCy model: {str(e)}")
    logger.info("Attempting to download spaCy model...")
    try:
        spacy.cli.download("en_core_web_sm")
        nlp = spacy.load("en_core_web_sm")
        logger.info("Successfully downloaded and loaded spaCy model")
    except Exception as e:
        logger.error(f"Failed to download spaCy model: {str(e)}")
        raise

def extract_legal_entities(text):
    """
    Extract legal entities and concepts from case text.
    """
    if not text:
        logger.warning("No text provided for entity extraction")
        return {
            'Legal References': [],
            'Organizations': [],
            'Key Terms': []
        }

    try:
        logger.info("Processing text for entity extraction...")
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
            found_refs = [match.group() for match in matches]
            legal_refs.extend(found_refs)
            if found_refs:
                logger.info(f"Found legal references matching pattern {pattern}: {found_refs}")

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
                logger.debug(f"Found organization: {ent.text}")
            elif ent.label_ in ['LAW', 'GPE']:
                legal_refs.append(ent.text)
                logger.debug(f"Found legal reference: {ent.text}")

        # Extract construction-specific terms
        text_lower = text.lower()
        for term in construction_terms:
            if term.lower() in text_lower:
                key_terms.append(term)
                logger.debug(f"Found key term: {term}")

        result = {
            'Legal References': list(set(legal_refs)),
            'Organizations': list(set(organizations)),
            'Key Terms': list(set(key_terms))
        }

        logger.info(f"Extracted {len(result['Legal References'])} legal references, "
                   f"{len(result['Organizations'])} organizations, "
                   f"{len(result['Key Terms'])} key terms")

        return result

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
        logger.warning("No text provided for analysis")
        return {
            'topics': [],
            'sentiment': 'Unknown'
        }

    try:
        logger.info("Analyzing case text...")
        doc = nlp(text)

        # Extract main topics (using noun chunks and named entities)
        topics = []

        # Add relevant named entities as topics
        for ent in doc.ents:
            if ent.label_ in ['ORG', 'LAW', 'GPE'] and len(ent.text.split()) > 1:
                topics.append(ent.text)
                logger.debug(f"Found topic from entity: {ent.text}")

        # Add noun chunks as topics
        for chunk in doc.noun_chunks:
            if len(chunk.text.split()) > 1:  # Only multi-word phrases
                clean_chunk = chunk.text.strip()
                topics.append(clean_chunk)
                logger.debug(f"Found topic from noun chunk: {clean_chunk}")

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
                               for term in ['contract', 'construction', 'claim', 'damage', 'breach', 'payment'])][:5]

        result = {
            'topics': relevant_topics,
            'sentiment': sentiment
        }

        logger.info(f"Analysis complete. Found {len(relevant_topics)} relevant topics. Sentiment: {sentiment}")
        return result

    except Exception as e:
        logger.error(f"Error analyzing case text: {str(e)}")
        return {
            'topics': [],
            'sentiment': 'Error in analysis'
        }
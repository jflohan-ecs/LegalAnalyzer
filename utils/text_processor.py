import re
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_legal_entities(text):
    """
    Extract legal entities and concepts from case text using regex patterns.
    """
    if not text:
        logger.warning("No text provided for entity extraction")
        return {
            'Legal References': [],
            'Organizations': [],
            'Key Terms': []
        }

    try:
        # Legal reference patterns
        legal_patterns = [
            r'\[\d{4}\]\s*EWHC\s*\d+\s*\(TCC\)',  # Case citations
            r'Section\s+\d+',                       # Statute sections
            r'Article\s+\d+',                       # Legal articles
            r'Schedule\s+\d+'                       # Schedules
        ]

        # Construction contract terms
        construction_terms = [
            'JCT', 'NEC', 'FIDIC', 'adjudication', 'variation',
            'practical completion', 'liquidated damages', 'defects',
            'extension of time', 'payment notice', 'retention'
        ]

        # Extract legal references
        legal_refs = []
        for pattern in legal_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            found_refs = [match.group() for match in matches]
            legal_refs.extend(found_refs)

        # Extract construction terms
        key_terms = []
        text_lower = text.lower()
        for term in construction_terms:
            if term.lower() in text_lower:
                key_terms.append(term)

        # Simple organization extraction (looking for Ltd, Limited, PLC, etc.)
        org_patterns = [
            r'[A-Z][A-Za-z\s]+(?:Ltd|Limited|PLC|LLC|LLP|Inc|Incorporated)',
            r'[A-Z][A-Za-z\s]+\s+Company'
        ]

        organizations = []
        for pattern in org_patterns:
            matches = re.finditer(pattern, text)
            orgs = [match.group() for match in matches]
            organizations.extend(orgs)

        result = {
            'Legal References': list(set(legal_refs)),
            'Organizations': list(set(organizations)),
            'Key Terms': list(set(key_terms))
        }

        logger.info(f"Extracted entities: {len(result['Legal References'])} legal references, "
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
    Perform basic analysis of case text using regex patterns.
    """
    if not text:
        logger.warning("No text provided for analysis")
        return {
            'topics': [],
            'sentiment': 'Unknown'
        }

    try:
        # Basic sentiment analysis
        positive_words = ['granted', 'allowed', 'succeeded', 'upheld', 'accepted']
        negative_words = ['dismissed', 'rejected', 'failed', 'denied', 'refused']

        text_lower = text.lower()

        # Determine sentiment
        sentiment = 'Neutral'
        if any(word in text_lower for word in positive_words):
            sentiment = 'Positive'
        elif any(word in text_lower for word in negative_words):
            sentiment = 'Negative'

        # Extract topics using regex patterns
        topic_patterns = [
            r'(?:breach of|breaches of)\s+\w+',
            r'(?:claim|claims) for\s+[^.]+',
            r'(?:damages|compensation) for\s+[^.]+',
            r'(?:contract|contracts)\s+[^.]+',
            r'(?:construction of|construction)\s+[^.]+',
            r'(?:payment|payments)\s+[^.]+'
        ]

        topics = []
        for pattern in topic_patterns:
            matches = re.finditer(pattern, text_lower)
            found_topics = [match.group().strip() for match in matches]
            topics.extend(found_topics)

        # Clean and limit topics
        unique_topics = list(set(topics))
        relevant_topics = [topic.capitalize() for topic in unique_topics][:5]

        logger.info(f"Analysis complete. Found {len(relevant_topics)} topics. Sentiment: {sentiment}")

        return {
            'topics': relevant_topics,
            'sentiment': sentiment
        }

    except Exception as e:
        logger.error(f"Error analyzing case text: {str(e)}")
        return {
            'topics': [],
            'sentiment': 'Error in analysis'
        }
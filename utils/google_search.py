import re
from urllib.parse import quote
import trafilatura
from bs4 import BeautifulSoup
import requests

def search_bailii_cases(query, year_filter="All"):
    """
    Search for TCC cases on Bailii using Google search.
    """
    base_query = f'site:bailii.org/ew/cases/EWHC/TCC/ {query}'
    if year_filter != "All":
        base_query += f' {year_filter}'
    
    search_url = f"https://www.google.com/search?q={quote(base_query)}"
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(search_url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        search_results = []
        
        for result in soup.find_all('div', class_='g'):
            title_elem = result.find('h3')
            if not title_elem:
                continue
                
            link = result.find('a')
            if not link:
                continue
                
            url = link['href']
            if not url.startswith('http'):
                continue
                
            if 'bailii.org/ew/cases/EWHC/TCC' not in url:
                continue
                
            title = title_elem.get_text()
            
            # Extract case details
            case_info = extract_case_info(url)
            if case_info:
                search_results.append({
                    'title': title,
                    'url': url,
                    **case_info
                })
                
        return search_results
    
    except Exception as e:
        raise Exception(f"Failed to perform search: {str(e)}")

def extract_case_info(url):
    """
    Extract case information from a Bailii URL.
    """
    try:
        downloaded = trafilatura.fetch_url(url)
        text = trafilatura.extract(downloaded)
        
        # Extract citation using regex
        citation_match = re.search(r'\[(20\d{2})\]\s*EWHC\s*\d+\s*\(TCC\)', text or '')
        date_match = re.search(r'Date:\s*(\d{1,2}\s+[A-Za-z]+\s+20\d{2})', text or '')
        
        return {
            'citation': citation_match.group(0) if citation_match else "Citation not found",
            'date': date_match.group(1) if date_match else "Date not found",
            'text': text
        }
    except Exception:
        return {
            'citation': "Citation not found",
            'date': "Date not found",
            'text': None
        }

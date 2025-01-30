import pandas as pd
import os

CASES_FILE = "data/cases.csv"

def load_cases():
    """
    Load existing cases from CSV file.
    """
    try:
        if os.path.exists(CASES_FILE):
            return pd.read_csv(CASES_FILE)
        return pd.DataFrame(columns=['title', 'citation', 'date', 'url'])
    except Exception:
        return pd.DataFrame(columns=['title', 'citation', 'date', 'url'])

def save_case(case_data):
    """
    Save a case to the CSV file.
    """
    try:
        df = load_cases()
        
        # Check if case already exists
        if not df[df['url'] == case_data['url']].empty:
            return
        
        # Append new case
        df = pd.concat([df, pd.DataFrame([case_data])], ignore_index=True)
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(CASES_FILE), exist_ok=True)
        
        # Save to CSV
        df.to_csv(CASES_FILE, index=False)
    except Exception as e:
        print(f"Error saving case: {str(e)}")

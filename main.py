import streamlit as st
import pandas as pd
from utils.google_search import search_bailii_cases
from utils.text_processor import extract_legal_entities, analyze_case_text
from utils.data_manager import load_cases, save_case

st.set_page_config(
    page_title="TCC Legal Research Tool",
    page_icon="⚖️",
    layout="wide"
)

def main():
    st.title("🏛️ TCC Legal Research Tool")
    st.markdown("""
    Search and analyze cases from the Technology and Construction Court (TCC) in England and Wales.
    """)

    # Search interface
    st.subheader("Search Cases")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_query = st.text_input(
            "Enter search terms",
            placeholder="e.g., 'construction contract' adjudication"
        )
    
    with col2:
        year_filter = st.selectbox(
            "Filter by year",
            options=["All"] + [str(year) for year in range(2023, 1995, -1)]
        )

    if st.button("Search Cases", type="primary"):
        if search_query:
            with st.spinner("Searching for cases..."):
                try:
                    results = search_bailii_cases(search_query, year_filter)
                    if results:
                        display_results(results)
                    else:
                        st.info("No cases found matching your criteria.")
                except Exception as e:
                    st.error(f"Error performing search: {str(e)}")
        else:
            st.warning("Please enter search terms")

def display_results(results):
    st.subheader("Search Results")
    
    # Load existing cases
    existing_cases = load_cases()
    
    for result in results:
        with st.expander(f"📜 {result['title']}"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**Citation:** {result['citation']}")
                st.markdown(f"**Date:** {result['date']}")
                st.markdown(f"**URL:** [{result['url']}]({result['url']})")
                
                if result.get('text'):
                    st.markdown("### Key Legal Concepts")
                    entities = extract_legal_entities(result['text'])
                    for category, terms in entities.items():
                        if terms:
                            st.markdown(f"**{category}:**")
                            st.write(", ".join(terms))
            
            with col2:
                if result.get('text'):
                    analysis = analyze_case_text(result['text'])
                    st.markdown("### Analysis")
                    st.markdown(f"**Key Topics:** {', '.join(analysis['topics'])}")
                    st.markdown(f"**Sentiment:** {analysis['sentiment']}")

            # Save case data
            save_case({
                'title': result['title'],
                'citation': result['citation'],
                'date': result['date'],
                'url': result['url']
            })

if __name__ == "__main__":
    main()

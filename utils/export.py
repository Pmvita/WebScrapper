"""Export functionality for scraped data."""

import json
import csv
import pandas as pd
from typing import Dict, List
from pathlib import Path


def export_to_json(data: Dict, filepath: str) -> bool:
    """
    Export scraped data to JSON file.
    
    Args:
        data: Dictionary containing scraped data
        filepath: Path where to save the JSON file
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Convert data to JSON-serializable format
        json_data = _prepare_json_data(data)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
        
        return True
    except Exception as e:
        print(f"Error exporting to JSON: {str(e)}")
        return False


def export_to_csv(data: Dict, filepath: str) -> bool:
    """
    Export scraped data to CSV file(s).
    
    Args:
        data: Dictionary containing scraped data
        filepath: Base path where to save CSV files
        
    Returns:
        True if successful, False otherwise
    """
    try:
        base_path = Path(filepath)
        base_dir = base_path.parent
        base_name = base_path.stem
        
        # Export each data type to separate CSV files
        exported = False
        
        # Export headings
        if 'headings' in data and data['headings']:
            headings_df = pd.DataFrame(data['headings'])
            headings_path = base_dir / f"{base_name}_headings.csv"
            headings_df.to_csv(headings_path, index=False, encoding='utf-8')
            exported = True
        
        # Export links
        if 'links' in data and data['links']:
            links_df = pd.DataFrame(data['links'])
            links_path = base_dir / f"{base_name}_links.csv"
            links_df.to_csv(links_path, index=False, encoding='utf-8')
            exported = True
        
        # Export images
        if 'images' in data and data['images']:
            images_df = pd.DataFrame(data['images'])
            images_path = base_dir / f"{base_name}_images.csv"
            images_df.to_csv(images_path, index=False, encoding='utf-8')
            exported = True
        
        # Export text content
        if 'text_content' in data and data['text_content']:
            text_df = pd.DataFrame({'text': data['text_content']})
            text_path = base_dir / f"{base_name}_text.csv"
            text_df.to_csv(text_path, index=False, encoding='utf-8')
            exported = True
        
        # Export tables (each table as separate file)
        if 'tables' in data and data['tables']:
            for idx, table in enumerate(data['tables']):
                if table.get('rows'):
                    table_df = pd.DataFrame(table['rows'])
                    table_path = base_dir / f"{base_name}_table_{idx + 1}.csv"
                    table_df.to_csv(table_path, index=False, encoding='utf-8')
                    exported = True
        
        # Export summary/metadata
        summary = {
            'url': data.get('url', ''),
            'title': data.get('title', ''),
            'headings_count': len(data.get('headings', [])),
            'text_paragraphs_count': len(data.get('text_content', [])),
            'links_count': len(data.get('links', [])),
            'images_count': len(data.get('images', [])),
            'tables_count': len(data.get('tables', []))
        }
        summary_df = pd.DataFrame([summary])
        summary_path = base_dir / f"{base_name}_summary.csv"
        summary_df.to_csv(summary_path, index=False, encoding='utf-8')
        
        return exported
    except Exception as e:
        print(f"Error exporting to CSV: {str(e)}")
        return False


def _prepare_json_data(data: Dict) -> Dict:
    """Prepare data for JSON serialization."""
    json_data = {}
    
    for key, value in data.items():
        if isinstance(value, (str, int, float, bool, type(None))):
            json_data[key] = value
        elif isinstance(value, list):
            json_data[key] = [_prepare_json_data(item) if isinstance(item, dict) else item for item in value]
        elif isinstance(value, dict):
            json_data[key] = _prepare_json_data(value)
        else:
            json_data[key] = str(value)
    
    return json_data


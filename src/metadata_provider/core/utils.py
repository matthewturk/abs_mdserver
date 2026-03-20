import os
import re

FIELD_MAPS = {
    'title': ['Title', 'title', 'book_title', 'Module'],
    'author': ['Author(s)', 'Author', 'author', 'Writer'],
    'number': ['Number', 'number', 'ID', 'Code', '#'],
    'year': ['Publication Date', 'Publication date', 'Year', 'published_year'],
    'description': ['Notes', 'Description', 'description', 'summary', 'Levels']
}

def normalize(text):
    if not text: return ""
    text = os.path.splitext(str(text))[0]
    # Remove common metadata suffixes
    text = re.sub(r'-(?:000|Combined|FinalMap|HandoutBooklet|SheavesOfChaos|v\d+|screenRes)$', '', text, flags=re.I)
    return re.sub(r'[^a-z0-9]', '', text.lower())

def get_field(record, field_type):
    for possible_key in FIELD_MAPS.get(field_type, []):
        if possible_key in record and record[possible_key]:
            return str(record[possible_key])
    return None

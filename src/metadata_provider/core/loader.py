import os
import json
import csv
import re
from .utils import normalize

class MetadataLoader:
    def __init__(self, metadata_dir, images_dir):
        self.metadata_dir = metadata_dir
        self.images_dir = images_dir
        self.all_records = []
        self.image_index = {} # normalized_key -> filename
        self.filename_to_record = {} # query_filename -> record
        self.missing_file = os.path.join(metadata_dir, 'missing_metadata.json')

    def load_json(self, path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data if isinstance(data, list) else [data]
        except Exception as e:
            print(f"Error loading JSON {path}: {e}")
            return []

    def load_csv(self, path):
        records = []
        try:
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    records.append(row)
        except Exception as e:
            print(f"Error loading CSV {path}: {e}")
        return records

    def index_images(self):
        if not os.path.exists(self.images_dir): return
        
        for img_name in os.listdir(self.images_dir):
            if img_name.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                full_norm = normalize(img_name)
                self.image_index[full_norm] = img_name
                
                match = re.search(r'([A-Z]+)-?(\d+)', img_name, re.I)
                if match:
                    code_key = normalize(match.group(1) + match.group(2))
                    if code_key not in self.image_index:
                        self.image_index[code_key] = img_name

    def load_all_metadata(self):
        self.all_records = []
        if not os.path.exists(self.metadata_dir): return
        
        for filename in os.listdir(self.metadata_dir):
            path = os.path.join(self.metadata_dir, filename)
            source_name = os.path.splitext(filename)[0]
            
            new_records = []
            if filename.endswith('.json') and path != self.missing_file:
                new_records = self.load_json(path)
            elif filename.endswith('.csv'):
                new_records = self.load_csv(path)
                
            for r in new_records:
                r['_source'] = source_name
                self.all_records.append(r)
        print(f"Loaded {len(self.all_records)} records from {self.metadata_dir}")

    def load_file_list(self, file_list_path, matcher):
        if not os.path.exists(file_list_path):
            return
        
        count = 0
        try:
            with open(file_list_path, 'r', encoding='utf-8') as f:
                for line in f:
                    filename = line.strip()
                    if not filename: continue
                    # Only pre-match if we haven't already
                    if filename not in self.filename_to_record:
                        best = matcher.find_matches(filename, fallback_only=True)
                        if best:
                            self.filename_to_record[filename] = best[0]
                            count += 1
        except Exception as e:
            print(f"Error loading file list {file_list_path}: {e}")
        print(f"Pre-matched {count} files from {file_list_path}")

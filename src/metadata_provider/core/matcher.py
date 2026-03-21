import re
from .utils import normalize, get_field

class MetadataMatcher:
    def __init__(self, loader):
        self.loader = loader

    def find_matches(self, query, fallback_only=False):
        # 1. Check pre-matched filename map first (unless we are doing a fallback search)
        if not fallback_only and query in self.loader.filename_to_record:
            return [self.loader.filename_to_record[query]]

        # 2. Proceed with scoring logic
        query_norm = normalize(query)
        results = []
        
        # Extract numbers from query for boosting
        num_match = re.search(r'(?:^|[^a-zA-Z0-9])(\d+)(?:[^a-zA-Z0-9]|$)', query)
        query_num = num_match.group(1).lstrip('0') if num_match else None

        for r in self.loader.all_records:
            score = 0
            title = get_field(r, 'title')
            number = get_field(r, 'number')
            source = r.get('_source', '')
            
            t_norm = normalize(title)
            n_norm = normalize(number)
            
            # Title match
            if t_norm and t_norm in query_norm:
                score += 50
                if t_norm == query_norm: score += 50
                
            # Number match
            if query_num and n_norm:
                if query_num == n_norm.lstrip('0'):
                    score += 40
            
            # Source match
            if normalize(source) in query_norm:
                score += 10
                
            if score > 30:
                results.append((score, r))
                
        results.sort(key=lambda x: x[0], reverse=True)
        return [r[1] for r in results[:10]]

    def get_cover_filename(self, record, query):
        # 1. Try matching query
        q_norm = normalize(query)
        if q_norm in self.loader.image_index:
            return self.loader.image_index[q_norm]
        
        # 2. Try record title
        t_norm = normalize(get_field(record, 'title'))
        if t_norm in self.loader.image_index:
            return self.loader.image_index[t_norm]
            
        # 3. Try record code
        src = record.get('_source', '')
        num = get_field(record, 'number')
        if src and num:
            short_src = re.sub(r'[^A-Z]', '', src)
            code_key = normalize(short_src + num.replace('.', ''))
            if code_key in self.loader.image_index:
                return self.loader.image_index[code_key]
                
        return None

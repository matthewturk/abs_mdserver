import argparse
from .core.loader import MetadataLoader
from .core.matcher import MetadataMatcher
from .server import create_app

def main():
    parser = argparse.ArgumentParser(description='Generic Metadata Provider for Audiobookshelf')
    parser.add_argument('--metadata-dir', default='.', help='Directory containing JSON/CSV files')
    parser.add_argument('--images-dir', default='images', help='Directory containing cover images')
    parser.add_argument('--file-list', default='files.txt', help='Path to a file containing known PDF filenames')
    parser.add_argument('--port', type=int, default=5000, help='Port to run the server on')
    parser.add_argument('--track-missing', action='store_true', help='Track queries that return no results')
    
    args = parser.parse_args()
    
    loader = MetadataLoader(args.metadata_dir, args.images_dir)
    loader.index_images()
    loader.load_all_metadata()
    
    matcher = MetadataMatcher(loader)
    
    # Pre-match the file list
    loader.load_file_list(args.file_list, matcher)
    
    app = create_app(loader, matcher, track_missing=args.track_missing)
    app.run(host='0.0.0.0', port=args.port)

if __name__ == '__main__':
    main()

# Generic Metadata Provider for Audiobookshelf

A flexible, extensible metadata provider for Audiobookshelf that matches PDF filenames to records in JSON or CSV files and serves cover images.

## Features

- **Generic Format Support**: Loads any `.json` or `.csv` files in the specified directory.
- **Smart Matching**: Uses normalized titles, module numbers, and product codes (like GMG numbers) for high-accuracy identification.
- **Filename Pre-matching**: Supports a `files.txt` list of known PDF filenames to ensure 100% accuracy for your existing library.
- **Configurable Paths**: Easily specify where your metadata files, images, and file lists are located via CLI arguments.
- **Missing Metadata Tracking**: Optionally generate template records for any books that couldn't be automatically matched.

## Installation

1. Ensure you have Python 3.x installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Execution
Start the server with the default settings (current directory for metadata, `images/` for covers, `files.txt` for pre-matching):
```bash
python3 -m src.metadata_provider.main
```

### Custom Directories and File Lists
Specify where your files are located:
```bash
python3 -m src.metadata_provider.main \
    --metadata-dir /path/to/my/json_files \
    --images-dir /path/to/my/covers \
    --file-list /path/to/my/files.txt \
    --port 5000
```

### Tracking Missing Records
Enable tracking to generate a `missing_metadata.json` file in your metadata directory containing templates for unidentified books:
```bash
python3 -m src.metadata_provider.main --track-missing
```

## Audiobookshelf Integration

1. Go to your Audiobookshelf **Settings** > **Metadata Providers**.
2. Click **Add Custom Provider**.
3. Set the **Search URL** to:
   `http://<your-server-ip>:5000/search?query={{title}}`
4. Save the provider.
5. In your Library settings, ensure this new provider is enabled for matching.

## Supported Metadata Fields

The application automatically maps common field names from your JSON/CSV files:
- **Title**: `Title`, `title`, `book_title`, `Module`
- **Author**: `Author(s)`, `Author`, `author`, `Writer`
- **Number**: `Number`, `number`, `ID`, `Code`, `#`
- **Year**: `Publication Date`, `Year`, `published_year`
- **Description**: `Notes`, `Description`, `summary`, `Levels`

## License

This project is licensed under the BSD 3-Clause License - see the [LICENSE](LICENSE) file for details.

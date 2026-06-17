Raw downloaded public data sources are stored here.

Use:
python source_downloader.py download <url1> <url2> ...
python source_downloader.py inspect

The downloader records source URL, saved file path, SHA-256 hash, and extracted files
in provenance.json. KANOON uses this provenance to keep the project source-bound.

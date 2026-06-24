import pandas as pd
import hashlib
import logging

logger = logging.getLogger('apps.uploaded_files.parsers')

class FileParser:
    @staticmethod
    def get_file_hash(file_path):
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    @staticmethod
    def parse_in_chunks(file_path, chunk_size=10000):
        logger.info(f"Initiating chunked parse for {file_path}")
        if file_path.endswith('.csv'):
            return pd.read_csv(file_path, chunksize=chunk_size)
        elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            # Load full excel into memory, then yield chunks
            df = pd.read_excel(file_path)
            def chunk_generator():
                for i in range(0, len(df), chunk_size):
                    yield df.iloc[i:i+chunk_size].copy()
            return chunk_generator()
        else:
            raise ValueError("Unsupported file format. Only CSV and Excel are supported.")

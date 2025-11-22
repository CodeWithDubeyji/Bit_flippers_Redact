from typing import List, Dict
import pandas as pd
from fastapi import UploadFile, HTTPException
import io

class CSVParser:
    """Parse and validate CSV uploads for bulk transaction analysis"""
    
    REQUIRED_COLUMNS = ['sender_address', 'receiver_address', 'value', 'gas_used']
    OPTIONAL_COLUMNS = [
        'tx_hash', 'gas_price', 'block_number', 'timestamp', 
        'nonce', 'transaction_index', 'cumulative_gas_used'
    ]
    MAX_ROWS = 50000
    
    async def parse(self, file: UploadFile) -> List[Dict]:
        """
        Parse CSV file and return list of transaction dictionaries.
        
        Args:
            file: FastAPI UploadFile object
        
        Returns:
            List of transaction dictionaries
        
        Raises:
            HTTPException: If CSV is invalid or too large
        """
        # Read file content
        content = await file.read()
        
        try:
            # Parse CSV
            df = pd.read_csv(io.BytesIO(content))
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid CSV format: {str(e)}"
            )
        
        # Validate row count
        if len(df) > self.MAX_ROWS:
            raise HTTPException(
                status_code=400,
                detail=f"CSV too large. Maximum {self.MAX_ROWS} rows allowed, got {len(df)}"
            )
        
        if len(df) == 0:
            raise HTTPException(
                status_code=400,
                detail="CSV file is empty"
            )
        
        # Validate required columns
        missing_cols = [col for col in self.REQUIRED_COLUMNS if col not in df.columns]
        if missing_cols:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required columns: {', '.join(missing_cols)}"
            )
        
        # Convert to list of dictionaries
        transactions = []
        for idx, row in df.iterrows():
            try:
                tx = self._parse_row(row)
                transactions.append(tx)
            except ValueError as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid data in row {idx + 2}: {str(e)}"
                )
        
        return transactions
    
    def _parse_row(self, row: pd.Series) -> Dict:
        """Parse a single CSV row into transaction dict"""
        tx = {}
        
        # Required fields
        tx['sender_address'] = str(row['sender_address']).strip()
        tx['receiver_address'] = str(row['receiver_address']).strip()
        tx['value'] = float(row['value'])
        tx['gas_used'] = int(row['gas_used'])
        
        # Validate addresses
        if not tx['sender_address'].startswith('0x') or len(tx['sender_address']) != 42:
            raise ValueError(f"Invalid sender address: {tx['sender_address']}")
        if not tx['receiver_address'].startswith('0x') or len(tx['receiver_address']) != 42:
            raise ValueError(f"Invalid receiver address: {tx['receiver_address']}")
        
        # Validate numbers
        if tx['value'] < 0:
            raise ValueError("Value must be non-negative")
        if tx['gas_used'] < 0:
            raise ValueError("Gas used must be non-negative")
        
        # Optional fields
        for col in self.OPTIONAL_COLUMNS:
            if col in row and pd.notna(row[col]):
                if col in ['gas_price', 'value']:
                    tx[col] = float(row[col])
                elif col in ['block_number', 'nonce', 'transaction_index', 'cumulative_gas_used']:
                    tx[col] = int(row[col])
                else:
                    tx[col] = str(row[col])
        
        # Set default gas_price if not provided
        if 'gas_price' not in tx:
            tx['gas_price'] = 50.0  # Default 50 Gwei
        
        return tx
    
    def generate_sample_csv(self) -> str:
        """Generate sample CSV template"""
        sample_data = {
            'tx_hash': ['0xabc123...', '0xdef456...'],
            'sender_address': ['0x742d35Cc6634C0532925a3b844bc454e4438f44e', 
                              '0x8f3bC2d910e5a1b4c3d8e2f7a9c6b5d4e3f2a1b0'],
            'receiver_address': ['0x1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t', 
                                '0x9z8y7x6w5v4u3t2s1r0q9p8o7n6m5l4k3j2i1h0g'],
            'value': [2.5, 0.1],
            'gas_used': [21000, 45000],
            'gas_price': [50, 30],
            'block_number': [18942847, 18942850]
        }
        
        df = pd.DataFrame(sample_data)
        return df.to_csv(index=False)

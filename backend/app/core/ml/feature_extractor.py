from typing import Dict, Any
import numpy as np
from datetime import datetime

class FeatureExtractor:
    """Extract 79 features from transaction data for ML model"""
    
    def __init__(self):
        self.feature_names = self._get_feature_names()
    
    async def extract(self, transaction_data: dict) -> np.ndarray:
        """
        Extract features from transaction data.
        
        Args:
            transaction_data: Dictionary with transaction fields
        
        Returns:
            numpy array of 79 features
        """
        features = {}
        
        # Basic features (8 features)
        features.update(self._extract_basic_features(transaction_data))
        
        # Gas metrics (5 features)
        features.update(self._extract_gas_features(transaction_data))
        
        # Temporal features (3 features)
        features.update(self._extract_temporal_features(transaction_data))
        
        # Value features (4 features)
        features.update(self._extract_value_features(transaction_data))
        
        # Address features (5 features)
        features.update(self._extract_address_features(transaction_data))
        
        # DeFi protocol features (10 features)
        features.update(self._extract_defi_features(transaction_data))
        
        # Event-based features (8 features)
        features.update(self._extract_event_features(transaction_data))
        
        # Multi-chain features (6 features)
        features.update(self._extract_multichain_features(transaction_data))
        
        # Network features (15 features)
        features.update(self._extract_network_features(transaction_data))
        
        # Behavioral features (15 features)
        features.update(self._extract_behavioral_features(transaction_data))
        
        # Convert to numpy array in correct order
        feature_array = np.array([features[name] for name in self.feature_names])
        
        return feature_array
    
    def _extract_basic_features(self, data: dict) -> dict:
        """Extract basic transaction features"""
        return {
            'value': float(data.get('value', 0)),
            'gas_used': float(data.get('gas_used', 0)),
            'gas_price': float(data.get('gas_price', 0)),
            'block_number': float(data.get('block_number', 0)),
            'nonce': float(data.get('nonce', 0)),
            'transaction_index': float(data.get('transaction_index', 0)),
            'has_block_number': 1.0 if data.get('block_number') else 0.0,
            'has_timestamp': 1.0 if data.get('timestamp') else 0.0,
        }
    
    def _extract_gas_features(self, data: dict) -> dict:
        """Extract gas-related features"""
        gas_used = float(data.get('gas_used', 0))
        gas_price = float(data.get('gas_price', 0))
        
        return {
            'total_gas_cost': gas_used * gas_price,
            'gas_efficiency': gas_used / max(gas_price, 1),
            'is_high_gas': 1.0 if gas_price > 100 else 0.0,  # >100 Gwei
            'is_low_gas': 1.0 if gas_price < 20 else 0.0,   # <20 Gwei
            'cumulative_gas_used': float(data.get('cumulative_gas_used', gas_used)),
        }
    
    def _extract_temporal_features(self, data: dict) -> dict:
        """Extract time-based features"""
        timestamp = data.get('timestamp')
        
        if timestamp:
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            hour = timestamp.hour
            day_of_week = timestamp.weekday()
        else:
            hour = 12  # Default midday
            day_of_week = 3  # Default Wednesday
        
        return {
            'hour_of_day': float(hour),
            'day_of_week': float(day_of_week),
            'is_weekend': 1.0 if day_of_week >= 5 else 0.0,
        }
    
    def _extract_value_features(self, data: dict) -> dict:
        """Extract value-based features"""
        value = float(data.get('value', 0))
        
        return {
            'value_log': np.log1p(value),  # Log transformation
            'is_large_value': 1.0 if value > 10 else 0.0,  # >10 ETH
            'is_micro_value': 1.0 if value < 0.01 else 0.0,  # <0.01 ETH
            'is_zero_value': 1.0 if value == 0 else 0.0,
        }
    
    def _extract_address_features(self, data: dict) -> dict:
        """Extract address-based features"""
        sender = data.get('sender_address', '0x' + '0' * 40)
        receiver = data.get('receiver_address', '0x' + '0' * 40)
        
        return {
            'sender_entropy': self._calculate_address_entropy(sender),
            'receiver_entropy': self._calculate_address_entropy(receiver),
            'address_similarity': self._calculate_address_similarity(sender, receiver),
            'is_contract_receiver': 1.0 if receiver.startswith('0x0') else 0.0,
            'same_address': 1.0 if sender == receiver else 0.0,
        }
    
    def _extract_defi_features(self, data: dict) -> dict:
        """Extract DeFi protocol interaction features"""
        # These would be real protocol detections in production
        return {
            'is_uniswap_tx': 0.0,  # Would check if receiver is Uniswap contract
            'is_aave_tx': 0.0,     # Would check Aave protocol interaction
            'is_compound_tx': 0.0, # Would check Compound interaction
            'is_sushiswap_tx': 0.0,# Would check SushiSwap interaction
            'is_curve_tx': 0.0,    # Would check Curve interaction
            'is_yearn_tx': 0.0,    # Would check Yearn interaction
            'is_makerdao_tx': 0.0, # Would check MakerDAO interaction
            'is_1inch_tx': 0.0,    # Would check 1inch interaction
            'is_pancakeswap_tx': 0.0, # Would check PancakeSwap interaction
            'protocol_complexity': 0.0,  # Number of protocols involved
        }
    
    def _extract_event_features(self, data: dict) -> dict:
        """Extract event-based features"""
        # These would analyze transaction logs/events in production
        return {
            'event_count': 0.0,      # Number of events emitted
            'has_transfer_event': 0.0, # ERC20 Transfer event
            'has_approval_event': 0.0, # ERC20 Approval event
            'has_swap_event': 0.0,    # DEX swap event
            'has_liquidity_event': 0.0, # Liquidity add/remove event
            'has_stake_event': 0.0,   # Staking event
            'has_unstake_event': 0.0, # Unstaking event
            'event_value_sum': 0.0,   # Sum of values in events
        }
    
    def _extract_multichain_features(self, data: dict) -> dict:
        """Extract multi-chain features"""
        # These would check cross-chain interactions in production
        return {
            'is_bridge_tx': 0.0,     # Cross-chain bridge transaction
            'bridge_protocol': 0.0,  # Which bridge protocol
            'source_chain': 1.0,     # Ethereum mainnet
            'target_chain': 0.0,     # Target chain ID
            'bridge_fee': 0.0,       # Bridge fee amount
            'is_multichain_dex': 0.0,# Multi-chain DEX interaction
        }
    
    def _extract_network_features(self, data: dict) -> dict:
        """Extract network-level features"""
        # These would analyze network state in production
        return {
            'network_congestion': 0.5,  # Network congestion level
            'gas_price_percentile': 0.7, # Gas price percentile
            'block_utilization': 0.8,    # Block space utilization
            'pending_tx_count': 1000.0,  # Pending transactions
            'network_hashrate': 1000000.0, # Network hashrate
            'uncle_rate': 0.02,          # Uncle block rate
            'miner_concentration': 0.3,  # Mining power concentration
            'tx_pool_size': 5000.0,      # Transaction pool size
            'avg_block_time': 13.5,      # Average block time
            'difficulty_adjustment': 0.1, # Difficulty adjustment
            'network_value_locked': 100000000.0, # TVL
            'active_addresses': 500000.0, # Active addresses
            'new_addresses': 10000.0,    # New addresses today
            'tx_volume_24h': 1000000.0,  # 24h transaction volume
            'market_cap': 200000000000.0, # ETH market cap
        }
    
    def _extract_behavioral_features(self, data: dict) -> dict:
        """Extract behavioral pattern features"""
        # These would analyze historical behavior in production
        sender = data.get('sender_address', '')
        receiver = data.get('receiver_address', '')
        
        return {
            'sender_tx_count_24h': 10.0,    # Sender's tx count last 24h
            'sender_avg_value': 1.5,        # Sender's average tx value
            'sender_unique_receivers': 5.0, # Unique receivers
            'receiver_tx_count_24h': 8.0,   # Receiver's tx count
            'receiver_avg_value': 2.0,      # Receiver's average value
            'receiver_unique_senders': 3.0, # Unique senders
            'address_age_days': 365.0,      # Address age in days
            'first_tx_days_ago': 300.0,     # Days since first tx
            'last_tx_hours_ago': 2.0,       # Hours since last tx
            'tx_frequency_hourly': 0.1,     # Transactions per hour
            'value_consistency': 0.8,       # Value pattern consistency
            'time_pattern_score': 0.6,      # Time-based pattern score
            'behavioral_anomaly': 0.2,      # Behavioral anomaly score
            'risk_history_score': 0.1,      # Historical risk score
            'interaction_pattern': 0.7,     # Interaction pattern score
        }
    
    def _calculate_address_entropy(self, address: str) -> float:
        """Calculate entropy of address (simple heuristic)"""
        if not address or len(address) < 10:
            return 0.0
        unique_chars = len(set(address.lower()))
        return float(unique_chars) / 16.0  # Normalize to 0-1
    
    def _calculate_address_similarity(self, addr1: str, addr2: str) -> float:
        """Calculate similarity between addresses"""
        if not addr1 or not addr2:
            return 0.0
        matching_chars = sum(c1 == c2 for c1, c2 in zip(addr1.lower(), addr2.lower()))
        return float(matching_chars) / max(len(addr1), len(addr2))
    
    def _get_feature_names(self) -> list:
        """Get ordered list of all feature names"""
        basic = ['value', 'gas_used', 'gas_price', 'block_number', 'nonce', 
                'transaction_index', 'has_block_number', 'has_timestamp']
        gas = ['total_gas_cost', 'gas_efficiency', 'is_high_gas', 'is_low_gas', 
               'cumulative_gas_used']
        temporal = ['hour_of_day', 'day_of_week', 'is_weekend']
        value = ['value_log', 'is_large_value', 'is_micro_value', 'is_zero_value']
        address = ['sender_entropy', 'receiver_entropy', 'address_similarity', 
                   'is_contract_receiver', 'same_address']
        defi = ['is_uniswap_tx', 'is_aave_tx', 'is_compound_tx', 'is_sushiswap_tx',
                'is_curve_tx', 'is_yearn_tx', 'is_makerdao_tx', 'is_1inch_tx',
                'is_pancakeswap_tx', 'protocol_complexity']
        event = ['event_count', 'has_transfer_event', 'has_approval_event', 'has_swap_event',
                 'has_liquidity_event', 'has_stake_event', 'has_unstake_event', 'event_value_sum']
        multichain = ['is_bridge_tx', 'bridge_protocol', 'source_chain', 'target_chain',
                      'bridge_fee', 'is_multichain_dex']
        network = ['network_congestion', 'gas_price_percentile', 'block_utilization',
                   'pending_tx_count', 'network_hashrate', 'uncle_rate', 'miner_concentration',
                   'tx_pool_size', 'avg_block_time', 'difficulty_adjustment', 'network_value_locked',
                   'active_addresses', 'new_addresses', 'tx_volume_24h', 'market_cap']
        behavioral = ['sender_tx_count_24h', 'sender_avg_value', 'sender_unique_receivers',
                      'receiver_tx_count_24h', 'receiver_avg_value', 'receiver_unique_senders',
                      'address_age_days', 'first_tx_days_ago', 'last_tx_hours_ago',
                      'tx_frequency_hourly', 'value_consistency', 'time_pattern_score',
                      'behavioral_anomaly', 'risk_history_score', 'interaction_pattern']
        
        return basic + gas + temporal + value + address + defi + event + multichain + network + behavioral

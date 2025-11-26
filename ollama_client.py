"""
Ollama Client Module for Ghost Trader Pro V3
Interface to local Llama3 model for trading decisions
"""
import logging
import requests
import json
from typing import Dict, Optional

from config import API_CONFIG, REAL_TRADING_SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class OllamaClient:
    """
    Client for interacting with Ollama/Llama3 model
    """
    
    def __init__(self, mock_mode: bool = False):
        """
        Initialize Ollama client with Dual-AI support
        """
        self.ollama_url = API_CONFIG['ollama_url']
        self.llama_model = API_CONFIG['ollama_model']
        self.phi_model = API_CONFIG.get('phi_model', 'phi3:latest')
        
        # Check availability
        self.ollama_available = self._check_ollama_available()
        
        if self.ollama_available:
            self.mock_mode = False
            logger.info(f"✅ Dual-AI CONNECTED: {self.llama_model} (Main) + {self.phi_model} (Analyzer)")
        else:
            self.mock_mode = True
            logger.warning("⚠️  Ollama not available - using intelligent fallback mode")
        
        from config import REAL_TRADING_SYSTEM_PROMPT, PHI_ANALYZER_PROMPT
        self.llama_prompt = REAL_TRADING_SYSTEM_PROMPT
        self.phi_prompt = PHI_ANALYZER_PROMPT

    def _check_ollama_available(self) -> bool:
        """Checks if Ollama server is running and accessible."""
        try:
            test_url = self.ollama_url.replace('/api/generate', '/api/tags')
            response = requests.get(test_url, timeout=3)
            if response.status_code == 200:
                data = response.json()
                models = [m.get('name', '') for m in data.get('models', [])]
                has_llama = any('llama3' in m for m in models)
                has_phi = any('phi' in m for m in models)
                
                if has_llama and has_phi:
                    return True
                elif has_llama:
                    logger.warning("⚠️  Phi model missing - Dual-AI will be limited")
                    return True
                return False
            return False
        except requests.exceptions.RequestException:
            return False

    def query_model(self, model: str, prompt: str, system_prompt: str = None, timeout: int = 120) -> Dict:
        """Generic query method for any Ollama model"""
        if self.mock_mode:
            return self._mock_response(prompt)

        try:
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "system": system_prompt
            }
            
            response = requests.post(self.ollama_url, json=payload, timeout=timeout)
            
            if response.status_code == 200:
                result = response.json()
                return self._parse_response(result.get('response', ''))
            else:
                logger.error(f"Model {model} failed: {response.status_code}")
                return {}
                
        except Exception as e:
            logger.error(f"Query error for {model}: {e}")
            return {}

    def analyze_trade(self, symbol: str, live_data: Dict, learning_insights: Dict) -> Dict:
        """
        Execute Dual-AI Recursive Loop:
        1. Phi analyzes data -> Predictions
        2. Llama receives Phi's preds + Strategy -> Decision
        """
        # Step 1: Phi Analysis
        phi_input = {
            'symbol': symbol,
            'price': live_data.get('price'),
            'rsi': live_data.get('rsi'),
            'sentiment': live_data.get('sentiment'),
            'whales': live_data.get('whale_factor'),
            'history': learning_insights.get('insights')
        }
        
        phi_prompt = self.phi_prompt.replace('{data_json}', json.dumps(phi_input, default=str))
        phi_pred = self.query_model(self.phi_model, phi_prompt, system_prompt="You are a data analyzer.")
        
        # Fallback for Phi
        if not phi_pred:
            phi_pred = {"prob_up": 0.5, "exp_return": 0.0, "rationale": "Phi unavailable"}
            
        logger.info(f"🧠 Phi Analysis: {phi_pred.get('rationale', 'No rationale')} (Prob Up: {phi_pred.get('prob_up', 0):.2f})")

        # Step 2: Llama Decision (Orchestrator)
        llama_input = f"""
        Analyze trading opportunity for {symbol}:
        
        PHI PREDICTION:
        {json.dumps(phi_pred, indent=2, default=str)}
        
        MARKET DATA:
        {json.dumps(live_data, indent=2, default=str)}
        
        LEARNING INSIGHTS:
        {json.dumps(learning_insights, indent=2, default=str)}
        
        Execute trade decision based on Dual-AI consensus.
        """
        
        decision = self.query_model(self.llama_model, llama_input, system_prompt=self.llama_prompt)
        
        # Merge Phi prediction into result for logging
        if decision:
            decision['phi_prediction'] = phi_pred
            
        return decision or self._mock_response(llama_input)

    def _parse_response(self, response_text: str) -> Dict:
        """Parse JSON response"""
        try:
            if '{' in response_text and '}' in response_text:
                start = response_text.find('{')
                end = response_text.rfind('}') + 1
                return json.loads(response_text[start:end])
        except:
            pass
        return {"raw_response": response_text}

    def _mock_response(self, prompt: str) -> Dict:
        """Mock response for testing"""
        return {
            "decision": "hold",
            "confidence": 0.5,
            "reasoning": "Mock mode - holding",
            "phi_prediction": {"prob_up": 0.5, "exp_return": 0.0}
        }

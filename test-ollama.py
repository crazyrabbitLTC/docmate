#!/usr/bin/env python3
"""
Test Ollama connection and API calls
"""

import asyncio
import aiohttp
import json
import requests

async def test_ollama_async():
    """Test async Ollama request"""
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "llama3.2:1b",
        "prompt": "Clean this text by removing navigation: 'Home Navigation Menu Contact About Documentation Content Here Footer'",
        "stream": False,
        "options": {
            "num_predict": 100,
            "temperature": 0.1
        }
    }
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(url, json=payload) as response:
                print(f"Status: {response.status}")
                if response.status == 200:
                    result = await response.json()
                    print(f"Response: {result.get('response', 'No response')}")
                    return result.get("response", "")
                else:
                    print(f"Error: {response.status}")
                    text = await response.text()
                    print(f"Error text: {text}")
                    return ""
        except Exception as e:
            print(f"Exception: {e}")
            return ""

def test_ollama_sync():
    """Test sync Ollama request"""
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "llama3.2:1b",
        "prompt": "Clean this text by removing navigation: 'Home Navigation Menu Contact About Documentation Content Here Footer'",
        "stream": False,
        "options": {
            "num_predict": 100,
            "temperature": 0.1
        }
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"Sync Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Sync Response: {result.get('response', 'No response')}")
            return result.get("response", "")
        else:
            print(f"Sync Error: {response.status_code}")
            print(f"Sync Error text: {response.text}")
            return ""
    except Exception as e:
        print(f"Sync Exception: {e}")
        return ""

if __name__ == "__main__":
    print("=== Testing Sync Request ===")
    test_ollama_sync()
    
    print("\n=== Testing Async Request ===")
    asyncio.run(test_ollama_async())
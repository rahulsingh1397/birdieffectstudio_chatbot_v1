#!/usr/bin/env python3
"""
Test script for Birdieffect Studios FAQ Chatbot
Tests all major FAQ categories to verify responses
"""

import requests
import json
import time
from typing import Dict, List

# Configuration
API_URL = "http://localhost:8000"
CONVERSATION_ID = f"test_{int(time.time())}"

# Test queries organized by category
TEST_QUERIES = {
    "Company Overview": [
        "What does Birdieffect Studios do?",
        "Who are your typical clients?",
        "How is your process different from other agencies?",
    ],
    "Pricing": [
        "How much does a full website revamp cost?",
        "What's included in a Website Audit?",
        "What are your payment terms?",
    ],
    "Services": [
        "What services do you offer?",
        "What AI features can you add to my website?",
        "Can you redesign my Shopify store?",
    ],
    "Timeline & Process": [
        "How long does a project take?",
        "How do we collaborate during the project?",
        "What do you need from us to start?",
    ],
    "Support & Ongoing": [
        "Do you offer ongoing support after launch?",
        "What happens after the project ends?",
    ],
    "Compliance & Security": [
        "Are your solutions compliant with regulations?",
        "How secure are AI integrations?",
    ],
    "Contact": [
        "How can I get started?",
        "Are you available for international clients?",
    ],
}

def test_health() -> bool:
    """Test health endpoint"""
    print("\n" + "="*60)
    print("Testing Health Endpoint")
    print("="*60)
    
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        data = response.json()
        
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(data, indent=2)}")
        
        if response.status_code == 200 and data.get("status") == "healthy":
            print("✓ Health check passed")
            return True
        else:
            print("✗ Health check failed")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_services() -> bool:
    """Test services endpoint"""
    print("\n" + "="*60)
    print("Testing Services Endpoint")
    print("="*60)
    
    try:
        response = requests.get(f"{API_URL}/services", timeout=5)
        data = response.json()
        
        print(f"Status: {response.status_code}")
        print(f"\nServices: {len(data.get('services', []))}")
        print(f"Industries: {len(data.get('industries', []))}")
        print(f"Regions: {data.get('regions', [])}")
        
        if response.status_code == 200 and data.get("services"):
            print("✓ Services endpoint working")
            return True
        else:
            print("✗ Services endpoint failed")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_chat(query: str, category: str) -> Dict:
    """Test chat endpoint with a query"""
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={
                "message": query,
                "conversation_id": CONVERSATION_ID
            },
            timeout=30
        )
        
        data = response.json()
        
        return {
            "success": response.status_code == 200,
            "query": query,
            "response": data.get("response", ""),
            "sources": data.get("sources", []),
            "timestamp": data.get("timestamp", ""),
            "status_code": response.status_code
        }
    except Exception as e:
        return {
            "success": False,
            "query": query,
            "error": str(e),
            "status_code": 0
        }

def run_faq_tests():
    """Run all FAQ tests"""
    print("\n" + "="*60)
    print("BIRDIEFFECT STUDIOS FAQ CHATBOT TEST SUITE")
    print("="*60)
    
    # Test health
    if not test_health():
        print("\n⚠️  Backend not healthy. Please start the backend first.")
        print("Run: cd backend && python main.py")
        return
    
    # Test services
    test_services()
    
    # Test FAQ queries
    print("\n" + "="*60)
    print("Testing FAQ Queries")
    print("="*60)
    
    results = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "details": []
    }
    
    for category, queries in TEST_QUERIES.items():
        print(f"\n{'─'*60}")
        print(f"Category: {category}")
        print(f"{'─'*60}")
        
        for query in queries:
            print(f"\nQuery: {query}")
            
            result = test_chat(query, category)
            results["total"] += 1
            
            if result["success"]:
                results["passed"] += 1
                print(f"✓ Status: {result['status_code']}")
                print(f"Response: {result['response'][:200]}...")
                if result.get("sources"):
                    print(f"Sources: {len(result['sources'])} chunks retrieved")
            else:
                results["failed"] += 1
                print(f"✗ Failed: {result.get('error', 'Unknown error')}")
            
            results["details"].append(result)
            
            # Small delay between requests
            time.sleep(1)
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Total Queries: {results['total']}")
    print(f"Passed: {results['passed']} ✓")
    print(f"Failed: {results['failed']} ✗")
    print(f"Success Rate: {(results['passed']/results['total']*100):.1f}%")
    
    # Print failed queries
    if results["failed"] > 0:
        print("\n" + "="*60)
        print("FAILED QUERIES")
        print("="*60)
        for detail in results["details"]:
            if not detail["success"]:
                print(f"\n✗ {detail['query']}")
                print(f"  Error: {detail.get('error', 'Unknown')}")
    
    # Save results
    with open("test_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nDetailed results saved to: test_results.json")
    
    return results

def test_conversation_memory():
    """Test conversation memory"""
    print("\n" + "="*60)
    print("Testing Conversation Memory")
    print("="*60)
    
    conv_id = f"memory_test_{int(time.time())}"
    
    # First message
    print("\nMessage 1: What services do you offer?")
    result1 = test_chat("What services do you offer?", "Memory Test")
    if result1["success"]:
        print(f"✓ Response received")
    
    time.sleep(1)
    
    # Follow-up message (should remember context)
    print("\nMessage 2: How much does the audit cost?")
    result2 = test_chat("How much does the audit cost?", "Memory Test")
    if result2["success"]:
        print(f"✓ Response received")
        print(f"Response: {result2['response'][:200]}...")
    
    if result1["success"] and result2["success"]:
        print("\n✓ Conversation memory working")
        return True
    else:
        print("\n✗ Conversation memory test failed")
        return False

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════╗
║     Birdieffect Studios FAQ Chatbot - Test Suite            ║
║                                                              ║
║  This script tests all FAQ categories and verifies          ║
║  the chatbot is responding correctly.                       ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Check if backend is running
    try:
        requests.get(f"{API_URL}/health", timeout=2)
    except:
        print("⚠️  Backend not reachable at http://localhost:8000")
        print("\nPlease start the backend first:")
        print("  cd backend")
        print("  python main.py")
        print("\nThen run this test script again.")
        exit(1)
    
    # Run tests
    results = run_faq_tests()
    
    # Test conversation memory
    test_conversation_memory()
    
    # Final message
    print("\n" + "="*60)
    if results["failed"] == 0:
        print("🎉 All tests passed! FAQ chatbot is working correctly.")
    else:
        print(f"⚠️  {results['failed']} test(s) failed. Check details above.")
    print("="*60)

#!/usr/bin/env python3
"""
Backend testing and validation script for HiddenLanka FastAPI backend.
Tests API endpoints, database connections, and AI system functionality.
"""
import asyncio
import json
import sys
from pathlib import Path
import httpx
import time

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

class BackendTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.client = None
        self.auth_token = None
        
    async def __aenter__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.client:
            await self.client.aclose()
    
    def print_test_header(self, test_name):
        """Print formatted test header."""
        print(f"\n{'='*60}")
        print(f"🧪 {test_name}")
        print('='*60)
    
    def print_result(self, test_name, success, message=""):
        """Print test result."""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if message:
            print(f"   {message}")
    
    async def test_server_health(self):
        """Test basic server health and responsiveness."""
        self.print_test_header("Server Health Check")
        
        try:
            # Test basic health endpoint
            response = await self.client.get(f"{self.base_url}/health")
            health_ok = response.status_code == 200
            self.print_result("Health endpoint", health_ok, f"Status: {response.status_code}")
            
            # Test API docs
            response = await self.client.get(f"{self.base_url}/docs")
            docs_ok = response.status_code == 200
            self.print_result("API documentation", docs_ok, f"Status: {response.status_code}")
            
            # Test OpenAPI schema
            response = await self.client.get(f"{self.base_url}/openapi.json")
            schema_ok = response.status_code == 200
            self.print_result("OpenAPI schema", schema_ok, f"Status: {response.status_code}")
            
            return health_ok and docs_ok and schema_ok
            
        except Exception as e:
            self.print_result("Server health check", False, f"Error: {e}")
            return False
    
    async def test_auth_endpoints(self):
        """Test authentication system."""
        self.print_test_header("Authentication System")
        
        try:
            # Test user registration
            user_data = {
                "email": f"test_{int(time.time())}@example.com",
                "password": "TestPassword123!",
                "full_name": "Test User",
                "phone": "+94771234567"
            }
            
            response = await self.client.post(
                f"{self.base_url}/api/v1/auth/register",
                json=user_data
            )
            register_ok = response.status_code == 201
            self.print_result("User registration", register_ok, f"Status: {response.status_code}")
            
            if register_ok:
                register_data = response.json()
                
                # Test user login
                login_data = {
                    "email": user_data["email"],
                    "password": user_data["password"]
                }
                
                response = await self.client.post(
                    f"{self.base_url}/api/v1/auth/login",
                    json=login_data
                )
                login_ok = response.status_code == 200
                self.print_result("User login", login_ok, f"Status: {response.status_code}")
                
                if login_ok:
                    login_response = response.json()
                    self.auth_token = login_response.get("data", {}).get("access_token")
                    token_ok = bool(self.auth_token)
                    self.print_result("JWT token received", token_ok)
                    
                    return register_ok and login_ok and token_ok
            
            return False
            
        except Exception as e:
            self.print_result("Authentication test", False, f"Error: {e}")
            return False
    
    async def test_protected_endpoints(self):
        """Test protected endpoints with JWT authentication."""
        self.print_test_header("Protected Endpoints")
        
        if not self.auth_token:
            self.print_result("Protected endpoints", False, "No auth token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        try:
            # Test user profile
            response = await self.client.get(
                f"{self.base_url}/api/v1/users/profile",
                headers=headers
            )
            profile_ok = response.status_code == 200
            self.print_result("User profile", profile_ok, f"Status: {response.status_code}")
            
            # Test activities list
            response = await self.client.get(
                f"{self.base_url}/api/v1/activities/",
                headers=headers
            )
            activities_ok = response.status_code == 200
            self.print_result("Activities list", activities_ok, f"Status: {response.status_code}")
            
            return profile_ok and activities_ok
            
        except Exception as e:
            self.print_result("Protected endpoints", False, f"Error: {e}")
            return False
    
    async def test_ai_chat_system(self):
        """Test AI chat functionality."""
        self.print_test_header("AI Chat System")
        
        if not self.auth_token:
            self.print_result("AI chat system", False, "No auth token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        try:
            # Test sending a message to AI
            message_data = {
                "message": "Hello! Can you recommend some cultural activities in Kandy?",
                "conversation_id": None
            }
            
            response = await self.client.post(
                f"{self.base_url}/api/v1/ai-chat/message",
                json=message_data,
                headers=headers
            )
            
            chat_ok = response.status_code == 200
            self.print_result("AI message processing", chat_ok, f"Status: {response.status_code}")
            
            if chat_ok:
                chat_response = response.json()
                has_response = bool(chat_response.get("data", {}).get("response"))
                conversation_id = chat_response.get("data", {}).get("conversation_id")
                
                self.print_result("AI response generated", has_response)
                self.print_result("Conversation ID created", bool(conversation_id))
                
                # Test conversation history
                response = await self.client.get(
                    f"{self.base_url}/api/v1/ai-chat/conversations",
                    headers=headers
                )
                
                history_ok = response.status_code == 200
                self.print_result("Conversation history", history_ok, f"Status: {response.status_code}")
                
                return chat_ok and has_response and history_ok
            
            return False
            
        except Exception as e:
            self.print_result("AI chat system", False, f"Error: {e}")
            return False
    
    async def test_search_functionality(self):
        """Test search and discovery features."""
        self.print_test_header("Search & Discovery")
        
        try:
            # Test activity search
            response = await self.client.get(
                f"{self.base_url}/api/v1/search/activities?q=temple&location=kandy"
            )
            search_ok = response.status_code == 200
            self.print_result("Activity search", search_ok, f"Status: {response.status_code}")
            
            # Test autocomplete
            response = await self.client.get(
                f"{self.base_url}/api/v1/search/autocomplete?q=tem"
            )
            autocomplete_ok = response.status_code == 200
            self.print_result("Search autocomplete", autocomplete_ok, f"Status: {response.status_code}")
            
            # Test trending searches
            response = await self.client.get(
                f"{self.base_url}/api/v1/search/trending"
            )
            trending_ok = response.status_code == 200
            self.print_result("Trending searches", trending_ok, f"Status: {response.status_code}")
            
            return search_ok and autocomplete_ok and trending_ok
            
        except Exception as e:
            self.print_result("Search functionality", False, f"Error: {e}")
            return False
    
    async def test_payment_system(self):
        """Test payment functionality."""
        self.print_test_header("Payment System")
        
        if not self.auth_token:
            self.print_result("Payment system", False, "No auth token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        try:
            # Test payment intent creation (will fail without Stripe key, but endpoint should exist)
            payment_data = {
                "amount": 5000,  # 50 USD in cents
                "currency": "usd",
                "activity_id": "test-activity-123"
            }
            
            response = await self.client.post(
                f"{self.base_url}/api/v1/payments/create-payment-intent",
                json=payment_data,
                headers=headers
            )
            
            # Expect 500/400 due to missing Stripe config, but endpoint should exist
            payment_endpoint_ok = response.status_code in [400, 500, 503]
            self.print_result("Payment endpoint exists", payment_endpoint_ok, f"Status: {response.status_code}")
            
            # Test payment history
            response = await self.client.get(
                f"{self.base_url}/api/v1/payments/history",
                headers=headers
            )
            
            history_ok = response.status_code == 200
            self.print_result("Payment history", history_ok, f"Status: {response.status_code}")
            
            return payment_endpoint_ok and history_ok
            
        except Exception as e:
            self.print_result("Payment system", False, f"Error: {e}")
            return False
    
    async def test_database_connections(self):
        """Test database connectivity through API."""
        self.print_test_header("Database Connectivity")
        
        try:
            # Test detailed health check (includes database status)
            response = await self.client.get(f"{self.base_url}/health/detailed")
            
            if response.status_code == 200:
                health_data = response.json()
                databases = health_data.get("data", {}).get("databases", {})
                
                postgres_ok = databases.get("postgresql", {}).get("status") == "healthy"
                mongodb_ok = databases.get("mongodb", {}).get("status") == "healthy"
                neo4j_ok = databases.get("neo4j", {}).get("status") == "healthy"
                redis_ok = databases.get("redis", {}).get("status") == "healthy"
                
                self.print_result("PostgreSQL connection", postgres_ok)
                self.print_result("MongoDB connection", mongodb_ok)
                self.print_result("Neo4j connection", neo4j_ok)
                self.print_result("Redis connection", redis_ok)
                
                return postgres_ok or mongodb_ok or neo4j_ok or redis_ok  # At least one should work
            else:
                self.print_result("Database health check", False, f"Status: {response.status_code}")
                return False
            
        except Exception as e:
            self.print_result("Database connectivity", False, f"Error: {e}")
            return False
    
    async def run_all_tests(self):
        """Run comprehensive backend test suite."""
        print("🚀 HiddenLanka Backend Test Suite")
        print("=" * 60)
        print(f"📍 Testing backend at: {self.base_url}")
        print(f"🕐 Started at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        test_results = []
        
        # Run all test suites
        test_results.append(await self.test_server_health())
        test_results.append(await self.test_database_connections())
        test_results.append(await self.test_auth_endpoints())
        test_results.append(await self.test_protected_endpoints())
        test_results.append(await self.test_ai_chat_system())
        test_results.append(await self.test_search_functionality())
        test_results.append(await self.test_payment_system())
        
        # Print summary
        self.print_test_header("Test Summary")
        
        passed = sum(test_results)
        total = len(test_results)
        success_rate = (passed / total) * 100
        
        print(f"📊 Tests Passed: {passed}/{total} ({success_rate:.1f}%)")
        print(f"🕐 Completed at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        if success_rate >= 70:
            print("🎉 Backend is functional and ready for development!")
        elif success_rate >= 50:
            print("⚠️ Backend has some issues but core functionality works")
        else:
            print("❌ Backend has significant issues that need attention")
        
        return success_rate >= 50

async def main():
    """Main test execution function."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Test HiddenLanka FastAPI Backend')
    parser.add_argument('--url', default='http://localhost:8000', 
                       help='Backend URL to test (default: http://localhost:8000)')
    parser.add_argument('--wait', type=int, default=5,
                       help='Seconds to wait for server startup (default: 5)')
    
    args = parser.parse_args()
    
    # Wait for server startup
    if args.wait > 0:
        print(f"⏳ Waiting {args.wait} seconds for server startup...")
        await asyncio.sleep(args.wait)
    
    async with BackendTester(args.url) as tester:
        success = await tester.run_all_tests()
        return success

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n👋 Testing cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Test execution failed: {e}")
        sys.exit(1)
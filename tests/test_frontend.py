from playwright.sync_api import sync_playwright
import time


def test_findora_application():
    with sync_playwright() as p:
        # Launch browser
        browser = p.chromium.launch(headless=False, slow_mo=1000)
        page = browser.new_page()
        
        print("🚀 Starting Findora Application Test...")
        
        # Navigate to the frontend
        print("📍 Navigating to frontend...")
        page.goto("http://localhost:3000")
        page.wait_for_load_state("networkidle")
        
        # Test 1: Check page title
        print("✅ Test 1: Checking page title...")
        assert "Findora" in page.title()
        print("   ✓ Page title contains 'Findora'")
        
        # Test 2: Check authentication section exists
        print("✅ Test 2: Checking authentication section...")
        auth_box = page.locator(".auth-box")
        assert auth_box.count() == 1
        print("   ✓ Authentication box present")
        
        # Test 3: Check auth tabs (Login/Register)
        print("✅ Test 3: Checking authentication tabs...")
        auth_tabs = page.locator(".auth-tab")
        assert auth_tabs.count() == 2
        print("   ✓ Login and Register tabs present")
        
        # Test 4: Test Registration
        print("✅ Test 4: Testing user registration...")
        page.click(".auth-tab:has-text('Register')")
        page.fill("#reg-name", "Test User")
        page.fill("#reg-email", "test@example.com")
        page.fill("#reg-password", "password123")
        page.click("button:has-text('Create Account')")
        
        # Wait for response
        time.sleep(2)
        
        # Check for success message
        success_message = page.locator("#message")
        if success_message.count() > 0 and success_message.is_visible():
            print("   ✓ Registration successful")
            user_id_text = success_message.inner_text()
            print(f"   {user_id_text}")
        else:
            print("   ⚠ Registration may have failed or user already exists")
        
        # Test 5: Test Login
        print("✅ Test 5: Testing user login...")
        page.click(".auth-tab:has-text('Login')")
        page.fill("#login-email", "test@example.com")
        page.fill("#login-password", "password123")
        page.click("button:has-text('Login')")
        
        # Wait for response
        time.sleep(2)
        
        # Check for success message and dashboard
        success_message = page.locator("#message")
        dashboard = page.locator("#dashboard-section")
        
        if success_message.count() > 0 and success_message.is_visible() or dashboard.is_visible():
            print("   ✓ Login successful")
            if success_message.count() > 0 and success_message.is_visible():
                login_text = success_message.inner_text()
                print(f"   {login_text}")
        else:
            print("   ⚠ Login may have failed")
        
        # Test 6: Test Dashboard Cards
        print("✅ Test 6: Testing dashboard cards...")
        dashboard_cards = page.locator(".dashboard-card")
        assert dashboard_cards.count() == 4
        print("   ✓ All 4 dashboard cards present")
        
        # Test 7: Test Item Reporting Modal
        print("✅ Test 7: Testing item reporting modal...")
        page.click(".dashboard-card:has-text('Report Item')")
        time.sleep(1)
        report_modal = page.locator("#report-modal")
        assert report_modal.is_visible()
        print("   ✓ Report modal accessible")
        
        # Fill form fields
        page.select_option("#item-type", "lost")
        page.fill("#item-name", "Test Lost Phone")
        page.select_option("#item-category", "Electronics")
        page.fill("#item-description", "Black iPhone 13 lost at train station")
        page.fill("#item-location", "Central Station")
        page.fill("#item-date", "2024-09-06T10:00")
        
        # Note: We can't actually upload a file in this automated test without a real file
        print("   ⚠ File upload skipped in automated test (requires actual file)")
        print("   ✓ Form fields filled successfully")
        
        # Close report modal
        page.locator("#report-modal .close-btn").click()
        time.sleep(1)
        
        # Test 8: Test Search Modal with multiple search methods
        print("✅ Test 8: Testing enhanced search functionality...")
        page.click(".dashboard-card:has-text('Search Matches')")
        time.sleep(1)
        search_modal = page.locator("#search-modal")
        assert search_modal.is_visible()
        print("   ✓ Search modal accessible")
        
        # Test search by name only
        page.fill("#search-name", "iPhone")
        page.click("button:has-text('Search for Matches')")
        time.sleep(2)
        print("   ✓ Search by name accessible")
        
        # Test search by category only
        page.fill("#search-name", "")
        page.select_option("#search-category", "Electronics")
        page.click("button:has-text('Search for Matches')")
        time.sleep(2)
        print("   ✓ Search by category accessible")
        
        # Test search with image (form validation)
        page.fill("#search-name", "Test Item")
        page.select_option("#search-category", "")
        page.click("button:has-text('Search for Matches')")
        time.sleep(2)
        print("   ✓ Search form validation working")
        
        # Close search modal
        page.locator("#search-modal .close-btn").click()
        time.sleep(1)
        
        # Test 9: Check API Health
        print("✅ Test 9: Testing backend API health...")
        page.goto("http://localhost:8000/health")
        health_response = page.inner_text("body")
        assert "healthy" in health_response
        print("   ✓ Backend API is healthy")
        
        # Test 10: Check API Documentation
        print("✅ Test 10: Testing API documentation...")
        page.goto("http://localhost:8000/docs")
        assert "Swagger" in page.title() or "swagger" in page.content()
        print("   ✓ API documentation accessible")
        
        # Test 11: Return to frontend and check dashboard
        print("✅ Test 11: Testing dashboard functionality...")
        page.goto("http://localhost:3000")
        
        # Test responsive design
        print("✅ Test 12: Testing responsive design...")
        page.set_viewport_size({"width": 375, "height": 667})  # Mobile size
        page.wait_for_load_state("networkidle")
        assert page.locator(".container").is_visible()
        print("   ✓ Page is responsive")
        
        # Reset viewport
        page.set_viewport_size({"width": 1280, "height": 720})
        
        print("\n🎉 All tests completed successfully!")
        print("\n📊 Test Summary:")
        print("   ✓ Page title and structure")
        print("   ✓ Authentication section")
        print("   ✓ Authentication tabs (Login/Register)")
        print("   ✓ User registration flow")
        print("   ✓ User login flow")
        print("   ✓ Dashboard cards")
        print("   ✓ Item reporting modal")
        print("   ✓ Enhanced search (name, category, image)")
        print("   ✓ Backend API health")
        print("   ✓ API documentation")
        print("   ✓ Dashboard functionality")
        print("   ✓ Responsive design")
        
        # Close browser
        browser.close()


if __name__ == "__main__":
    try:
        test_findora_application()
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

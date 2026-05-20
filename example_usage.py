#!/usr/bin/env python3
"""
Example usage of Simple Automation Tool
Shows how to create and run tests programmatically
"""

from automation_tool import SimpleAutomationTool, TestStep, TestCase
import datetime
import uuid

def example_create_custom_test():
    """Example: Create a custom test case"""
    tool = SimpleAutomationTool()
    
    # Create custom test steps
    steps = [
        TestStep("navigate", "https://httpbin.org/forms/post", "", "Navigate to test form"),
        TestStep("wait", "css=form", "5", "Wait for form to load"),
        TestStep("type", "css=input[name='custname']", "John Doe", "Enter customer name"),
        TestStep("type", "css=input[name='custtel']", "1234567890", "Enter phone number"),
        TestStep("type", "css=input[name='custemail']", "john@example.com", "Enter email"),
        TestStep("click", "css=input[type='submit']", "", "Submit form"),
        TestStep("wait", "css=body", "10", "Wait for response")
    ]
    
    # Create test case
    test_case = TestCase(
        id=str(uuid.uuid4()),
        name="Form Submission Test",
        description="Test form submission with valid data",
        steps=steps,
        created_at=datetime.datetime.now().isoformat(),
        website="https://httpbin.org",
        test_type="functional"
    )
    
    # Save and execute
    tool.save_test_case(test_case)
    result = tool.execute_test(test_case)
    
    print(f"Test completed with status: {result.status}")
    return result

def example_batch_testing():
    """Example: Run multiple login tests on different sites"""
    tool = SimpleAutomationTool()
    
    websites = [
        "https://httpbin.org/forms/post",
        "https://example.com",
    ]
    
    results = []
    
    for website in websites:
        print(f"\n=== Testing {website} ===")
        
        # Create positive test
        positive_test = tool.create_login_test(website, positive=True)
        positive_result = tool.execute_test(positive_test)
        results.append(positive_result)
        
        # Create negative test  
        negative_test = tool.create_login_test(website, positive=False)
        negative_result = tool.execute_test(negative_test)
        results.append(negative_result)
    
    # Summary
    passed = len([r for r in results if r.status == "PASS"])
    total = len(results)
    
    print(f"\n=== BATCH TESTING SUMMARY ===")
    print(f"Total tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    
    return results

if __name__ == "__main__":
    print("🧪 Running example usage...")
    
    # Uncomment to run examples:
    # example_create_custom_test()
    # example_batch_testing()
    
    print("✅ Check automation_tool.py for the main CLI interface!")
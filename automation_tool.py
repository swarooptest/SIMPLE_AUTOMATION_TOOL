#!/usr/bin/env python3
"""
Simple Automation Tool for Claude Code + Selenium MCP
Accepts user input, executes tests via MCP, stores test cases and generates reports
"""

import os
import json
import yaml
import datetime
import uuid
import requests
import click
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from colorama import init, Fore, Style

# Initialize colorama for colored output
init()


@dataclass
class TestStep:
    """Individual test step"""
    action: str
    target: str
    value: str = ""
    description: str = ""


@dataclass
class TestCase:
    """Test case containing multiple steps"""
    id: str
    name: str
    description: str
    steps: List[TestStep]
    created_at: str
    website: str = ""
    test_type: str = "functional"


@dataclass
class TestResult:
    """Test execution result"""
    test_id: str
    test_name: str
    status: str  # PASS, FAIL
    execution_time: float
    executed_at: str
    steps_executed: List[Dict]
    error_message: str = ""
    screenshot_path: str = ""


class MCPClient:
    """Simple MCP client for browser automation"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.server_url = config['mcp']['server_url']
        self.timeout = config['mcp']['timeout']
        self.session_id = None
        
    def connect(self) -> bool:
        """Connect to MCP server and create browser session"""
        try:
            print(f"{Fore.BLUE}Connecting to MCP server...{Style.RESET_ALL}")
            
            response = requests.post(
                f"{self.server_url}/session/create",
                json={
                    "browser": self.config['browser']['default_browser'],
                    "headless": self.config['browser']['headless'],
                    "window_size": self.config['browser']['window_size']
                },
                timeout=self.timeout
            )
            response.raise_for_status()
            
            data = response.json()
            self.session_id = data.get('session_id')
            
            print(f"{Fore.GREEN}Connected! Session: {self.session_id[:8]}...{Style.RESET_ALL}")
            return True
            
        except Exception as e:
            print(f"{Fore.RED}Connection failed: {e}{Style.RESET_ALL}")
            return False
    
    def navigate(self, url: str) -> Dict:
        """Navigate to URL"""
        print(f"{Fore.CYAN}Navigating to: {url}{Style.RESET_ALL}")
        
        response = requests.post(
            f"{self.server_url}/browser/navigate",
            json={"session_id": self.session_id, "url": url},
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()
    
    def click(self, selector: str) -> Dict:
        """Click element"""
        print(f"{Fore.CYAN}Clicking: {selector}{Style.RESET_ALL}")
        
        response = requests.post(
            f"{self.server_url}/element/click",
            json={"session_id": self.session_id, "locator": selector},
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()
    
    def type_text(self, selector: str, text: str) -> Dict:
        """Type text into element"""
        print(f"{Fore.CYAN}Typing '{text}' into: {selector}{Style.RESET_ALL}")
        
        response = requests.post(
            f"{self.server_url}/element/type",
            json={"session_id": self.session_id, "locator": selector, "text": text},
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()
    
    def wait_for_element(self, selector: str, timeout: int = 10) -> Dict:
        """Wait for element to appear"""
        print(f"{Fore.CYAN}Waiting for: {selector}{Style.RESET_ALL}")
        
        response = requests.post(
            f"{self.server_url}/element/wait",
            json={"session_id": self.session_id, "locator": selector, "timeout": timeout},
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()
    
    def get_text(self, selector: str) -> str:
        """Get element text"""
        response = requests.post(
            f"{self.server_url}/element/text",
            json={"session_id": self.session_id, "locator": selector},
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json().get('text', '')
    
    def take_screenshot(self, filename: str) -> Dict:
        """Take screenshot"""
        response = requests.post(
            f"{self.server_url}/browser/screenshot",
            json={"session_id": self.session_id, "filename": filename},
            timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()
    
    def close(self):
        """Close browser session"""
        if self.session_id:
            try:
                requests.post(
                    f"{self.server_url}/session/close",
                    json={"session_id": self.session_id},
                    timeout=self.timeout
                )
                print(f"{Fore.BLUE}Browser session closed{Style.RESET_ALL}")
            except:
                pass


class SimpleAutomationTool:
    """Main automation tool class"""
    
    def __init__(self, config_path: str = "config/settings.yaml"):
        self.config = self.load_config(config_path)
        self.setup_directories()
        self.mcp_client = None
    
    def load_config(self, config_path: str) -> Dict:
        """Load configuration"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            print(f"{Fore.YELLOW}Config file not found, using defaults{Style.RESET_ALL}")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict:
        """Default configuration"""
        return {
            'mcp': {'server_url': 'http://localhost:3000', 'timeout': 30},
            'browser': {'default_browser': 'chrome', 'headless': False, 'window_size': '1920,1080'},
            'storage': {'tests_folder': 'tests', 'reports_folder': 'reports'},
            'reporting': {'format': 'both', 'include_screenshots': True}
        }
    
    def setup_directories(self):
        """Create necessary directories"""
        for folder in ['tests', 'reports', 'logs']:
            Path(folder).mkdir(exist_ok=True)
    
    def create_login_test(self, website: str, positive: bool = True) -> TestCase:
        """Create login test case"""
        test_id = str(uuid.uuid4())
        test_type = "positive" if positive else "negative"
        
        if positive:
            steps = [
                TestStep("navigate", website, "", f"Navigate to {website}"),
                TestStep("wait", "css=input[name='email'], input[type='email'], input[name='username']", "5", "Wait for email field"),
                TestStep("type", "css=input[name='email'], input[type='email'], input[name='username']", "testuser@example.com", "Enter valid email"),
                TestStep("type", "css=input[name='password'], input[type='password']", "validpassword123", "Enter valid password"),
                TestStep("click", "css=button[type='submit'], input[type='submit'], button:contains('Login'), button:contains('Sign in')", "", "Click login button"),
                TestStep("wait", "css=body", "10", "Wait for page load")
            ]
            name = f"Login Test - Positive Scenario ({website})"
            description = f"Test successful login with valid credentials on {website}"
        else:
            steps = [
                TestStep("navigate", website, "", f"Navigate to {website}"),
                TestStep("wait", "css=input[name='email'], input[type='email'], input[name='username']", "5", "Wait for email field"),
                TestStep("type", "css=input[name='email'], input[type='email'], input[name='username']", "invalid@example.com", "Enter invalid email"),
                TestStep("type", "css=input[name='password'], input[type='password']", "wrongpassword", "Enter wrong password"),
                TestStep("click", "css=button[type='submit'], input[type='submit'], button:contains('Login'), button:contains('Sign in')", "", "Click login button"),
                TestStep("wait", "css=body", "5", "Wait for error message")
            ]
            name = f"Login Test - Negative Scenario ({website})"
            description = f"Test login failure with invalid credentials on {website}"
        
        test_case = TestCase(
            id=test_id,
            name=name,
            description=description,
            steps=steps,
            created_at=datetime.datetime.now().isoformat(),
            website=website,
            test_type=test_type
        )
        
        # Save test case
        self.save_test_case(test_case)
        return test_case
    
    def save_test_case(self, test_case: TestCase):
        """Save test case to file"""
        file_path = Path("tests") / f"{test_case.id}.json"
        
        # Convert TestStep objects to dicts
        test_data = asdict(test_case)
        
        with open(file_path, 'w') as f:
            json.dump(test_data, f, indent=2)
        
        print(f"{Fore.GREEN}Test case saved: {test_case.name}{Style.RESET_ALL}")
    
    def execute_test(self, test_case: TestCase) -> TestResult:
        """Execute a test case"""
        print(f"{Fore.BLUE}Executing: {test_case.name}{Style.RESET_ALL}")
        
        start_time = datetime.datetime.now()
        executed_steps = []
        error_message = ""
        screenshot_path = ""
        
        # Connect to MCP
        self.mcp_client = MCPClient(self.config)
        if not self.mcp_client.connect():
            return TestResult(
                test_id=test_case.id,
                test_name=test_case.name,
                status="FAIL",
                execution_time=0,
                executed_at=start_time.isoformat(),
                steps_executed=[],
                error_message="Failed to connect to MCP server"
            )
        
        try:
            # Execute each step
            for i, step in enumerate(test_case.steps, 1):
                step_result = {"step": i, "action": step.action, "target": step.target, "value": step.value, "status": ""}
                
                try:
                    if step.action == "navigate":
                        self.mcp_client.navigate(step.target)
                    elif step.action == "click":
                        self.mcp_client.click(step.target)
                    elif step.action == "type":
                        self.mcp_client.type_text(step.target, step.value)
                    elif step.action == "wait":
                        timeout = int(step.value) if step.value else 10
                        self.mcp_client.wait_for_element(step.target, timeout)
                    
                    step_result["status"] = "SUCCESS"
                    print(f"{Fore.GREEN}  Step {i}: {step.description}{Style.RESET_ALL}")
                    
                except Exception as e:
                    step_result["status"] = "FAILED"
                    step_result["error"] = str(e)
                    print(f"{Fore.RED}  Step {i} failed: {e}{Style.RESET_ALL}")
                    raise e
                
                executed_steps.append(step_result)
            
            # Test passed
            end_time = datetime.datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            
            result = TestResult(
                test_id=test_case.id,
                test_name=test_case.name,
                status="PASS",
                execution_time=execution_time,
                executed_at=start_time.isoformat(),
                steps_executed=executed_steps,
                error_message=""
            )
            
            print(f"{Fore.GREEN}Test PASSED in {execution_time:.2f}s{Style.RESET_ALL}")
            
        except Exception as e:
            # Test failed
            end_time = datetime.datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            
            # Take screenshot on failure
            if self.config['reporting']['include_screenshots']:
                screenshot_path = f"reports/{test_case.id}_error.png"
                try:
                    self.mcp_client.take_screenshot(screenshot_path)
                except:
                    pass
            
            result = TestResult(
                test_id=test_case.id,
                test_name=test_case.name,
                status="FAIL",
                execution_time=execution_time,
                executed_at=start_time.isoformat(),
                steps_executed=executed_steps,
                error_message=str(e),
                screenshot_path=screenshot_path
            )
            
            print(f"{Fore.RED}Test FAILED: {e}{Style.RESET_ALL}")
        
        finally:
            # Cleanup
            if self.mcp_client:
                self.mcp_client.close()
        
        # Save result
        self.save_test_result(result)
        return result
    
    def save_test_result(self, result: TestResult):
        """Save test result and generate report"""
        # Save JSON result
        json_path = Path("reports") / f"{result.test_id}_result.json"
        with open(json_path, 'w') as f:
            json.dump(asdict(result), f, indent=2)
        
        # Generate HTML report if configured
        if self.config['reporting']['format'] in ['html', 'both']:
            self.generate_html_report(result)
        
        print(f"{Fore.CYAN}Results saved to: {json_path}{Style.RESET_ALL}")
    
    def generate_html_report(self, result: TestResult):
        """Generate simple HTML report"""
        status_color = "green" if result.status == "PASS" else "red"
        status_icon = "PASS" if result.status == "PASS" else "FAIL"
        
        # Build steps HTML
        steps_html = ""
        for step in result.steps_executed:
            step_color = "green" if step["status"] == "SUCCESS" else "red"
            step_icon = "PASS" if step["status"] == "SUCCESS" else "FAIL"
            error_info = f"<br><small style='color: red;'>Error: {step.get('error', '')}</small>" if step["status"] == "FAILED" else ""
            
            steps_html += f"""
            <div style="margin: 10px 0; padding: 10px; border-left: 3px solid {step_color}; background: #f9f9f9;">
                {step_icon} <strong>Step {step['step']}:</strong> {step['action'].upper()} 
                <br><code>{step['target']}</code>
                {f"<br><strong>Value:</strong> {step['value']}" if step['value'] else ""}
                {error_info}
            </div>
            """
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Report - {result.test_name}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background: {status_color}; color: white; padding: 20px; border-radius: 5px; }}
                .content {{ margin: 20px 0; }}
                .info {{ background: #f0f0f0; padding: 15px; border-radius: 5px; margin: 10px 0; }}
                code {{ background: #e0e0e0; padding: 2px 5px; border-radius: 3px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{status_icon} {result.test_name}</h1>
                <h2>Status: {result.status}</h2>
            </div>
            
            <div class="content">
                <div class="info">
                    <strong>Execution Time:</strong> {result.execution_time:.2f} seconds<br>
                    <strong>Executed At:</strong> {result.executed_at}<br>
                    <strong>Test ID:</strong> {result.test_id}
                </div>
                
                <h3>Test Steps:</h3>
                {steps_html}
                
                {f'<div class="info" style="background: #ffe6e6;"><strong>Error:</strong> {result.error_message}</div>' if result.error_message else ''}
                {f'<div class="info"><strong>Screenshot:</strong> <a href="{result.screenshot_path}">View Error Screenshot</a></div>' if result.screenshot_path else ''}
            </div>
        </body>
        </html>
        """
        
        html_path = Path("reports") / f"{result.test_id}_report.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"{Fore.CYAN}HTML report generated: {html_path}{Style.RESET_ALL}")
    
    def list_tests(self) -> List[Dict]:
        """List all saved test cases"""
        tests = []
        tests_dir = Path("tests")
        
        for test_file in tests_dir.glob("*.json"):
            with open(test_file, 'r') as f:
                test_data = json.load(f)
                tests.append({
                    'id': test_data['id'],
                    'name': test_data['name'],
                    'website': test_data.get('website', ''),
                    'test_type': test_data.get('test_type', ''),
                    'created_at': test_data['created_at']
                })
        
        return sorted(tests, key=lambda x: x['created_at'], reverse=True)
    
    def load_test_case(self, test_id: str) -> TestCase:
        """Load test case by ID"""
        test_file = Path("tests") / f"{test_id}.json"
        
        if not test_file.exists():
            raise FileNotFoundError(f"Test case {test_id} not found")
        
        with open(test_file, 'r') as f:
            data = json.load(f)
        
        # Convert step dicts back to TestStep objects
        steps = [TestStep(**step) for step in data['steps']]
        data['steps'] = steps
        
        return TestCase(**data)


# CLI Interface
@click.group()
def cli():
    """Simple Automation Tool for Claude Code + Selenium MCP"""
    print(f"{Fore.BLUE}Simple Automation Tool{Style.RESET_ALL}")


@cli.command()
@click.option('--website', required=True, help='Website URL to test login (e.g., https://example.com/login)')
@click.option('--both', is_flag=True, help='Run both positive and negative scenarios')
def test_login(website, both):
    """Test login functionality on a website"""
    tool = SimpleAutomationTool()
    
    print(f"{Fore.GREEN}Creating login tests for: {website}{Style.RESET_ALL}")
    
    # Create and run positive test
    positive_test = tool.create_login_test(website, positive=True)
    print(f"\n{Fore.BLUE}Running positive scenario...{Style.RESET_ALL}")
    tool.execute_test(positive_test)
    
    if both:
        # Create and run negative test
        negative_test = tool.create_login_test(website, positive=False)
        print(f"\n{Fore.BLUE}Running negative scenario...{Style.RESET_ALL}")
        tool.execute_test(negative_test)


@cli.command()
def list_tests():
    """List all saved test cases"""
    tool = SimpleAutomationTool()
    tests = tool.list_tests()
    
    print(f"\n{Fore.BLUE}Saved Test Cases:{Style.RESET_ALL}")
    for test in tests:
        print(f"  {test['name']}")
        print(f"     ID: {test['id'][:8]}...")
        print(f"     Website: {test['website']}")
        print(f"     Type: {test['test_type']}")
        print()


@cli.command()
@click.argument('test_id')
def run_test(test_id):
    """Run a specific test case by ID"""
    tool = SimpleAutomationTool()
    
    try:
        test_case = tool.load_test_case(test_id)
        tool.execute_test(test_case)
    except FileNotFoundError as e:
        print(f"{Fore.RED}{e}{Style.RESET_ALL}")


@cli.command()
def status():
    """Check MCP server connection status"""
    tool = SimpleAutomationTool()
    client = MCPClient(tool.config)
    
    if client.connect():
        print(f"{Fore.GREEN}MCP server is running and accessible{Style.RESET_ALL}")
        client.close()
    else:
        print(f"{Fore.RED}Cannot connect to MCP server{Style.RESET_ALL}")
        print(f"Make sure Selenium MCP is running on {tool.config['mcp']['server_url']}")


if __name__ == "__main__":
    cli()
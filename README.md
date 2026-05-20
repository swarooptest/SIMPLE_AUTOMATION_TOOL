# Simple Automation Tool 🤖

A lightweight automation tool that works with **Claude Code + Selenium MCP** to test websites and generate reports.

## 🚀 Quick Start

### 1. Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Make sure Selenium MCP server is running on localhost:3000
# (This should already be running if you're using Claude Code)
```

### 2. Test a Website Login
```bash
# Test login on any website (positive scenario only)
python automation_tool.py test-login --website https://example.com/login

# Test both positive and negative login scenarios
python automation_tool.py test-login --website https://facebook.com --both
```

### 3. Check Your Results
```bash
# List all saved test cases
python automation_tool.py list-tests

# Check MCP server status
python automation_tool.py status
```

## 📁 What Gets Created

After running tests, you'll have:

```
SIMPLE_AUTOMATION_TOOL/
├── tests/              # 📄 Test cases (JSON files)
│   └── abc123_test.json
├── reports/            # 📊 Test results & HTML reports  
│   ├── abc123_result.json
│   ├── abc123_report.html
│   └── abc123_error.png (if test fails)
└── logs/               # 📝 Execution logs
```

## 🎯 Features

### ✅ What It Does:
- **Accepts user input** via simple CLI commands
- **Opens Chrome browser** using Selenium MCP 
- **Navigates to websites** you specify
- **Tests login features** with positive & negative scenarios
- **Stores test cases** as JSON files
- **Generates simple reports** showing PASS/FAIL status

### 📊 Test Reports Include:
- ✅/❌ Pass/Fail status
- ⏱️ Execution time
- 📝 All steps performed
- 🖼️ Screenshots (on failures)
- 📄 HTML & JSON formats

## 🔧 Usage Examples

### Test Facebook Login
```bash
python automation_tool.py test-login --website https://facebook.com --both
```

This will:
1. Create 2 test cases (positive + negative)
2. Open Chrome browser via MCP
3. Navigate to Facebook
4. Try valid credentials (positive test)
5. Try invalid credentials (negative test) 
6. Save results and generate reports

### Run a Saved Test
```bash
# List tests to get ID
python automation_tool.py list-tests

# Run specific test
python automation_tool.py run-test abc12345
```

## 🔄 How It Works

```
You → CLI Command → Automation Tool → MCP Server → Chrome Browser
                        ↓
            Test Cases Saved + Reports Generated
```

1. **You give command**: `test-login --website https://site.com`
2. **Tool creates test cases**: Positive & negative login scenarios
3. **MCP executes tests**: Opens browser, performs actions
4. **Results stored**: JSON files + HTML reports
5. **You get feedback**: PASS/FAIL with detailed reports

## ⚙️ Configuration

Edit `config/settings.yaml` to customize:
- MCP server URL
- Browser settings
- Report formats
- Timeouts

## 🎯 Perfect For:
- Quick website testing
- Login functionality validation  
- Simple automation without complex setup
- Learning browser automation with MCP
- Generating test documentation

The tool is designed to be **simple but effective** - just point it at a website and get instant automated testing with proper reporting!
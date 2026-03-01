# Contributing to Smart Bus Attendance System

Thank you for your interest in contributing to the Smart Bus Attendance System! This document provides guidelines and instructions for contributing.

## 📋 Table of Contents
- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)

## Code of Conduct

### Our Pledge
We are committed to providing a welcoming and inclusive environment for all contributors, regardless of experience level, gender, gender identity and expression, sexual orientation, disability, personal appearance, body size, race, ethnicity, age, religion, or nationality.

### Expected Behavior
- Use welcoming and inclusive language
- Be respectful of differing viewpoints and experiences
- Gracefully accept constructive criticism
- Focus on what is best for the community
- Show empathy towards other community members

## Getting Started

### Prerequisites
- Python 3.8 or higher
- MySQL 8.0 or higher
- Git
- Basic knowledge of Flask and MySQL
- Understanding of REST APIs

### Fork and Clone
1. Fork the repository on GitHub
2. Clone your fork locally:
```bash
git clone https://github.com/YOUR-USERNAME/Bus-attendence.git
cd Bus-attendence
```

3. Add upstream remote:
```bash
git remote add upstream https://github.com/ChandraMohan1012/Bus-attendence.git
```

## Development Setup

### 1. Set Up Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Set Up Development Database

```bash
# Create a separate development database
mysql -u root -p -e "CREATE DATABASE smart_bus_attendance_dev;"
mysql -u root -p smart_bus_attendance_dev < database/schema.sql
```

### 4. Configure Environment

```bash
# Create .env file
cp .env.example .env

# Edit .env and set:
DB_NAME=smart_bus_attendance_dev
FLASK_ENV=development
DEBUG=True
```

### 5. Run Development Server

```bash
python app.py
```

## How to Contribute

### Types of Contributions

1. **Bug Fixes**: Fix identified issues
2. **Features**: Implement new features
3. **Documentation**: Improve or add documentation
4. **Tests**: Add or improve test coverage
5. **Performance**: Optimize existing code
6. **Refactoring**: Improve code quality without changing functionality

### Contribution Workflow

1. **Find or Create an Issue**
   - Check existing issues
   - Create a new issue if needed
   - Discuss your approach before coding

2. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/bug-description
   ```

3. **Make Changes**
   - Write clean, readable code
   - Follow coding standards
   - Add comments where necessary
   - Update documentation

4. **Test Your Changes**
   - Write tests for new features
   - Run existing tests
   - Test manually

5. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "feat: add feature description"
   ```

6. **Push to Your Fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create Pull Request**
   - Go to GitHub and create a PR
   - Fill out the PR template
   - Link related issues

## Coding Standards

### Python Code Style

Follow PEP 8 style guide:

```python
# Good
def calculate_attendance_rate(present_days, total_days):
    """
    Calculate attendance percentage.
    
    Args:
        present_days (int): Number of days present
        total_days (int): Total number of days
        
    Returns:
        float: Attendance percentage
    """
    if total_days == 0:
        return 0.0
    return (present_days / total_days) * 100


# Bad
def calc(p,t):
    return p/t*100
```

### Key Principles

1. **Clear Naming**
   - Use descriptive variable names
   - Functions should be verbs: `get_student()`, `update_attendance()`
   - Classes should be nouns: `StudentController`, `AttendanceRepository`

2. **Documentation**
   - Add docstrings to all functions and classes
   - Include parameter types and return values
   - Explain complex logic with comments

3. **Error Handling**
   ```python
   try:
       result = perform_operation()
       return {'success': True, 'data': result}
   except SpecificException as e:
       logger.error(f"Operation failed: {e}")
       return {'success': False, 'error': str(e)}
   ```

4. **Database Queries**
   - Always use parameterized queries
   - Never concatenate user input into SQL
   ```python
   # Good
   cursor.execute("SELECT * FROM students WHERE student_id = %s", (student_id,))
   
   # Bad
   cursor.execute(f"SELECT * FROM students WHERE student_id = '{student_id}'")
   ```

### JavaScript Code Style

```javascript
// Use const/let, not var
const API_URL = 'http://localhost:5000/api';

// Use arrow functions for callbacks
students.forEach(student => {
    console.log(student.name);
});

// Use template literals
const message = `Welcome, ${student.name}!`;

// Handle errors properly
async function fetchData() {
    try {
        const response = await fetch(API_URL);
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Fetch failed:', error);
        showError('Failed to load data');
    }
}
```

### File Organization

```
backend/
├── controllers/      # Business logic
├── routes/          # API endpoints
├── repositories/    # Database operations
├── models/          # Data models
├── middleware/      # Request middleware
├── utils/           # Utility functions
└── tests/           # Test files
```

## Testing Guidelines

### Writing Tests

Create test files in `backend/tests/` directory:

```python
# tests/test_student_controller.py
import unittest
from controllers.student_controller import StudentController

class TestStudentController(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures"""
        self.controller = StudentController()
    
    def test_create_student(self):
        """Test student creation"""
        result = self.controller.create_student({
            'student_id': 'TEST001',
            'name': 'Test Student',
            'department': 'CS',
            'bus_route': 'Route A',
            'parent_phone': '1234567890'
        })
        self.assertTrue(result['success'])
    
    def tearDown(self):
        """Clean up after tests"""
        # Remove test data
        pass

if __name__ == '__main__':
    unittest.main()
```

### Running Tests

```bash
# Run all tests
python -m unittest discover tests

# Run specific test file
python -m unittest tests.test_student_controller

# Run with coverage
pip install coverage
coverage run -m unittest discover tests
coverage report
```

## Pull Request Process

### PR Checklist

Before submitting a PR, ensure:

- [ ] Code follows the style guidelines
- [ ] All tests pass
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] Commit messages are clear
- [ ] No merge conflicts
- [ ] PR description is complete

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Related Issues
Fixes #(issue number)

## Testing
Describe testing performed

## Screenshots (if applicable)
Add screenshots for UI changes

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Commented complex code
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] Tests pass locally
```

### Review Process

1. Maintainers will review your PR
2. Address any requested changes
3. Once approved, PR will be merged
4. Your contribution will be credited

## Reporting Bugs

### Before Reporting

1. Check existing issues
2. Verify it's reproducible
3. Test on latest version

### Bug Report Template

```markdown
**Describe the Bug**
Clear description of the bug

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '...'
3. See error

**Expected Behavior**
What should happen

**Screenshots**
If applicable

**Environment:**
- OS: [e.g. Windows 10]
- Python Version: [e.g. 3.11]
- Browser: [e.g. Chrome 120]

**Additional Context**
Any other relevant information
```

## Suggesting Features

### Feature Request Template

```markdown
**Is your feature request related to a problem?**
Clear description of the problem

**Describe the solution you'd like**
Clear description of desired feature

**Describe alternatives considered**
Other solutions you've considered

**Additional context**
Mockups, examples, etc.
```

## Development Tips

### Useful Commands

```bash
# Format code with autopep8
pip install autopep8
autopep8 --in-place --aggressive --aggressive file.py

# Check code style
pip install pylint
pylint file.py

# Check for security issues
pip install bandit
bandit -r backend/

# Generate requirements.txt
pip freeze > requirements.txt
```

### Debugging

```python
# Use logging instead of print
import logging
logger = logging.getLogger(__name__)
logger.debug("Debug message")
logger.info("Info message")
logger.error("Error message")

# Use debugger
import pdb; pdb.set_trace()
```

### Database Migrations

When changing database schema:

1. Document changes in schema.sql
2. Create migration script if needed
3. Update models
4. Update repositories
5. Test thoroughly

## Questions?

Feel free to:
- Open an issue for questions
- Join discussions
- Contact maintainers

## Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in documentation

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to Smart Bus Attendance System! 🎉

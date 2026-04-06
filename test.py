import pytest
from pathlib import Path
from src.analyzers.static_analyzer import StaticCodeAnalyzer
from src.models.iso_25010 import QualityCharacteristic, SeverityLevel


@pytest.fixture
def analyzer():
    return StaticCodeAnalyzer()


@pytest.fixture
def sample_code_with_issues():
    return '''
def complex_function(a, b, c, d, e):
    if a > 0:
        if b > 0:
            if c > 0:
                if d > 0:
                    if e > 0:
                        return a + b + c + d + e
    return 0

def long_function():
    x = 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    x = x + 1
    return x

password = "hardcoded_password"
api_key = "sk-1234567890"

def dangerous_eval(code):
    return eval(code)
'''


def test_analyzer_initialization(analyzer):
    assert analyzer.max_complexity == 10
    assert analyzer.max_function_length == 50
    assert analyzer.max_nesting_depth == 4


def test_detect_deep_nesting(analyzer, tmp_path, sample_code_with_issues):
    test_file = tmp_path / "test.py"
    test_file.write_text(sample_code_with_issues)
    
    issues = analyzer.analyze_file(str(test_file))
    
    nesting_issues = [i for i in issues if "nesting" in i.description.lower()]
    assert len(nesting_issues) > 0


def test_detect_long_function(analyzer, tmp_path, sample_code_with_issues):
    test_file = tmp_path / "test.py"
    test_file.write_text(sample_code_with_issues)
    
    issues = analyzer.analyze_file(str(test_file))
    
    length_issues = [i for i in issues if "long" in i.description.lower()]
    assert len(length_issues) > 0


def test_detect_hardcoded_credentials(analyzer, tmp_path, sample_code_with_issues):
    test_file = tmp_path / "test.py"
    test_file.write_text(sample_code_with_issues)
    
    issues = analyzer.analyze_file(str(test_file))
    
    security_issues = [i for i in issues if i.characteristic == QualityCharacteristic.SECURITY]
    assert len(security_issues) > 0
    
    credential_issues = [i for i in security_issues if "credential" in i.description.lower()]
    assert len(credential_issues) > 0


def test_detect_eval_usage(analyzer, tmp_path, sample_code_with_issues):
    test_file = tmp_path / "test.py"
    test_file.write_text(sample_code_with_issues)
    
    issues = analyzer.analyze_file(str(test_file))
    
    eval_issues = [i for i in issues if "eval" in i.description.lower()]
    assert len(eval_issues) > 0
    assert eval_issues[0].severity == SeverityLevel.CRITICAL


def test_calculate_metrics(analyzer, tmp_path):
    code = '''
def simple_function(x):
    """A simple function."""
    return x * 2

# This is a comment
def another_function(y):
    """Another function."""
    if y > 0:
        return y
    return 0
'''
    test_file = tmp_path / "test.py"
    test_file.write_text(code)
    
    metrics = analyzer.calculate_metrics(str(test_file))
    
    assert 'cyclomatic_complexity' in metrics
    assert 'maintainability_index' in metrics
    assert 'lines_of_code' in metrics
    assert 'comment_ratio' in metrics
    
    assert metrics['lines_of_code'] > 0
    assert metrics['comment_ratio'] >= 0


def test_nonexistent_file(analyzer):
    issues = analyzer.analyze_file("/nonexistent/file.py")
    assert issues == []

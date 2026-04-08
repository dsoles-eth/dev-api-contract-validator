import pytest
import json
import os
from unittest.mock import patch, mock_open, MagicMock, call
from report_generator import generate_report, format_failure_details, persist_report

@pytest.fixture
def sample_failure():
    return {
        "operation": "GET /api/users",
        "status_code": 200,
        "expected_status": 201,
        "error": "Status code mismatch",
        "details": {"response": "200", "expected": "201"}
    }

@pytest.fixture
def valid_failures_list(sample_failure):
    return [sample_failure, sample_failure]

@pytest.fixture
def mock_path():
    return "/tmp/test_report.json"

@pytest.fixture
def mock_schema_data():
    return {"version": "1.0", "contract": "api_contract"}

def test_generate_report_happy_path(sample_failure, mock_schema_data):
    with patch('report_generator.get_contract_metadata', return_value=mock_schema_data):
        with patch('report_generator.generate_timestamp'):
            with patch('report_generator.validate_input'):
                result = generate_report([sample_failure], mock_schema_data)
                
                assert isinstance(result, dict)
                assert 'summary' in result
                assert 'failures' in result
                assert len(result['failures']) == 1
                assert result['metadata']['contract_version'] == '1.0'

def test_generate_report_empty_failures(sample_failure):
    with patch('report_generator.get_contract_metadata', return_value={'version': '1.0'}):
        with patch('report_generator.generate_timestamp'):
            with patch('report_generator.validate_input'):
                result = generate_report([], {'version': '1.0'})
                
                assert isinstance(result, dict)
                assert 'failures' in result
                assert len(result['failures']) == 0
                assert result['summary']['total_failures'] == 0
                assert result['summary']['passed'] == True

def test_generate_report_invalid_input_type():
    with patch('report_generator.validate_input') as mock_validate:
        mock_validate.side_effect = ValueError("Invalid failure format")
        
        with pytest.raises(ValueError) as excinfo:
            generate_report("not_a_list", {})
            
        assert "Invalid failure format" in str(excinfo.value)
        mock_validate.assert_called_once()

def test_format_failure_details_valid_case(sample_failure):
    formatted = format_failure_details(sample_failure)
    
    assert isinstance(formatted, str)
    assert "GET /api/users" in formatted
    assert "Status code mismatch" in formatted
    assert "200" in formatted

def test_format_failure_details_missing_fields(sample_failure):
    partial_failure = {
        "operation": "POST /items",
        "status_code": 500
    }
    formatted = format_failure_details(partial_failure)
    
    assert isinstance(formatted, str)
    assert "POST /items" in formatted
    assert "Unknown Error" in formatted or "Missing details" in formatted

def test_format_failure_details_special_characters():
    special_failure = {
        "operation": "GET /api/<user>",
        "error": "Contains <xml> chars",
        "details": {}
    }
    formatted = format_failure_details(special_failure)
    
    assert isinstance(formatted, str)
    assert "<user>" in formatted
    assert "<xml>" in formatted
    assert "Contains" in formatted
import pytest
import unittest.mock as mock
from io import StringIO
from diff_tool import load_contract, compare_outputs, generate_diff_summary

@pytest.fixture
def valid_contract():
    return {
        "version": "1.0.0",
        "schema": {
            "user_id": "integer",
            "name": "string",
            "email": "string"
        },
        "required_fields": ["user_id", "name", "email"]
    }

@pytest.fixture
def actual_output():
    return {
        "user_id": 101,
        "name": "Jane Doe",
        "email": "jane@example.com"
    }

@pytest.fixture
def actual_output_mismatch():
    return {
        "user_id": 101,
        "name": 12345,
        "email": "jane@example.com"
    }

@pytest.fixture
def mock_requests_context():
    with mock.patch('diff_tool.requests') as mock_requests:
        yield mock_requests

class TestLoadContract:
    @pytest.fixture(autouse=True)
    def setup(self, mock_requests_context):
        self.mock_requests = mock_requests_context
        self.mock_requests.get.return_value.status_code = 200
        self.mock_requests.get.return_value.json.return_value = {"status": "active"}

    def test_load_contract_from_api_success(self, valid_contract, mock_requests_context):
        mock_requests_context.get.return_value.status_code = 200
        mock_requests_context.get.return_value.json.return_value = valid_contract
        result = load_contract("https://api.example.com/schema/123")
        assert isinstance(result, dict)
        assert result["version"] == "1.0.0"
        mock_requests_context.get.assert_called_once()

    def test_load_contract_from_api_timeout(self, mock_requests_context):
        mock_requests_context.get.side_effect = Exception("Connection timeout")
        with pytest.raises(Exception):
            load_contract("https://api.example.com/schema/123")
        mock_requests_context.get.assert_called_once()

    def test_load_contract_from_api_unauthorized(self, mock_requests_context):
        mock_requests_context.get.return_value.status_code = 401
        mock_requests_context.get.return_value.json.side_effect = mock_requests_context.get.return_value.json()
        mock_requests_context.get.return_value.raise_for_status.side_effect = Exception("Unauthorized")
        with pytest.raises(Exception):
            load_contract("https://api.example.com/schema/123")
        mock_requests_context.get.assert_called_once()

class TestCompareOutputs:
    def test_compare_outputs_identical(self, valid_contract, actual_output):
        deviations = compare_outputs(valid_contract, actual_output)
        assert isinstance(deviations, list)
        assert len(deviations) == 0

    def test_compare_outputs_type_mismatch(self, valid_contract, actual_output_mismatch):
        deviations = compare_outputs(valid_contract, actual_output_mismatch)
        assert isinstance(deviations, list)
        assert len(deviations) >= 1
        assert "name" in deviations[0]

    def test_compare_outputs_missing_field(self, valid_contract, actual_output):
        incomplete_output = {"user_id": 101, "name": "Jane Doe"}
        deviations = compare_outputs(valid_contract, incomplete_output)
        assert isinstance(deviations, list)
        assert any("email" in dev for dev in deviations)

class TestGenerateDiffSummary:
    @pytest.fixture
    def sample_deviation(self):
        return {
            "field": "name",
            "expected": "string",
            "actual": "integer",
            "severity": "error"
        }

    def test_generate_diff_summary_empty(self):
        result = generate_diff_summary([])
        assert "No deviations found" in result
        assert len(result) < 50

    def test_generate_diff_summary_single_deviation(self, sample_deviation):
        result = generate_diff_summary([sample_deviation])
        assert "name" in result
        assert "error" in result
        assert "expected" in result

    def test_generate_diff_summary_multiple_deviations(self, sample_deviation):
        deviations = [sample_deviation, {"field": "age", "severity": "warning"}]
        result = generate_diff_summary(deviations)
        assert "name" in result
        assert "age" in result
        assert "error" in result
        assert "warning" in result

class TestIntegration:
    @mock.patch('diff_tool.load_contract')
    @mock.patch('diff_tool.compare_outputs')
    def test_full_workflow_success(self, mock_compare, mock_load):
        mock_load.return_value = {"version": "1.0.0", "schema": {}, "required_fields": []}
        mock_compare.return_value = []
        summary = generate_diff_summary(mock_compare.return_value)
        assert "No deviations found" in summary
        mock_load.assert_called_once()
        mock_compare.assert_called_once()

    @mock.patch('diff_tool.load_contract')
    @mock.patch('diff_tool.compare_outputs')
    def test_full_workflow_with_errors(self, mock_compare, mock_load):
        mock_load.return_value = {"schema": {"id": "int"}, "required_fields": ["id"]}
        mock_compare.return_value = [{"field": "id", "severity": "critical"}]
        result = generate_diff_summary(mock_compare.return_value)
        assert "critical" in result
        mock_load.assert_called_once()

    @mock.patch('diff_tool.load_contract')
    @mock.patch('diff_tool.compare_outputs')
    def test_full_workflow_load_failure(self, mock_compare, mock_load):
        mock_load.side_effect = ConnectionError("Network unreachable")
        with pytest.raises(ConnectionError):
            load_contract("http://localhost/api")
        mock_compare.assert_not_called()
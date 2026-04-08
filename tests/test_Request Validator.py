import pytest
from unittest.mock import Mock, patch, MagicMock
from request_validator import RequestValidator, validate_request, ValidationError, SchemaRegistry

VALID_REQUEST = {
    "method": "POST",
    "url": "/api/v1/users",
    "headers": {"Content-Type": "application/json", "Authorization": "Bearer token"},
    "body": {"name": "John Doe", "email": "john@example.com"},
    "params": {"id": 123}
}

VALID_SCHEMA = {
    "path": "/api/v1/users",
    "method": "POST",
    "headers": {"required": ["Authorization", "Content-Type"], "allowed": ["Authorization", "Content-Type", "Accept"]},
    "body": {"type": "object", "properties": {"name": {"type": "string"}, "email": {"type": "string"}}}
}

INVALID_REQUEST_MISSING_HEADER = {
    "method": "POST",
    "url": "/api/v1/users",
    "headers": {"Content-Type": "application/json"},
    "body": {"name": "John Doe", "email": "john@example.com"},
    "params": {"id": 123}
}

INVALID_REQUEST_METHOD = {
    "method": "GET",
    "url": "/api/v1/users",
    "headers": {"Authorization": "Bearer token", "Content-Type": "application/json"},
    "body": None,
    "params": {"id": 123}
}

@fixture
def validator():
    return RequestValidator(VALID_SCHEMA)

@fixture
def mock_schema_registry():
    registry = Mock(spec=SchemaRegistry)
    registry.get_contract.return_value = VALID_SCHEMA
    return registry

@fixture
def mocked_remote_url():
    return "https://api.example.com/contracts/users.json"

class TestRequestValidatorClass:

    def test_validate_happy_path(self, validator, VALID_REQUEST):
        """Verify a valid request passes validation."""
        result = validator.validate(VALID_REQUEST)
        assert result is True
        assert not isinstance(result, Exception)

    def test_validate_missing_required_header(self, validator, INVALID_REQUEST_MISSING_HEADER):
        """Ensure validation fails if required header is missing."""
        with pytest.raises(ValidationError) as exc_info:
            validator.validate(INVALID_REQUEST_MISSING_HEADER)
        assert "Authorization" in str(exc_info.value)

    def test_validate_method_mismatch(self, validator, INVALID_REQUEST_METHOD):
        """Ensure validation fails if HTTP method does not match schema."""
        with pytest.raises(ValidationError) as exc_info:
            validator.validate(INVALID_REQUEST_METHOD)
        assert "POST" in str(exc_info.value) and "GET" in str(exc_info.value)

class TestValidateRequestFunction:

    def test_function_wrapper_success(self, mock_schema_registry):
        """Test that validate_request uses registry correctly on success."""
        with patch('request_validator.SchemaRegistry', return_value=mock_schema_registry):
            result = validate_request(VALID_REQUEST, "/api/v1/users")
            assert result is True

    def test_function_wrapper_validation_error(self, mock_schema_registry):
        """Test that validate_request propagates ValidationError correctly."""
        invalid_req = {**VALID_REQUEST, "method": "DELETE"}
        with patch('request_validator.SchemaRegistry', return_value
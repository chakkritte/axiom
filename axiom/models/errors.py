class AxiomError(Exception):
    """Base exception for Axiom."""
    pass

class ContractParseError(AxiomError):
    """Raised when the LLM output cannot be parsed as a valid contract."""
    pass

class SchemaValidationError(AxiomError):
    """Raised when the parsed contract fails schema validation."""
    pass

class PolicyViolationError(AxiomError):
    """Raised when a valid contract violates a runtime policy."""
    pass

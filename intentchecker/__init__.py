"""IntentChecker prototype: check a calculation's description, then check code against it."""

from .checks import check_ambiguity, check_consistency, expected_result
from .spec import Spec, load_specs
from .symexec import check_code

__all__ = ["Spec", "load_specs", "check_consistency", "check_ambiguity", "expected_result", "check_code"]

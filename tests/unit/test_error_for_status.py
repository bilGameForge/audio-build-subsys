import pytest

from audio_build.errors import BillingError, MissingCredential
from audio_build.providers.base import error_for_status
from audio_build.secrets import SecretSource


@pytest.mark.parametrize(
    ("status", "detail", "error"),
    [
        (403, "Your billing account has a payment or verification issue.", BillingError),
        (402, "Payment required", BillingError),
        (403, "Permission denied", MissingCredential),
        (401, "API key not valid", MissingCredential),
    ],
)
def test_billing_is_not_reported_as_a_bad_key(status, detail, error):
    result = error_for_status(status, detail, provider="lyria", secrets=SecretSource(env={}))
    assert type(result) is error
    assert result.retryable is False

# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

import pytest
from dex_connectors.sdk import ConnectionRef

from dex_connectors.customerio import Connection, new_connection_with_operations
from dex_connectors.customerio.customeriomock import Mock


def test_legacy_email_binding_accepts_optional_campaign_reads() -> None:
    mock = Mock()
    reference = ConnectionRef("customerio", "customerio")
    email = mock.get_customers_by_email_script
    for connection in (Connection(reference, email, None), new_connection_with_operations(email, reference)):
        assert connection.get_customers_by_email() is email
        with pytest.raises(ValueError, match="GetCampaign query is unbound"):
            connection.get_campaign()
    connection = new_connection_with_operations(email, reference, get_campaign=mock.get_campaign_script)
    assert connection.get_campaign() is mock.get_campaign_script

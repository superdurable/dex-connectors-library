# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the Braintree transaction lookup Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.braintree import new_project_connection

from . import limited_flows, operations, write_flows
from .flow import CONNECTION_NAME, TransactionReadFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve Braintree Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                TransactionReadFlow(connection),
                operations.GetDisputeFlow(connection),
                operations.SearchDisputesFlow(connection),
                operations.SearchTransactionsFlow(connection),
                operations.GetCustomerFlow(connection),
                operations.GetPaymentMethodFlow(connection),
                operations.GetRefundFlow(connection),
                limited_flows.AcceptDisputeFlow(connection),
                limited_flows.CreateDisputeTextEvidenceFlow(connection),
                limited_flows.CreateDisputeFileEvidenceFlow(connection),
                limited_flows.FinalizeDisputeFlow(connection),
                limited_flows.VaultPaymentMethodFlow(connection),
                limited_flows.UpdateCreditCardCardholderNameFlow(connection),
                limited_flows.UpdateCreditCardExpirationDateFlow(connection),
                limited_flows.UpdateCreditCardBillingAddressFlow(connection),
                limited_flows.CreateCustomerFlow(connection),
                write_flows.DeleteDisputeEvidenceFlow(connection),
                write_flows.ChargePaymentMethodFlow(connection),
                write_flows.CaptureTransactionFlow(connection),
                write_flows.VoidTransactionFlow(connection),
                write_flows.RefundTransactionFlow(connection),
                write_flows.DeletePaymentMethodFromVaultFlow(connection),
                write_flows.UpdateCustomerFlow(connection),
                write_flows.DeleteCustomerFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-braintree-worker-inspection-blobs"),
        )
        cache = dex.open_blob_cache(dex.BlobCacheConfig(cache_directory, 1 << 30))
        worker = dex.AsyncWorker(
            registry,
            cache,
            dex.WorkerOptions(server_address=os.environ.get("DEX_FLOW_SERVICE_ADDRESS", "localhost:8801")),
        )
        async with worker:
            await worker.start()
    finally:
        if connection is not None:
            await connection.aclose()
        if cache is not None:
            cache.close()
        await project.close()


def main() -> None:
    """Run until the Worker stops or the process receives an interrupt."""
    asyncio.run(run_worker())


if __name__ == "__main__":
    main()

# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Worker entrypoint for the ActiveCampaign contact inspection Flow."""

import asyncio
import os
import tempfile
from pathlib import Path

import dex
from dex_connectors.sdk.projectconfig import load_from_environment

from dex_connectors.activecampaign import new_project_connection

from .account_contact_inspection import AccountContactInspectionFlow
from .account_inspection import AccountInspectionFlow
from .commerce_connection_inspection import CommerceConnectionInspectionFlow
from .contact_audience import ContactAudienceFlow
from .contact_membership import ContactMembershipFlow
from .deal_inspection import DealInspectionFlow
from .deal_note_inspection import DealNoteInspectionFlow
from .ecommerce_customer_inspection import EcommerceCustomerInspectionFlow
from .ecommerce_order_inspection import EcommerceOrderInspectionFlow
from .ecommerce_order_product_inspection import EcommerceOrderProductInspectionFlow
from .flow import CONNECTION_NAME, ContactInspectionFlow
from .list_inspection import ListInspectionFlow
from .resource_creation import ResourceCreationFlow
from .resource_deletion import ResourceDeletionFlow
from .resource_update import ResourceUpdateFlow
from .store_order import StoreOrderFlow
from .tag_inspection import TagInspectionFlow


async def run_worker() -> None:
    """Load the named Dex Web connection and serve the ActiveCampaign example Flows."""
    project = await load_from_environment()
    connection = None
    cache = None
    try:
        connection = new_project_connection(project, CONNECTION_NAME)
        registry = dex.Registry(
            [
                ContactInspectionFlow(connection),
                AccountContactInspectionFlow(connection),
                CommerceConnectionInspectionFlow(connection),
                ContactAudienceFlow(connection),
                DealInspectionFlow(connection),
                ResourceDeletionFlow(connection),
                ResourceUpdateFlow(connection),
                ContactMembershipFlow(connection),
                ResourceCreationFlow(connection),
                StoreOrderFlow(connection),
                EcommerceCustomerInspectionFlow(connection),
                EcommerceOrderInspectionFlow(connection),
                EcommerceOrderProductInspectionFlow(connection),
                AccountInspectionFlow(connection),
                TagInspectionFlow(connection),
                ListInspectionFlow(connection),
                DealNoteInspectionFlow(connection),
            ],
            allow_async_handlers=True,
        )
        cache_directory = os.environ.get(
            "DEX_BLOB_CACHE_DIR",
            str(Path(tempfile.gettempdir()) / "dex-activecampaign-contact-inspection-blobs"),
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

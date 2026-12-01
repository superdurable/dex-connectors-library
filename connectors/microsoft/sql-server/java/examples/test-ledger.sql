-- Copyright (c) 2026 Super Durable
-- SPDX-License-Identifier: MIT

CREATE TABLE dbo.refund_ledger (
    refund_id BIGINT PRIMARY KEY,
    order_id NVARCHAR(64) NOT NULL,
    amount_usd DECIMAL(12, 2) NOT NULL
);

INSERT INTO dbo.refund_ledger (refund_id, order_id, amount_usd)
VALUES (9007199254740993, N'sql-server-java-fixture', 17.30);

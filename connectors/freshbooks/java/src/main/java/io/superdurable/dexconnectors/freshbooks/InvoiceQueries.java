// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshbooks;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.cfg.*;
import com.fasterxml.jackson.databind.type.LogicalType;

import java.io.IOException;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;

final class InvoiceQueries {
    private static final Pattern ACCOUNT_ID = Pattern.compile("[A-Za-z0-9_-]{1,64}");
    private static final ObjectMapper WIRE =
            FreshBooksClient.JSON
                    .copy()
                    .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                    .disable(
                            DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES,
                            DeserializationFeature.ACCEPT_FLOAT_AS_INT);

    static {
        WIRE.coercionConfigFor(LogicalType.Integer)
                .setCoercion(CoercionInputShape.String, CoercionAction.Fail)
                .setCoercion(CoercionInputShape.Boolean, CoercionAction.Fail);
        MutableCoercionConfig strings = WIRE.coercionConfigFor(LogicalType.Textual);
        for (CoercionInputShape shape :
                Arrays.asList(
                        CoercionInputShape.Integer,
                        CoercionInputShape.Float,
                        CoercionInputShape.Boolean))
            strings.setCoercion(shape, CoercionAction.Fail);
    }

    private InvoiceQueries() {}

    private static final Pattern AMOUNT = Pattern.compile("-?[0-9]+(?:\\.[0-9]+)?");
    private static final Pattern CURRENCY = Pattern.compile("[A-Z]{3}");

    private static boolean validAccount(String id) {
        return id != null && ACCOUNT_ID.matcher(id).matches();
    }

    static final class Get extends FreshBooksClient.InvoiceQuery<GetInvoiceInput, Invoice> {
        Get(FreshBooksClient client) {
            super(client, "getInvoice", new Invoice("", 0, "", "", "", ""));
        }

        String successBranch() {
            return "found";
        }

        String suffix(GetInvoiceInput input) {
            if (input == null || !validAccount(input.accountId) || input.invoiceId <= 0)
                throw new IllegalArgumentException("Invalid invoice selector");
            return "/accounting/account/"
                    + input.accountId
                    + "/invoices/invoices/"
                    + input.invoiceId;
        }

        Invoice decode(byte[] body, GetInvoiceInput input) throws IOException {
            GetResponse response =
                    WIRE.readValue(new String(body, StandardCharsets.UTF_8), GetResponse.class);
            if (response == null || response.response == null || response.response.result == null)
                throw new IOException("Missing invoice result");
            Invoice invoice = invoice(response.response.result.invoice, input.accountId);
            if (invoice.invoiceId != input.invoiceId)
                throw new IOException("Invoice identity differs");
            return invoice;
        }
    }

    static final class ListPage
            extends FreshBooksClient.InvoiceQuery<ListInvoicesInput, InvoicePage> {
        ListPage(FreshBooksClient client) {
            super(client, "listInvoices", new InvoicePage("", Collections.emptyList(), 0, 0, 0));
        }

        String successBranch() {
            return "listed";
        }

        String suffix(ListInvoicesInput input) {
            if (input == null
                    || !validAccount(input.accountId)
                    || input.page < 0
                    || input.page > 10000)
                throw new IllegalArgumentException("Invalid account or page");
            return "/accounting/account/"
                    + input.accountId
                    + "/invoices/invoices?page="
                    + (input.page == 0 ? 1 : input.page)
                    + "&per_page=100";
        }

        InvoicePage decode(byte[] body, ListInvoicesInput input) throws IOException {
            ListResponse response =
                    WIRE.readValue(new String(body, StandardCharsets.UTF_8), ListResponse.class);
            Page page =
                    response == null || response.response == null ? null : response.response.result;
            if (page == null
                    || page.invoices == null
                    || page.page != (input.page == 0 ? 1 : input.page)
                    || page.pages < 0
                    || page.total < 0) throw new IOException("Invalid invoice page");
            List<Invoice> invoices = new ArrayList<>(page.invoices.size());
            for (WireInvoice row : page.invoices) invoices.add(invoice(row, input.accountId));
            return new InvoicePage(input.accountId, invoices, page.page, page.pages, page.total);
        }
    }

    private static Invoice invoice(WireInvoice row, String account) throws IOException {
        if (row == null
                || !account.equals(row.accountid)
                || row.invoiceid <= 0
                || row.invoice_number == null
                || row.invoice_number.isEmpty()
                || row.payment_status == null
                || row.payment_status.isEmpty()
                || row.amount == null
                || row.amount.amount == null
                || !AMOUNT.matcher(row.amount.amount).matches()
                || row.amount.code == null
                || !CURRENCY.matcher(row.amount.code).matches())
            throw new IOException("Invalid invoice fields");
        return new Invoice(
                account,
                row.invoiceid,
                row.invoice_number,
                row.amount.amount,
                row.amount.code,
                row.payment_status);
    }

    private static class GetResponse {
        public InvoiceResult response;
    }

    private static class InvoiceResult {
        public Single result;
    }

    private static class Single {
        public WireInvoice invoice;
    }

    private static class ListResponse {
        public ListResult response;
    }

    private static class ListResult {
        public Page result;
    }

    private static class Page {
        public List<WireInvoice> invoices;
        public long page, pages, total;
    }

    private static class WireInvoice {
        public String accountid, invoice_number, payment_status;
        public long invoiceid;
        public Money amount;
    }

    private static class Money {
        public String amount, code;
    }
}

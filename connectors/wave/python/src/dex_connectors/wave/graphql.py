# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT

"""Wave GraphQL documents used by the management operations."""

LIST_CUSTOMERS = (
    "query ListCustomers($businessId: ID!, $page: Int!, $pageSize: Int!) { business(id: $businessId) { "
    "id customers(page: $page, pageSize: $pageSize, sort: [NAME_ASC]) { pageInfo { currentPage "
    "totalPages totalCount } edges { node { id name } } } } }"
)
CREATE_CUSTOMER = (
    "mutation CreateCustomer($input: CustomerCreateInput!) { customerCreate(input: $input) { didSucceed"
    " inputErrors { code } customer { id name } } }"
)
UPDATE_CUSTOMER = (
    "mutation UpdateCustomer($input: CustomerPatchInput!) { customerPatch(input: $input) { didSucceed "
    "inputErrors { code } customer { id name } } }"
)
DELETE_CUSTOMER = (
    "mutation DeleteCustomer($input: CustomerDeleteInput!) { customerDelete(input: $input) { didSucceed"
    " inputErrors { code } } }"
)
LIST_PRODUCTS = (
    "query ListProducts($businessId: ID!, $page: Int!, $pageSize: Int!) { business(id: $businessId) { "
    "products(page: $page, pageSize: $pageSize) { pageInfo { currentPage totalPages totalCount } edges "
    "{ node { id name description unitPrice isArchived } } } } }"
)
GET_PRODUCT = (
    "query GetProduct($businessId: ID!, $productId: ID!) { business(id: $businessId) { product(id: "
    "$productId) { id name description unitPrice isArchived } } }"
)
CREATE_PRODUCT = (
    "mutation CreateProduct($input: ProductCreateInput!) { productCreate(input: $input) { didSucceed "
    "inputErrors { code } product { id name description unitPrice isArchived } } }"
)
UPDATE_PRODUCT = (
    "mutation UpdateProduct($input: ProductPatchInput!) { productPatch(input: $input) { didSucceed "
    "inputErrors { code } product { id name description unitPrice isArchived } } }"
)
ARCHIVE_PRODUCT = (
    "mutation ArchiveProduct($input: ProductArchiveInput!) { productArchive(input: $input) { didSucceed"
    " inputErrors { code } product { id name description unitPrice isArchived } } }"
)
LIST_INVOICES = (
    "query ListInvoices($businessId: ID!, $page: Int!, $pageSize: Int!) { business(id: $businessId) { "
    "invoices(page: $page, pageSize: $pageSize) { pageInfo { currentPage totalPages totalCount } edges "
    "{ node { id status title invoiceNumber customer { id } } } } } }"
)
GET_INVOICE = (
    "query GetInvoice($businessId: ID!, $invoiceId: ID!) { business(id: $businessId) { invoice(id: "
    "$invoiceId) { id status title invoiceNumber customer { id } } } }"
)
CREATE_INVOICE = (
    "mutation CreateInvoice($input: InvoiceCreateInput!) { invoiceCreate(input: $input) { didSucceed "
    "inputErrors { code } invoice { id status title invoiceNumber customer { id } } } }"
)
UPDATE_INVOICE = (
    "mutation UpdateInvoice($input: InvoicePatchInput!) { invoicePatch(input: $input) { didSucceed "
    "inputErrors { code } invoice { id status title invoiceNumber customer { id } } } }"
)
APPROVE_INVOICE = (
    "mutation ApproveInvoice($input: InvoiceApproveInput!) { invoiceApprove(input: $input) { didSucceed"
    " inputErrors { code } invoice { id status title invoiceNumber customer { id } } } }"
)
DELETE_INVOICE = (
    "mutation DeleteInvoice($input: InvoiceDeleteInput!) { invoiceDelete(input: $input) { didSucceed "
    "inputErrors { code } } }"
)
SEND_INVOICE = (
    "mutation SendInvoice($input: InvoiceSendInput!) { invoiceSend(input: $input) { didSucceed "
    "inputErrors { code } } }"
)

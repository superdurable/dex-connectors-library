// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/** List one page of customers for a business. */
export const listCustomersGraphQL = "query ListCustomers($businessId: ID!, $page: Int!, $pageSize: Int!) { business(id: $businessId) { id customers(page: $page, pageSize: $pageSize, sort: [NAME_ASC]) { pageInfo { currentPage totalPages totalCount } edges { node { id name } } } } }";
/** Create a named customer in a business. */
export const createCustomerGraphQL = "mutation CreateCustomer($input: CustomerCreateInput!) { customerCreate(input: $input) { didSucceed inputErrors { code } customer { id name } } }";
/** Replace a customer's name by ID. */
export const updateCustomerGraphQL = "mutation UpdateCustomer($input: CustomerPatchInput!) { customerPatch(input: $input) { didSucceed inputErrors { code } customer { id name } } }";
/** Delete a customer by ID. */
export const deleteCustomerGraphQL = "mutation DeleteCustomer($input: CustomerDeleteInput!) { customerDelete(input: $input) { didSucceed inputErrors { code } } }";
/** List one page of products and services for a business. */
export const listProductsGraphQL = "query ListProducts($businessId: ID!, $page: Int!, $pageSize: Int!) { business(id: $businessId) { products(page: $page, pageSize: $pageSize) { pageInfo { currentPage totalPages totalCount } edges { node { id name description unitPrice isArchived } } } } }";
/** Read a product by business and product IDs. */
export const getProductGraphQL = "query GetProduct($businessId: ID!, $productId: ID!) { business(id: $businessId) { product(id: $productId) { id name description unitPrice isArchived } } }";
/** Create a priced product in a business. */
export const createProductGraphQL = "mutation CreateProduct($input: ProductCreateInput!) { productCreate(input: $input) { didSucceed inputErrors { code } product { id name description unitPrice isArchived } } }";
/** Replace a product's name and unit price. */
export const updateProductGraphQL = "mutation UpdateProduct($input: ProductPatchInput!) { productPatch(input: $input) { didSucceed inputErrors { code } product { id name description unitPrice isArchived } } }";
/** Archive a product by ID. */
export const archiveProductGraphQL = "mutation ArchiveProduct($input: ProductArchiveInput!) { productArchive(input: $input) { didSucceed inputErrors { code } product { id name description unitPrice isArchived } } }";
/** List one page of invoices for a business. */
export const listInvoicesGraphQL = "query ListInvoices($businessId: ID!, $page: Int!, $pageSize: Int!) { business(id: $businessId) { invoices(page: $page, pageSize: $pageSize) { pageInfo { currentPage totalPages totalCount } edges { node { id status title invoiceNumber customer { id } } } } } }";
/** Read an invoice by business and invoice IDs. */
export const getInvoiceGraphQL = "query GetInvoice($businessId: ID!, $invoiceId: ID!) { business(id: $businessId) { invoice(id: $invoiceId) { id status title invoiceNumber customer { id } } } }";
/** Create an invoice for one customer and one product. */
export const createInvoiceGraphQL = "mutation CreateInvoice($input: InvoiceCreateInput!) { invoiceCreate(input: $input) { didSucceed inputErrors { code } invoice { id status title invoiceNumber customer { id } } } }";
/** Replace an invoice title by ID. */
export const updateInvoiceGraphQL = "mutation UpdateInvoice($input: InvoicePatchInput!) { invoicePatch(input: $input) { didSucceed inputErrors { code } invoice { id status title invoiceNumber customer { id } } } }";
/** Approve an invoice by ID. */
export const approveInvoiceGraphQL = "mutation ApproveInvoice($input: InvoiceApproveInput!) { invoiceApprove(input: $input) { didSucceed inputErrors { code } invoice { id status title invoiceNumber customer { id } } } }";
/** Delete an invoice by ID. */
export const deleteInvoiceGraphQL = "mutation DeleteInvoice($input: InvoiceDeleteInput!) { invoiceDelete(input: $input) { didSucceed inputErrors { code } } }";
/** Email an approved invoice to a recipient. */
export const sendInvoiceGraphQL = "mutation SendInvoice($input: InvoiceSendInput!) { invoiceSend(input: $input) { didSucceed inputErrors { code } } }";

from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    action_type: Optional[str]=None
    table_name: Optional[str]=None
    record_id: Optional[Union[int, float]]=None
    old_value_json: Optional[str]=None
    new_value_json: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    action_type: Optional[str]=None
    table_name: Optional[str]=None
    record_id: Optional[Union[int, float]]=None
    old_value_json: Optional[str]=None
    new_value_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Branches(BaseModel):
    branch_name: str
    branch_code: Optional[str]=None
    address: Optional[str]=None
    phone: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadBranches(BaseModel):
    branch_name: str
    branch_code: Optional[str]=None
    address: Optional[str]=None
    phone: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CompanySettings(BaseModel):
    company_name: Optional[str]=None
    owner_name: Optional[str]=None
    drap_license_no: Optional[str]=None
    ntn: Optional[str]=None
    strn: Optional[str]=None
    address: Optional[str]=None
    logo_path: Optional[str]=None
    stamp_path: Optional[str]=None
    signature_path: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCompanySettings(BaseModel):
    company_name: Optional[str]=None
    owner_name: Optional[str]=None
    drap_license_no: Optional[str]=None
    ntn: Optional[str]=None
    strn: Optional[str]=None
    address: Optional[str]=None
    logo_path: Optional[str]=None
    stamp_path: Optional[str]=None
    signature_path: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Customers(BaseModel):
    name: str
    phone: Optional[str]=None
    address: Optional[str]=None
    ntn: Optional[str]=None
    credit_limit: Optional[float]=None
    current_balance: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCustomers(BaseModel):
    name: str
    phone: Optional[str]=None
    address: Optional[str]=None
    ntn: Optional[str]=None
    credit_limit: Optional[float]=None
    current_balance: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GrnHeaders(BaseModel):
    grn_number: Optional[str]=None
    po_id: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    grn_date_dt: Optional[Any]=None
    total_amount: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadGrnHeaders(BaseModel):
    grn_number: Optional[str]=None
    po_id: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    grn_date_dt: Optional[Any]=None
    total_amount: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GrnItems(BaseModel):
    grn_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_no: Optional[str]=None
    expiry_date_dt: Optional[Any]=None
    cost_price: Optional[float]=None
    mrp: Optional[float]=None
    quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadGrnItems(BaseModel):
    grn_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_no: Optional[str]=None
    expiry_date_dt: Optional[Any]=None
    cost_price: Optional[float]=None
    mrp: Optional[float]=None
    quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Inventory(BaseModel):
    product_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    expiry_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadInventory(BaseModel):
    product_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    expiry_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class InvoiceItems(BaseModel):
    invoice_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    unit_price: Optional[float]=None
    discount: Optional[float]=None
    gst_amount: Optional[float]=None
    total_price: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadInvoiceItems(BaseModel):
    invoice_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    unit_price: Optional[float]=None
    discount: Optional[float]=None
    gst_amount: Optional[float]=None
    total_price: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Invoices(BaseModel):
    invoice_number: Optional[str]=None
    branch_id: Optional[Union[int, float]]=None
    customer_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    invoice_date_dt: Optional[Any]=None
    subtotal: Optional[float]=None
    gst_amount: Optional[float]=None
    discount_amount: Optional[float]=None
    net_total: Optional[float]=None
    payment_method: Optional[str]=None
    fbr_invoice_no: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadInvoices(BaseModel):
    invoice_number: Optional[str]=None
    branch_id: Optional[Union[int, float]]=None
    customer_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    invoice_date_dt: Optional[Any]=None
    subtotal: Optional[float]=None
    gst_amount: Optional[float]=None
    discount_amount: Optional[float]=None
    net_total: Optional[float]=None
    payment_method: Optional[str]=None
    fbr_invoice_no: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Licenses(BaseModel):
    license_key: Optional[str]=None
    hardware_fingerprint: Optional[str]=None
    expiry_date_dt: Optional[Any]=None
    modules_allowed: Optional[str]=None
    is_active: Optional[Union[int, float]]=None


class ReadLicenses(BaseModel):
    license_key: Optional[str]=None
    hardware_fingerprint: Optional[str]=None
    expiry_date_dt: Optional[Any]=None
    modules_allowed: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class NumberSeries(BaseModel):
    branch_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    prefix: Optional[str]=None
    current_number: Optional[Union[int, float]]=None
    year: Optional[Union[int, float]]=None


class ReadNumberSeries(BaseModel):
    branch_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    prefix: Optional[str]=None
    current_number: Optional[Union[int, float]]=None
    year: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class Permissions(BaseModel):
    role_code: Optional[str]=None
    permission_key: Optional[str]=None
    is_allowed: Optional[Union[int, float]]=None


class ReadPermissions(BaseModel):
    role_code: Optional[str]=None
    permission_key: Optional[str]=None
    is_allowed: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class ProductBatches(BaseModel):
    product_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    batch_no: str
    mfg_date_dt: Optional[Any]=None
    expiry_date_dt: Optional[Any]=None
    mrp: Optional[float]=None
    cost_price: Optional[float]=None
    quantity_on_hand: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadProductBatches(BaseModel):
    product_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    batch_no: str
    mfg_date_dt: Optional[Any]=None
    expiry_date_dt: Optional[Any]=None
    mrp: Optional[float]=None
    cost_price: Optional[float]=None
    quantity_on_hand: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Products(BaseModel):
    name: str
    barcode: Optional[str]=None
    generic_name: Optional[str]=None
    brand: Optional[str]=None
    drap_category: Optional[str]=None
    dosage_form: Optional[str]=None
    strength: Optional[str]=None
    unit: Optional[str]=None
    reorder_level: Optional[Union[int, float]]=None
    gst_slab: Optional[float]=None
    is_controlled: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProducts(BaseModel):
    name: str
    barcode: Optional[str]=None
    generic_name: Optional[str]=None
    brand: Optional[str]=None
    drap_category: Optional[str]=None
    dosage_form: Optional[str]=None
    strength: Optional[str]=None
    unit: Optional[str]=None
    reorder_level: Optional[Union[int, float]]=None
    gst_slab: Optional[float]=None
    is_controlled: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PurchaseOrders(BaseModel):
    po_number: Optional[str]=None
    supplier_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    order_date_dt: Optional[Any]=None
    total_amount: Optional[float]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPurchaseOrders(BaseModel):
    po_number: Optional[str]=None
    supplier_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    order_date_dt: Optional[Any]=None
    total_amount: Optional[float]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StaffProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    role_code: Optional[str]=None
    branch_id: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadStaffProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    role_code: Optional[str]=None
    branch_id: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StockTransferItems(BaseModel):
    transfer_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadStockTransferItems(BaseModel):
    transfer_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StockTransfers(BaseModel):
    transfer_number: Optional[str]=None
    source_branch_id: Optional[Union[int, float]]=None
    source_warehouse_id: Optional[Union[int, float]]=None
    dest_branch_id: Optional[Union[int, float]]=None
    dest_warehouse_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    requested_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadStockTransfers(BaseModel):
    transfer_number: Optional[str]=None
    source_branch_id: Optional[Union[int, float]]=None
    source_warehouse_id: Optional[Union[int, float]]=None
    dest_branch_id: Optional[Union[int, float]]=None
    dest_warehouse_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    requested_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Suppliers(BaseModel):
    name: str
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    address: Optional[str]=None
    ntn: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSuppliers(BaseModel):
    name: str
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    address: Optional[str]=None
    ntn: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Warehouses(BaseModel):
    branch_id: Optional[Union[int, float]]=None
    warehouse_name: str
    warehouse_code: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadWarehouses(BaseModel):
    branch_id: Optional[Union[int, float]]=None
    warehouse_name: str
    warehouse_code: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostGrnHeaders(BaseModel):
    grn_number: Optional[str]=None
    po_id: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    grn_date_dt: Optional[str]=None
    total_amount: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGrnHeadersId(BaseModel):
    id: str = Field(..., max_length=100)
    grn_number: Optional[str]=None
    po_id: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    grn_date_dt: Optional[str]=None
    total_amount: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLicenses(BaseModel):
    license_key: Optional[str]=None
    hardware_fingerprint: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    modules_allowed: Optional[str]=None
    is_active: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutLicensesId(BaseModel):
    id: str = Field(..., max_length=100)
    license_key: Optional[str]=None
    hardware_fingerprint: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    modules_allowed: Optional[str]=None
    is_active: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostStaffProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    role_code: Optional[str]=None
    branch_id: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStaffProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    role_code: Optional[str]=None
    branch_id: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProducts(BaseModel):
    name: str = Field(..., max_length=255)
    barcode: Optional[str]=None
    generic_name: Optional[str]=None
    brand: Optional[str]=None
    drap_category: Optional[str]=None
    dosage_form: Optional[str]=None
    strength: Optional[str]=None
    unit: Optional[str]=None
    reorder_level: Optional[Union[int, float]]=None
    gst_slab: Optional[Any]=None
    is_controlled: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStockTransfers(BaseModel):
    transfer_number: Optional[str]=None
    source_branch_id: Optional[Union[int, float]]=None
    source_warehouse_id: Optional[Union[int, float]]=None
    dest_branch_id: Optional[Union[int, float]]=None
    dest_warehouse_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    requested_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStockTransfersId(BaseModel):
    id: str = Field(..., max_length=100)
    transfer_number: Optional[str]=None
    source_branch_id: Optional[Union[int, float]]=None
    source_warehouse_id: Optional[Union[int, float]]=None
    dest_branch_id: Optional[Union[int, float]]=None
    dest_warehouse_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    requested_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInventory(BaseModel):
    product_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    expiry_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInventoryId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    expiry_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    action_type: Optional[str]=None
    table_name: Optional[str]=None
    record_id: Optional[Union[int, float]]=None
    old_value_json: Optional[str]=None
    new_value_json: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    action_type: Optional[str]=None
    table_name: Optional[str]=None
    record_id: Optional[Union[int, float]]=None
    old_value_json: Optional[str]=None
    new_value_json: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPermissions(BaseModel):
    role_code: Optional[str]=None
    permission_key: Optional[str]=None
    is_allowed: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutPermissionsId(BaseModel):
    id: str = Field(..., max_length=100)
    role_code: Optional[str]=None
    permission_key: Optional[str]=None
    is_allowed: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostCustomers(BaseModel):
    name: str = Field(..., max_length=255)
    phone: Optional[str]=None
    address: Optional[str]=None
    ntn: Optional[str]=None
    credit_limit: Optional[Any]=None
    current_balance: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCustomersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    phone: Optional[str]=None
    address: Optional[str]=None
    ntn: Optional[str]=None
    credit_limit: Optional[Any]=None
    current_balance: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPurchaseOrders(BaseModel):
    po_number: Optional[str]=None
    supplier_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    order_date_dt: Optional[str]=None
    total_amount: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPurchaseOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    po_number: Optional[str]=None
    supplier_id: Optional[Union[int, float]]=None
    branch_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    order_date_dt: Optional[str]=None
    total_amount: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSuppliers(BaseModel):
    name: str = Field(..., max_length=255)
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    address: Optional[str]=None
    ntn: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSuppliersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    address: Optional[str]=None
    ntn: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBranches(BaseModel):
    branch_name: str = Field(..., max_length=255)
    branch_code: Optional[str]=None
    address: Optional[str]=None
    phone: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBranchesId(BaseModel):
    id: str = Field(..., max_length=100)
    branch_name: str = Field(..., max_length=255)
    branch_code: Optional[str]=None
    address: Optional[str]=None
    phone: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductBatches(BaseModel):
    product_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    batch_no: str = Field(..., max_length=100)
    mfg_date_dt: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    mrp: Optional[Any]=None
    cost_price: Optional[Any]=None
    quantity_on_hand: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductBatchesId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Optional[Union[int, float]]=None
    warehouse_id: Optional[Union[int, float]]=None
    batch_no: str = Field(..., max_length=100)
    mfg_date_dt: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    mrp: Optional[Any]=None
    cost_price: Optional[Any]=None
    quantity_on_hand: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInvoices(BaseModel):
    invoice_number: Optional[str]=None
    branch_id: Optional[Union[int, float]]=None
    customer_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    invoice_date_dt: Optional[str]=None
    subtotal: Optional[Any]=None
    gst_amount: Optional[Any]=None
    discount_amount: Optional[Any]=None
    net_total: Optional[Any]=None
    payment_method: Optional[str]=None
    fbr_invoice_no: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInvoicesId(BaseModel):
    id: str = Field(..., max_length=100)
    invoice_number: Optional[str]=None
    branch_id: Optional[Union[int, float]]=None
    customer_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    invoice_date_dt: Optional[str]=None
    subtotal: Optional[Any]=None
    gst_amount: Optional[Any]=None
    discount_amount: Optional[Any]=None
    net_total: Optional[Any]=None
    payment_method: Optional[str]=None
    fbr_invoice_no: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    barcode: Optional[str]=None
    generic_name: Optional[str]=None
    brand: Optional[str]=None
    drap_category: Optional[str]=None
    dosage_form: Optional[str]=None
    strength: Optional[str]=None
    unit: Optional[str]=None
    reorder_level: Optional[Union[int, float]]=None
    gst_slab: Optional[Any]=None
    is_controlled: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNumberSeries(BaseModel):
    branch_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    prefix: Optional[str]=None
    current_number: Optional[Union[int, float]]=None
    year: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutNumberSeriesId(BaseModel):
    id: str = Field(..., max_length=100)
    branch_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    prefix: Optional[str]=None
    current_number: Optional[Union[int, float]]=None
    year: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostStockTransferItems(BaseModel):
    transfer_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStockTransferItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    transfer_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInvoiceItems(BaseModel):
    invoice_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    unit_price: Optional[Any]=None
    discount: Optional[Any]=None
    gst_amount: Optional[Any]=None
    total_price: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInvoiceItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    invoice_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    unit_price: Optional[Any]=None
    discount: Optional[Any]=None
    gst_amount: Optional[Any]=None
    total_price: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCompanySettings(BaseModel):
    company_name: Optional[str]=None
    owner_name: Optional[str]=None
    drap_license_no: Optional[str]=None
    ntn: Optional[str]=None
    strn: Optional[str]=None
    address: Optional[str]=None
    logo_path: Optional[str]=None
    stamp_path: Optional[str]=None
    signature_path: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCompanySettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    company_name: Optional[str]=None
    owner_name: Optional[str]=None
    drap_license_no: Optional[str]=None
    ntn: Optional[str]=None
    strn: Optional[str]=None
    address: Optional[str]=None
    logo_path: Optional[str]=None
    stamp_path: Optional[str]=None
    signature_path: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGrnItems(BaseModel):
    grn_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_no: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    cost_price: Optional[Any]=None
    mrp: Optional[Any]=None
    quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGrnItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    grn_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    batch_no: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    cost_price: Optional[Any]=None
    mrp: Optional[Any]=None
    quantity: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWarehouses(BaseModel):
    branch_id: Optional[Union[int, float]]=None
    warehouse_name: str = Field(..., max_length=255)
    warehouse_code: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWarehousesId(BaseModel):
    id: str = Field(..., max_length=100)
    branch_id: Optional[Union[int, float]]=None
    warehouse_name: str = Field(..., max_length=255)
    warehouse_code: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetStaffProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_staff_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGrnHeadersIdQueryParams(BaseModel):
    """Query parameter validation for get_grn_headers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGrnHeadersIdQueryParams(BaseModel):
    """Query parameter validation for delete_grn_headers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLicensesIdQueryParams(BaseModel):
    """Query parameter validation for get_licenses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLicensesIdQueryParams(BaseModel):
    """Query parameter validation for delete_licenses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStockTransfersIdQueryParams(BaseModel):
    """Query parameter validation for get_stock_transfers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStaffProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_staff_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStockTransfersIdQueryParams(BaseModel):
    """Query parameter validation for delete_stock_transfers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInventoryIdQueryParams(BaseModel):
    """Query parameter validation for get_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInventoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPermissionsIdQueryParams(BaseModel):
    """Query parameter validation for get_permissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePermissionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_permissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCustomersIdQueryParams(BaseModel):
    """Query parameter validation for get_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCustomersIdQueryParams(BaseModel):
    """Query parameter validation for delete_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStockTransferItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_stock_transfer_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInvoiceItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_invoice_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPurchaseOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_purchase_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePurchaseOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_purchase_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCompanySettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_company_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSuppliersIdQueryParams(BaseModel):
    """Query parameter validation for get_suppliers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSuppliersIdQueryParams(BaseModel):
    """Query parameter validation for delete_suppliers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBranchesIdQueryParams(BaseModel):
    """Query parameter validation for get_branches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBranchesIdQueryParams(BaseModel):
    """Query parameter validation for delete_branches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductBatchesIdQueryParams(BaseModel):
    """Query parameter validation for get_product_batches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGrnItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_grn_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for get_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNumberSeriesIdQueryParams(BaseModel):
    """Query parameter validation for get_number_series_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNumberSeriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_number_series_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStockTransferItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_stock_transfer_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInvoiceItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_invoice_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCompanySettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_company_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGrnItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_grn_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductBatchesIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_batches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWarehousesIdQueryParams(BaseModel):
    """Query parameter validation for get_warehouses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWarehousesIdQueryParams(BaseModel):
    """Query parameter validation for delete_warehouses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

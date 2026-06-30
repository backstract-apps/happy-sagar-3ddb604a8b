from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AuditLogs(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    branch_id = Column(Integer, nullable=True)
    action_type = Column(String, nullable=True)
    table_name = Column(String, nullable=True)
    record_id = Column(Integer, nullable=True)
    old_value_json = Column(String, nullable=True)
    new_value_json = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Branches(Base):
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    branch_name = Column(String)
    branch_code = Column(String, nullable=True)
    address = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CompanySettings(Base):
    __tablename__ = "company_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String, nullable=True)
    owner_name = Column(String, nullable=True)
    drap_license_no = Column(String, nullable=True)
    ntn = Column(String, nullable=True)
    strn = Column(String, nullable=True)
    address = Column(String, nullable=True)
    logo_path = Column(String, nullable=True)
    stamp_path = Column(String, nullable=True)
    signature_path = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Customers(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    phone = Column(String, nullable=True)
    address = Column(String, nullable=True)
    ntn = Column(String, nullable=True)
    credit_limit = Column(Float, nullable=True)
    current_balance = Column(Float, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GrnHeaders(Base):
    __tablename__ = "grn_headers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    grn_number = Column(String, nullable=True)
    po_id = Column(Integer, nullable=True)
    supplier_id = Column(Integer, nullable=True)
    branch_id = Column(Integer, nullable=True)
    warehouse_id = Column(Integer, nullable=True)
    grn_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    total_amount = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GrnItems(Base):
    __tablename__ = "grn_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    grn_id = Column(Integer, nullable=True)
    product_id = Column(Integer, nullable=True)
    batch_no = Column(String, nullable=True)
    expiry_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    cost_price = Column(Float, nullable=True)
    mrp = Column(Float, nullable=True)
    quantity = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, nullable=True)
    quantity = Column(Integer, nullable=True)
    expiry_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class InvoiceItems(Base):
    __tablename__ = "invoice_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_id = Column(Integer, nullable=True)
    product_id = Column(Integer, nullable=True)
    batch_id = Column(Integer, nullable=True)
    quantity = Column(Integer, nullable=True)
    unit_price = Column(Float, nullable=True)
    discount = Column(Float, nullable=True)
    gst_amount = Column(Float, nullable=True)
    total_price = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Invoices(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_number = Column(String, nullable=True)
    branch_id = Column(Integer, nullable=True)
    customer_id = Column(Integer, nullable=True)
    user_id = Column(Integer, nullable=True)
    invoice_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    subtotal = Column(Float, nullable=True)
    gst_amount = Column(Float, nullable=True)
    discount_amount = Column(Float, nullable=True)
    net_total = Column(Float, nullable=True)
    payment_method = Column(String, nullable=True)
    fbr_invoice_no = Column(String, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Licenses(Base):
    __tablename__ = "licenses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    license_key = Column(String, nullable=True)
    hardware_fingerprint = Column(String, nullable=True)
    expiry_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    modules_allowed = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)


class NumberSeries(Base):
    __tablename__ = "number_series"

    id = Column(Integer, primary_key=True, autoincrement=True)
    branch_id = Column(Integer, nullable=True)
    document_type = Column(String, nullable=True)
    prefix = Column(String, nullable=True)
    current_number = Column(Integer, nullable=True)
    year = Column(Integer, nullable=True)


class Permissions(Base):
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    role_code = Column(String, nullable=True)
    permission_key = Column(String, nullable=True)
    is_allowed = Column(Integer, nullable=True)


class ProductBatches(Base):
    __tablename__ = "product_batches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, nullable=True)
    warehouse_id = Column(Integer, nullable=True)
    batch_no = Column(String)
    mfg_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    expiry_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    mrp = Column(Float, nullable=True)
    cost_price = Column(Float, nullable=True)
    quantity_on_hand = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Products(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    barcode = Column(String, nullable=True)
    generic_name = Column(String, nullable=True)
    brand = Column(String, nullable=True)
    drap_category = Column(String, nullable=True)
    dosage_form = Column(String, nullable=True)
    strength = Column(String, nullable=True)
    unit = Column(String, nullable=True)
    reorder_level = Column(Integer, nullable=True)
    gst_slab = Column(Float, nullable=True)
    is_controlled = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PurchaseOrders(Base):
    __tablename__ = "purchase_orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    po_number = Column(String, nullable=True)
    supplier_id = Column(Integer, nullable=True)
    branch_id = Column(Integer, nullable=True)
    warehouse_id = Column(Integer, nullable=True)
    order_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    total_amount = Column(Float, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StaffProfiles(Base):
    __tablename__ = "staff_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    full_name = Column(String, nullable=True)
    role_code = Column(String, nullable=True)
    branch_id = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StockTransferItems(Base):
    __tablename__ = "stock_transfer_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    transfer_id = Column(Integer, nullable=True)
    product_id = Column(Integer, nullable=True)
    batch_id = Column(Integer, nullable=True)
    quantity = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StockTransfers(Base):
    __tablename__ = "stock_transfers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    transfer_number = Column(String, nullable=True)
    source_branch_id = Column(Integer, nullable=True)
    source_warehouse_id = Column(Integer, nullable=True)
    dest_branch_id = Column(Integer, nullable=True)
    dest_warehouse_id = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    requested_by = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Suppliers(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    contact_person = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    address = Column(String, nullable=True)
    ntn = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Warehouses(Base):
    __tablename__ = "warehouses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    branch_id = Column(Integer, nullable=True)
    warehouse_name = Column(String)
    warehouse_code = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))



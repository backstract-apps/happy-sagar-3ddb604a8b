from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_grn_headers(
    request: Request,
    db: Session,
):

    query = db.query(models.GrnHeaders)

    grn_headers_all = query.all()
    grn_headers_all = (
        [new_data.to_dict() for new_data in grn_headers_all]
        if grn_headers_all
        else grn_headers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_headers_all": grn_headers_all},
    }
    return res


async def get_staff_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.StaffProfiles)

    staff_profiles_all = query.all()
    staff_profiles_all = (
        [new_data.to_dict() for new_data in staff_profiles_all]
        if staff_profiles_all
        else staff_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_profiles_all": staff_profiles_all},
    }
    return res


async def get_staff_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StaffProfiles)
    query = query.filter(and_(models.StaffProfiles.id == id))

    staff_profiles_one = query.first()

    staff_profiles_one = (
        (
            staff_profiles_one.to_dict()
            if hasattr(staff_profiles_one, "to_dict")
            else vars(staff_profiles_one)
        )
        if staff_profiles_one
        else staff_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_profiles_one": staff_profiles_one},
    }
    return res


async def get_grn_headers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GrnHeaders)
    query = query.filter(and_(models.GrnHeaders.id == id))

    grn_headers_one = query.first()

    grn_headers_one = (
        (
            grn_headers_one.to_dict()
            if hasattr(grn_headers_one, "to_dict")
            else vars(grn_headers_one)
        )
        if grn_headers_one
        else grn_headers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_headers_one": grn_headers_one},
    }
    return res


async def post_grn_headers(
    request: Request,
    db: Session,
    raw_data: schemas.PostGrnHeaders,
):
    grn_number: str = raw_data.grn_number
    po_id: Union[int, float] = raw_data.po_id
    supplier_id: Union[int, float] = raw_data.supplier_id
    branch_id: Union[int, float] = raw_data.branch_id
    warehouse_id: Union[int, float] = raw_data.warehouse_id
    grn_date_dt: str = convert_to_datetime(raw_data.grn_date_dt)
    total_amount: float = raw_data.total_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "po_id": po_id,
        "branch_id": branch_id,
        "grn_number": grn_number,
        "grn_date_dt": grn_date_dt,
        "supplier_id": supplier_id,
        "total_amount": total_amount,
        "warehouse_id": warehouse_id,
        "created_at_dt": created_at_dt,
    }
    new_grn_headers = models.GrnHeaders(**record_to_be_added)
    db.add(new_grn_headers)
    db.commit()
    db.refresh(new_grn_headers)
    grn_headers_inserted_record = new_grn_headers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_headers_inserted_record": grn_headers_inserted_record},
    }
    return res


async def put_grn_headers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGrnHeadersId,
):
    id: str = raw_data.id
    grn_number: str = raw_data.grn_number
    po_id: Union[int, float] = raw_data.po_id
    supplier_id: Union[int, float] = raw_data.supplier_id
    branch_id: Union[int, float] = raw_data.branch_id
    warehouse_id: Union[int, float] = raw_data.warehouse_id
    grn_date_dt: str = convert_to_datetime(raw_data.grn_date_dt)
    total_amount: float = raw_data.total_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GrnHeaders)
    query = query.filter(and_(models.GrnHeaders.id == id))
    grn_headers_edited_record = query.first()

    if grn_headers_edited_record:
        for key, value in {
            "id": id,
            "po_id": po_id,
            "branch_id": branch_id,
            "grn_number": grn_number,
            "grn_date_dt": grn_date_dt,
            "supplier_id": supplier_id,
            "total_amount": total_amount,
            "warehouse_id": warehouse_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(grn_headers_edited_record, key, value)

        db.commit()

        db.refresh(grn_headers_edited_record)

        grn_headers_edited_record = (
            grn_headers_edited_record.to_dict()
            if hasattr(grn_headers_edited_record, "to_dict")
            else vars(grn_headers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_headers_edited_record": grn_headers_edited_record},
    }
    return res


async def delete_grn_headers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GrnHeaders)
    query = query.filter(and_(models.GrnHeaders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        grn_headers_deleted = record_to_delete.to_dict()
    else:
        grn_headers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_headers_deleted": grn_headers_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_licenses(
    request: Request,
    db: Session,
):

    query = db.query(models.Licenses)

    licenses_all = query.all()
    licenses_all = (
        [new_data.to_dict() for new_data in licenses_all]
        if licenses_all
        else licenses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"licenses_all": licenses_all},
    }
    return res


async def get_licenses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Licenses)
    query = query.filter(and_(models.Licenses.id == id))

    licenses_one = query.first()

    licenses_one = (
        (
            licenses_one.to_dict()
            if hasattr(licenses_one, "to_dict")
            else vars(licenses_one)
        )
        if licenses_one
        else licenses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"licenses_one": licenses_one},
    }
    return res


async def post_licenses(
    request: Request,
    db: Session,
    raw_data: schemas.PostLicenses,
):
    license_key: str = raw_data.license_key
    hardware_fingerprint: str = raw_data.hardware_fingerprint
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    modules_allowed: str = raw_data.modules_allowed
    is_active: Union[int, float] = raw_data.is_active

    record_to_be_added = {
        "is_active": is_active,
        "license_key": license_key,
        "expiry_date_dt": expiry_date_dt,
        "modules_allowed": modules_allowed,
        "hardware_fingerprint": hardware_fingerprint,
    }
    new_licenses = models.Licenses(**record_to_be_added)
    db.add(new_licenses)
    db.commit()
    db.refresh(new_licenses)
    licenses_inserted_record = new_licenses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"licenses_inserted_record": licenses_inserted_record},
    }
    return res


async def put_licenses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLicensesId,
):
    id: str = raw_data.id
    license_key: str = raw_data.license_key
    hardware_fingerprint: str = raw_data.hardware_fingerprint
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    modules_allowed: str = raw_data.modules_allowed
    is_active: Union[int, float] = raw_data.is_active

    query = db.query(models.Licenses)
    query = query.filter(and_(models.Licenses.id == id))
    licenses_edited_record = query.first()

    if licenses_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "license_key": license_key,
            "expiry_date_dt": expiry_date_dt,
            "modules_allowed": modules_allowed,
            "hardware_fingerprint": hardware_fingerprint,
        }.items():
            setattr(licenses_edited_record, key, value)

        db.commit()

        db.refresh(licenses_edited_record)

        licenses_edited_record = (
            licenses_edited_record.to_dict()
            if hasattr(licenses_edited_record, "to_dict")
            else vars(licenses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"licenses_edited_record": licenses_edited_record},
    }
    return res


async def delete_licenses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Licenses)
    query = query.filter(and_(models.Licenses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        licenses_deleted = record_to_delete.to_dict()
    else:
        licenses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"licenses_deleted": licenses_deleted},
    }
    return res


async def get_stock_transfers(
    request: Request,
    db: Session,
):

    query = db.query(models.StockTransfers)

    stock_transfers_all = query.all()
    stock_transfers_all = (
        [new_data.to_dict() for new_data in stock_transfers_all]
        if stock_transfers_all
        else stock_transfers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transfers_all": stock_transfers_all},
    }
    return res


async def post_staff_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostStaffProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role_code: str = raw_data.role_code
    branch_id: Union[int, float] = raw_data.branch_id
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "branch_id": branch_id,
        "full_name": full_name,
        "is_active": is_active,
        "role_code": role_code,
        "created_at_dt": created_at_dt,
    }
    new_staff_profiles = models.StaffProfiles(**record_to_be_added)
    db.add(new_staff_profiles)
    db.commit()
    db.refresh(new_staff_profiles)
    staff_profiles_inserted_record = new_staff_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_profiles_inserted_record": staff_profiles_inserted_record},
    }
    return res


async def get_stock_transfers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockTransfers)
    query = query.filter(and_(models.StockTransfers.id == id))

    stock_transfers_one = query.first()

    stock_transfers_one = (
        (
            stock_transfers_one.to_dict()
            if hasattr(stock_transfers_one, "to_dict")
            else vars(stock_transfers_one)
        )
        if stock_transfers_one
        else stock_transfers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transfers_one": stock_transfers_one},
    }
    return res


async def get_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AuditLogs)

    audit_logs_all = query.all()
    audit_logs_all = (
        [new_data.to_dict() for new_data in audit_logs_all]
        if audit_logs_all
        else audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_all": audit_logs_all},
    }
    return res


async def get_inventory(
    request: Request,
    db: Session,
):

    query = db.query(models.Inventory)

    inventory_all = query.all()
    inventory_all = (
        [new_data.to_dict() for new_data in inventory_all]
        if inventory_all
        else inventory_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_all": inventory_all},
    }
    return res


async def put_staff_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStaffProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role_code: str = raw_data.role_code
    branch_id: Union[int, float] = raw_data.branch_id
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StaffProfiles)
    query = query.filter(and_(models.StaffProfiles.id == id))
    staff_profiles_edited_record = query.first()

    if staff_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "branch_id": branch_id,
            "full_name": full_name,
            "is_active": is_active,
            "role_code": role_code,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(staff_profiles_edited_record, key, value)

        db.commit()

        db.refresh(staff_profiles_edited_record)

        staff_profiles_edited_record = (
            staff_profiles_edited_record.to_dict()
            if hasattr(staff_profiles_edited_record, "to_dict")
            else vars(staff_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_profiles_edited_record": staff_profiles_edited_record},
    }
    return res


async def delete_staff_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StaffProfiles)
    query = query.filter(and_(models.StaffProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        staff_profiles_deleted = record_to_delete.to_dict()
    else:
        staff_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"staff_profiles_deleted": staff_profiles_deleted},
    }
    return res


async def get_products(
    request: Request,
    db: Session,
):

    query = db.query(models.Products)

    products_all = query.all()
    products_all = (
        [new_data.to_dict() for new_data in products_all]
        if products_all
        else products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_all": products_all},
    }
    return res


async def get_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    products_one = query.first()

    products_one = (
        (
            products_one.to_dict()
            if hasattr(products_one, "to_dict")
            else vars(products_one)
        )
        if products_one
        else products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_one": products_one},
    }
    return res


async def post_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostProducts,
):
    name: str = raw_data.name
    barcode: str = raw_data.barcode
    generic_name: str = raw_data.generic_name
    brand: str = raw_data.brand
    drap_category: str = raw_data.drap_category
    dosage_form: str = raw_data.dosage_form
    strength: str = raw_data.strength
    unit: str = raw_data.unit
    reorder_level: Union[int, float] = raw_data.reorder_level
    gst_slab: float = raw_data.gst_slab
    is_controlled: Union[int, float] = raw_data.is_controlled
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "unit": unit,
        "brand": brand,
        "barcode": barcode,
        "gst_slab": gst_slab,
        "strength": strength,
        "is_active": is_active,
        "dosage_form": dosage_form,
        "generic_name": generic_name,
        "created_at_dt": created_at_dt,
        "drap_category": drap_category,
        "is_controlled": is_controlled,
        "reorder_level": reorder_level,
        "updated_at_dt": updated_at_dt,
    }
    new_products = models.Products(**record_to_be_added)
    db.add(new_products)
    db.commit()
    db.refresh(new_products)
    products_inserted_record = new_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_inserted_record": products_inserted_record},
    }
    return res


async def post_stock_transfers(
    request: Request,
    db: Session,
    raw_data: schemas.PostStockTransfers,
):
    transfer_number: str = raw_data.transfer_number
    source_branch_id: Union[int, float] = raw_data.source_branch_id
    source_warehouse_id: Union[int, float] = raw_data.source_warehouse_id
    dest_branch_id: Union[int, float] = raw_data.dest_branch_id
    dest_warehouse_id: Union[int, float] = raw_data.dest_warehouse_id
    status: str = raw_data.status
    requested_by: Union[int, float] = raw_data.requested_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "requested_by": requested_by,
        "created_at_dt": created_at_dt,
        "dest_branch_id": dest_branch_id,
        "transfer_number": transfer_number,
        "source_branch_id": source_branch_id,
        "dest_warehouse_id": dest_warehouse_id,
        "source_warehouse_id": source_warehouse_id,
    }
    new_stock_transfers = models.StockTransfers(**record_to_be_added)
    db.add(new_stock_transfers)
    db.commit()
    db.refresh(new_stock_transfers)
    stock_transfers_inserted_record = new_stock_transfers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transfers_inserted_record": stock_transfers_inserted_record},
    }
    return res


async def put_stock_transfers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStockTransfersId,
):
    id: str = raw_data.id
    transfer_number: str = raw_data.transfer_number
    source_branch_id: Union[int, float] = raw_data.source_branch_id
    source_warehouse_id: Union[int, float] = raw_data.source_warehouse_id
    dest_branch_id: Union[int, float] = raw_data.dest_branch_id
    dest_warehouse_id: Union[int, float] = raw_data.dest_warehouse_id
    status: str = raw_data.status
    requested_by: Union[int, float] = raw_data.requested_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StockTransfers)
    query = query.filter(and_(models.StockTransfers.id == id))
    stock_transfers_edited_record = query.first()

    if stock_transfers_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "requested_by": requested_by,
            "created_at_dt": created_at_dt,
            "dest_branch_id": dest_branch_id,
            "transfer_number": transfer_number,
            "source_branch_id": source_branch_id,
            "dest_warehouse_id": dest_warehouse_id,
            "source_warehouse_id": source_warehouse_id,
        }.items():
            setattr(stock_transfers_edited_record, key, value)

        db.commit()

        db.refresh(stock_transfers_edited_record)

        stock_transfers_edited_record = (
            stock_transfers_edited_record.to_dict()
            if hasattr(stock_transfers_edited_record, "to_dict")
            else vars(stock_transfers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transfers_edited_record": stock_transfers_edited_record},
    }
    return res


async def delete_stock_transfers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockTransfers)
    query = query.filter(and_(models.StockTransfers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stock_transfers_deleted = record_to_delete.to_dict()
    else:
        stock_transfers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transfers_deleted": stock_transfers_deleted},
    }
    return res


async def get_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Inventory)
    query = query.filter(and_(models.Inventory.id == id))

    inventory_one = query.first()

    inventory_one = (
        (
            inventory_one.to_dict()
            if hasattr(inventory_one, "to_dict")
            else vars(inventory_one)
        )
        if inventory_one
        else inventory_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_one": inventory_one},
    }
    return res


async def post_inventory(
    request: Request,
    db: Session,
    raw_data: schemas.PostInventory,
):
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "quantity": quantity,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "expiry_date_dt": expiry_date_dt,
    }
    new_inventory = models.Inventory(**record_to_be_added)
    db.add(new_inventory)
    db.commit()
    db.refresh(new_inventory)
    inventory_inserted_record = new_inventory.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_inserted_record": inventory_inserted_record},
    }
    return res


async def put_inventory_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInventoryId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Inventory)
    query = query.filter(and_(models.Inventory.id == id))
    inventory_edited_record = query.first()

    if inventory_edited_record:
        for key, value in {
            "id": id,
            "quantity": quantity,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "expiry_date_dt": expiry_date_dt,
        }.items():
            setattr(inventory_edited_record, key, value)

        db.commit()

        db.refresh(inventory_edited_record)

        inventory_edited_record = (
            inventory_edited_record.to_dict()
            if hasattr(inventory_edited_record, "to_dict")
            else vars(inventory_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_edited_record": inventory_edited_record},
    }
    return res


async def delete_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Inventory)
    query = query.filter(and_(models.Inventory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        inventory_deleted = record_to_delete.to_dict()
    else:
        inventory_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_deleted": inventory_deleted},
    }
    return res


async def get_suppliers(
    request: Request,
    db: Session,
):

    query = db.query(models.Suppliers)

    suppliers_all = query.all()
    suppliers_all = (
        [new_data.to_dict() for new_data in suppliers_all]
        if suppliers_all
        else suppliers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_all": suppliers_all},
    }
    return res


async def get_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    audit_logs_one = query.first()

    audit_logs_one = (
        (
            audit_logs_one.to_dict()
            if hasattr(audit_logs_one, "to_dict")
            else vars(audit_logs_one)
        )
        if audit_logs_one
        else audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_one": audit_logs_one},
    }
    return res


async def post_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAuditLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    branch_id: Union[int, float] = raw_data.branch_id
    action_type: str = raw_data.action_type
    table_name: str = raw_data.table_name
    record_id: Union[int, float] = raw_data.record_id
    old_value_json: str = raw_data.old_value_json
    new_value_json: str = raw_data.new_value_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "branch_id": branch_id,
        "record_id": record_id,
        "table_name": table_name,
        "action_type": action_type,
        "created_at_dt": created_at_dt,
        "new_value_json": new_value_json,
        "old_value_json": old_value_json,
    }
    new_audit_logs = models.AuditLogs(**record_to_be_added)
    db.add(new_audit_logs)
    db.commit()
    db.refresh(new_audit_logs)
    audit_logs_inserted_record = new_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_inserted_record": audit_logs_inserted_record},
    }
    return res


async def put_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAuditLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    branch_id: Union[int, float] = raw_data.branch_id
    action_type: str = raw_data.action_type
    table_name: str = raw_data.table_name
    record_id: Union[int, float] = raw_data.record_id
    old_value_json: str = raw_data.old_value_json
    new_value_json: str = raw_data.new_value_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))
    audit_logs_edited_record = query.first()

    if audit_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "branch_id": branch_id,
            "record_id": record_id,
            "table_name": table_name,
            "action_type": action_type,
            "created_at_dt": created_at_dt,
            "new_value_json": new_value_json,
            "old_value_json": old_value_json,
        }.items():
            setattr(audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(audit_logs_edited_record)

        audit_logs_edited_record = (
            audit_logs_edited_record.to_dict()
            if hasattr(audit_logs_edited_record, "to_dict")
            else vars(audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_edited_record": audit_logs_edited_record},
    }
    return res


async def delete_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        audit_logs_deleted = record_to_delete.to_dict()
    else:
        audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_deleted": audit_logs_deleted},
    }
    return res


async def get_permissions(
    request: Request,
    db: Session,
):

    query = db.query(models.Permissions)

    permissions_all = query.all()
    permissions_all = (
        [new_data.to_dict() for new_data in permissions_all]
        if permissions_all
        else permissions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"permissions_all": permissions_all},
    }
    return res


async def get_permissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Permissions)
    query = query.filter(and_(models.Permissions.id == id))

    permissions_one = query.first()

    permissions_one = (
        (
            permissions_one.to_dict()
            if hasattr(permissions_one, "to_dict")
            else vars(permissions_one)
        )
        if permissions_one
        else permissions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"permissions_one": permissions_one},
    }
    return res


async def post_permissions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPermissions,
):
    role_code: str = raw_data.role_code
    permission_key: str = raw_data.permission_key
    is_allowed: Union[int, float] = raw_data.is_allowed

    record_to_be_added = {
        "role_code": role_code,
        "is_allowed": is_allowed,
        "permission_key": permission_key,
    }
    new_permissions = models.Permissions(**record_to_be_added)
    db.add(new_permissions)
    db.commit()
    db.refresh(new_permissions)
    permissions_inserted_record = new_permissions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"permissions_inserted_record": permissions_inserted_record},
    }
    return res


async def put_permissions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPermissionsId,
):
    id: str = raw_data.id
    role_code: str = raw_data.role_code
    permission_key: str = raw_data.permission_key
    is_allowed: Union[int, float] = raw_data.is_allowed

    query = db.query(models.Permissions)
    query = query.filter(and_(models.Permissions.id == id))
    permissions_edited_record = query.first()

    if permissions_edited_record:
        for key, value in {
            "id": id,
            "role_code": role_code,
            "is_allowed": is_allowed,
            "permission_key": permission_key,
        }.items():
            setattr(permissions_edited_record, key, value)

        db.commit()

        db.refresh(permissions_edited_record)

        permissions_edited_record = (
            permissions_edited_record.to_dict()
            if hasattr(permissions_edited_record, "to_dict")
            else vars(permissions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"permissions_edited_record": permissions_edited_record},
    }
    return res


async def delete_permissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Permissions)
    query = query.filter(and_(models.Permissions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        permissions_deleted = record_to_delete.to_dict()
    else:
        permissions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"permissions_deleted": permissions_deleted},
    }
    return res


async def get_customers(
    request: Request,
    db: Session,
):

    query = db.query(models.Customers)

    customers_all = query.all()
    customers_all = (
        [new_data.to_dict() for new_data in customers_all]
        if customers_all
        else customers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_all": customers_all},
    }
    return res


async def get_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    customers_one = query.first()

    customers_one = (
        (
            customers_one.to_dict()
            if hasattr(customers_one, "to_dict")
            else vars(customers_one)
        )
        if customers_one
        else customers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_one": customers_one},
    }
    return res


async def post_customers(
    request: Request,
    db: Session,
    raw_data: schemas.PostCustomers,
):
    name: str = raw_data.name
    phone: str = raw_data.phone
    address: str = raw_data.address
    ntn: str = raw_data.ntn
    credit_limit: float = raw_data.credit_limit
    current_balance: float = raw_data.current_balance
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "ntn": ntn,
        "name": name,
        "phone": phone,
        "address": address,
        "is_active": is_active,
        "credit_limit": credit_limit,
        "created_at_dt": created_at_dt,
        "current_balance": current_balance,
    }
    new_customers = models.Customers(**record_to_be_added)
    db.add(new_customers)
    db.commit()
    db.refresh(new_customers)
    customers_inserted_record = new_customers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_inserted_record": customers_inserted_record},
    }
    return res


async def put_customers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCustomersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    phone: str = raw_data.phone
    address: str = raw_data.address
    ntn: str = raw_data.ntn
    credit_limit: float = raw_data.credit_limit
    current_balance: float = raw_data.current_balance
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))
    customers_edited_record = query.first()

    if customers_edited_record:
        for key, value in {
            "id": id,
            "ntn": ntn,
            "name": name,
            "phone": phone,
            "address": address,
            "is_active": is_active,
            "credit_limit": credit_limit,
            "created_at_dt": created_at_dt,
            "current_balance": current_balance,
        }.items():
            setattr(customers_edited_record, key, value)

        db.commit()

        db.refresh(customers_edited_record)

        customers_edited_record = (
            customers_edited_record.to_dict()
            if hasattr(customers_edited_record, "to_dict")
            else vars(customers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_edited_record": customers_edited_record},
    }
    return res


async def delete_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        customers_deleted = record_to_delete.to_dict()
    else:
        customers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_deleted": customers_deleted},
    }
    return res


async def get_stock_transfer_items(
    request: Request,
    db: Session,
):

    query = db.query(models.StockTransferItems)

    stock_transfer_items_all = query.all()
    stock_transfer_items_all = (
        [new_data.to_dict() for new_data in stock_transfer_items_all]
        if stock_transfer_items_all
        else stock_transfer_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transfer_items_all": stock_transfer_items_all},
    }
    return res


async def get_product_batches(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductBatches)

    product_batches_all = query.all()
    product_batches_all = (
        [new_data.to_dict() for new_data in product_batches_all]
        if product_batches_all
        else product_batches_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_batches_all": product_batches_all},
    }
    return res


async def get_stock_transfer_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockTransferItems)
    query = query.filter(and_(models.StockTransferItems.id == id))

    stock_transfer_items_one = query.first()

    stock_transfer_items_one = (
        (
            stock_transfer_items_one.to_dict()
            if hasattr(stock_transfer_items_one, "to_dict")
            else vars(stock_transfer_items_one)
        )
        if stock_transfer_items_one
        else stock_transfer_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transfer_items_one": stock_transfer_items_one},
    }
    return res


async def get_invoice_items(
    request: Request,
    db: Session,
):

    query = db.query(models.InvoiceItems)

    invoice_items_all = query.all()
    invoice_items_all = (
        [new_data.to_dict() for new_data in invoice_items_all]
        if invoice_items_all
        else invoice_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_items_all": invoice_items_all},
    }
    return res


async def get_invoice_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InvoiceItems)
    query = query.filter(and_(models.InvoiceItems.id == id))

    invoice_items_one = query.first()

    invoice_items_one = (
        (
            invoice_items_one.to_dict()
            if hasattr(invoice_items_one, "to_dict")
            else vars(invoice_items_one)
        )
        if invoice_items_one
        else invoice_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_items_one": invoice_items_one},
    }
    return res


async def get_purchase_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.PurchaseOrders)

    purchase_orders_all = query.all()
    purchase_orders_all = (
        [new_data.to_dict() for new_data in purchase_orders_all]
        if purchase_orders_all
        else purchase_orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_all": purchase_orders_all},
    }
    return res


async def get_purchase_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseOrders)
    query = query.filter(and_(models.PurchaseOrders.id == id))

    purchase_orders_one = query.first()

    purchase_orders_one = (
        (
            purchase_orders_one.to_dict()
            if hasattr(purchase_orders_one, "to_dict")
            else vars(purchase_orders_one)
        )
        if purchase_orders_one
        else purchase_orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_one": purchase_orders_one},
    }
    return res


async def post_purchase_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostPurchaseOrders,
):
    po_number: str = raw_data.po_number
    supplier_id: Union[int, float] = raw_data.supplier_id
    branch_id: Union[int, float] = raw_data.branch_id
    warehouse_id: Union[int, float] = raw_data.warehouse_id
    order_date_dt: str = convert_to_datetime(raw_data.order_date_dt)
    total_amount: float = raw_data.total_amount
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "branch_id": branch_id,
        "po_number": po_number,
        "supplier_id": supplier_id,
        "total_amount": total_amount,
        "warehouse_id": warehouse_id,
        "created_at_dt": created_at_dt,
        "order_date_dt": order_date_dt,
    }
    new_purchase_orders = models.PurchaseOrders(**record_to_be_added)
    db.add(new_purchase_orders)
    db.commit()
    db.refresh(new_purchase_orders)
    purchase_orders_inserted_record = new_purchase_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_inserted_record": purchase_orders_inserted_record},
    }
    return res


async def put_purchase_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPurchaseOrdersId,
):
    id: str = raw_data.id
    po_number: str = raw_data.po_number
    supplier_id: Union[int, float] = raw_data.supplier_id
    branch_id: Union[int, float] = raw_data.branch_id
    warehouse_id: Union[int, float] = raw_data.warehouse_id
    order_date_dt: str = convert_to_datetime(raw_data.order_date_dt)
    total_amount: float = raw_data.total_amount
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PurchaseOrders)
    query = query.filter(and_(models.PurchaseOrders.id == id))
    purchase_orders_edited_record = query.first()

    if purchase_orders_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "branch_id": branch_id,
            "po_number": po_number,
            "supplier_id": supplier_id,
            "total_amount": total_amount,
            "warehouse_id": warehouse_id,
            "created_at_dt": created_at_dt,
            "order_date_dt": order_date_dt,
        }.items():
            setattr(purchase_orders_edited_record, key, value)

        db.commit()

        db.refresh(purchase_orders_edited_record)

        purchase_orders_edited_record = (
            purchase_orders_edited_record.to_dict()
            if hasattr(purchase_orders_edited_record, "to_dict")
            else vars(purchase_orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_edited_record": purchase_orders_edited_record},
    }
    return res


async def delete_purchase_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseOrders)
    query = query.filter(and_(models.PurchaseOrders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        purchase_orders_deleted = record_to_delete.to_dict()
    else:
        purchase_orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_deleted": purchase_orders_deleted},
    }
    return res


async def get_number_series(
    request: Request,
    db: Session,
):

    query = db.query(models.NumberSeries)

    number_series_all = query.all()
    number_series_all = (
        [new_data.to_dict() for new_data in number_series_all]
        if number_series_all
        else number_series_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"number_series_all": number_series_all},
    }
    return res


async def get_company_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.CompanySettings)

    company_settings_all = query.all()
    company_settings_all = (
        [new_data.to_dict() for new_data in company_settings_all]
        if company_settings_all
        else company_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_settings_all": company_settings_all},
    }
    return res


async def get_invoices(
    request: Request,
    db: Session,
):

    query = db.query(models.Invoices)

    invoices_all = query.all()
    invoices_all = (
        [new_data.to_dict() for new_data in invoices_all]
        if invoices_all
        else invoices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_all": invoices_all},
    }
    return res


async def get_branches(
    request: Request,
    db: Session,
):

    query = db.query(models.Branches)

    branches_all = query.all()
    branches_all = (
        [new_data.to_dict() for new_data in branches_all]
        if branches_all
        else branches_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"branches_all": branches_all},
    }
    return res


async def get_company_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanySettings)
    query = query.filter(and_(models.CompanySettings.id == id))

    company_settings_one = query.first()

    company_settings_one = (
        (
            company_settings_one.to_dict()
            if hasattr(company_settings_one, "to_dict")
            else vars(company_settings_one)
        )
        if company_settings_one
        else company_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_settings_one": company_settings_one},
    }
    return res


async def get_suppliers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))

    suppliers_one = query.first()

    suppliers_one = (
        (
            suppliers_one.to_dict()
            if hasattr(suppliers_one, "to_dict")
            else vars(suppliers_one)
        )
        if suppliers_one
        else suppliers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_one": suppliers_one},
    }
    return res


async def post_suppliers(
    request: Request,
    db: Session,
    raw_data: schemas.PostSuppliers,
):
    name: str = raw_data.name
    contact_person: str = raw_data.contact_person
    phone: str = raw_data.phone
    address: str = raw_data.address
    ntn: str = raw_data.ntn
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "ntn": ntn,
        "name": name,
        "phone": phone,
        "address": address,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "contact_person": contact_person,
    }
    new_suppliers = models.Suppliers(**record_to_be_added)
    db.add(new_suppliers)
    db.commit()
    db.refresh(new_suppliers)
    suppliers_inserted_record = new_suppliers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_inserted_record": suppliers_inserted_record},
    }
    return res


async def put_suppliers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSuppliersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    contact_person: str = raw_data.contact_person
    phone: str = raw_data.phone
    address: str = raw_data.address
    ntn: str = raw_data.ntn
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))
    suppliers_edited_record = query.first()

    if suppliers_edited_record:
        for key, value in {
            "id": id,
            "ntn": ntn,
            "name": name,
            "phone": phone,
            "address": address,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "contact_person": contact_person,
        }.items():
            setattr(suppliers_edited_record, key, value)

        db.commit()

        db.refresh(suppliers_edited_record)

        suppliers_edited_record = (
            suppliers_edited_record.to_dict()
            if hasattr(suppliers_edited_record, "to_dict")
            else vars(suppliers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_edited_record": suppliers_edited_record},
    }
    return res


async def delete_suppliers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        suppliers_deleted = record_to_delete.to_dict()
    else:
        suppliers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_deleted": suppliers_deleted},
    }
    return res


async def get_branches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Branches)
    query = query.filter(and_(models.Branches.id == id))

    branches_one = query.first()

    branches_one = (
        (
            branches_one.to_dict()
            if hasattr(branches_one, "to_dict")
            else vars(branches_one)
        )
        if branches_one
        else branches_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"branches_one": branches_one},
    }
    return res


async def post_branches(
    request: Request,
    db: Session,
    raw_data: schemas.PostBranches,
):
    branch_name: str = raw_data.branch_name
    branch_code: str = raw_data.branch_code
    address: str = raw_data.address
    phone: str = raw_data.phone
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "phone": phone,
        "address": address,
        "is_active": is_active,
        "branch_code": branch_code,
        "branch_name": branch_name,
        "created_at_dt": created_at_dt,
    }
    new_branches = models.Branches(**record_to_be_added)
    db.add(new_branches)
    db.commit()
    db.refresh(new_branches)
    branches_inserted_record = new_branches.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"branches_inserted_record": branches_inserted_record},
    }
    return res


async def put_branches_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBranchesId,
):
    id: str = raw_data.id
    branch_name: str = raw_data.branch_name
    branch_code: str = raw_data.branch_code
    address: str = raw_data.address
    phone: str = raw_data.phone
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Branches)
    query = query.filter(and_(models.Branches.id == id))
    branches_edited_record = query.first()

    if branches_edited_record:
        for key, value in {
            "id": id,
            "phone": phone,
            "address": address,
            "is_active": is_active,
            "branch_code": branch_code,
            "branch_name": branch_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(branches_edited_record, key, value)

        db.commit()

        db.refresh(branches_edited_record)

        branches_edited_record = (
            branches_edited_record.to_dict()
            if hasattr(branches_edited_record, "to_dict")
            else vars(branches_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"branches_edited_record": branches_edited_record},
    }
    return res


async def delete_branches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Branches)
    query = query.filter(and_(models.Branches.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        branches_deleted = record_to_delete.to_dict()
    else:
        branches_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"branches_deleted": branches_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_product_batches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductBatches)
    query = query.filter(and_(models.ProductBatches.id == id))

    product_batches_one = query.first()

    product_batches_one = (
        (
            product_batches_one.to_dict()
            if hasattr(product_batches_one, "to_dict")
            else vars(product_batches_one)
        )
        if product_batches_one
        else product_batches_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_batches_one": product_batches_one},
    }
    return res


async def get_grn_items(
    request: Request,
    db: Session,
):

    query = db.query(models.GrnItems)

    grn_items_all = query.all()
    grn_items_all = (
        [new_data.to_dict() for new_data in grn_items_all]
        if grn_items_all
        else grn_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_items_all": grn_items_all},
    }
    return res


async def post_product_batches(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductBatches,
):
    product_id: Union[int, float] = raw_data.product_id
    warehouse_id: Union[int, float] = raw_data.warehouse_id
    batch_no: str = raw_data.batch_no
    mfg_date_dt: str = convert_to_datetime(raw_data.mfg_date_dt)
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    mrp: float = raw_data.mrp
    cost_price: float = raw_data.cost_price
    quantity_on_hand: Union[int, float] = raw_data.quantity_on_hand
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "mrp": mrp,
        "batch_no": batch_no,
        "cost_price": cost_price,
        "product_id": product_id,
        "mfg_date_dt": mfg_date_dt,
        "warehouse_id": warehouse_id,
        "created_at_dt": created_at_dt,
        "expiry_date_dt": expiry_date_dt,
        "quantity_on_hand": quantity_on_hand,
    }
    new_product_batches = models.ProductBatches(**record_to_be_added)
    db.add(new_product_batches)
    db.commit()
    db.refresh(new_product_batches)
    product_batches_inserted_record = new_product_batches.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_batches_inserted_record": product_batches_inserted_record},
    }
    return res


async def get_grn_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GrnItems)
    query = query.filter(and_(models.GrnItems.id == id))

    grn_items_one = query.first()

    grn_items_one = (
        (
            grn_items_one.to_dict()
            if hasattr(grn_items_one, "to_dict")
            else vars(grn_items_one)
        )
        if grn_items_one
        else grn_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_items_one": grn_items_one},
    }
    return res


async def put_product_batches_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductBatchesId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    warehouse_id: Union[int, float] = raw_data.warehouse_id
    batch_no: str = raw_data.batch_no
    mfg_date_dt: str = convert_to_datetime(raw_data.mfg_date_dt)
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    mrp: float = raw_data.mrp
    cost_price: float = raw_data.cost_price
    quantity_on_hand: Union[int, float] = raw_data.quantity_on_hand
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProductBatches)
    query = query.filter(and_(models.ProductBatches.id == id))
    product_batches_edited_record = query.first()

    if product_batches_edited_record:
        for key, value in {
            "id": id,
            "mrp": mrp,
            "batch_no": batch_no,
            "cost_price": cost_price,
            "product_id": product_id,
            "mfg_date_dt": mfg_date_dt,
            "warehouse_id": warehouse_id,
            "created_at_dt": created_at_dt,
            "expiry_date_dt": expiry_date_dt,
            "quantity_on_hand": quantity_on_hand,
        }.items():
            setattr(product_batches_edited_record, key, value)

        db.commit()

        db.refresh(product_batches_edited_record)

        product_batches_edited_record = (
            product_batches_edited_record.to_dict()
            if hasattr(product_batches_edited_record, "to_dict")
            else vars(product_batches_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_batches_edited_record": product_batches_edited_record},
    }
    return res


async def get_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))

    invoices_one = query.first()

    invoices_one = (
        (
            invoices_one.to_dict()
            if hasattr(invoices_one, "to_dict")
            else vars(invoices_one)
        )
        if invoices_one
        else invoices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_one": invoices_one},
    }
    return res


async def post_invoices(
    request: Request,
    db: Session,
    raw_data: schemas.PostInvoices,
):
    invoice_number: str = raw_data.invoice_number
    branch_id: Union[int, float] = raw_data.branch_id
    customer_id: Union[int, float] = raw_data.customer_id
    user_id: Union[int, float] = raw_data.user_id
    invoice_date_dt: str = convert_to_datetime(raw_data.invoice_date_dt)
    subtotal: float = raw_data.subtotal
    gst_amount: float = raw_data.gst_amount
    discount_amount: float = raw_data.discount_amount
    net_total: float = raw_data.net_total
    payment_method: str = raw_data.payment_method
    fbr_invoice_no: str = raw_data.fbr_invoice_no
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "subtotal": subtotal,
        "branch_id": branch_id,
        "net_total": net_total,
        "gst_amount": gst_amount,
        "customer_id": customer_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "fbr_invoice_no": fbr_invoice_no,
        "invoice_number": invoice_number,
        "payment_method": payment_method,
        "discount_amount": discount_amount,
        "invoice_date_dt": invoice_date_dt,
    }
    new_invoices = models.Invoices(**record_to_be_added)
    db.add(new_invoices)
    db.commit()
    db.refresh(new_invoices)
    invoices_inserted_record = new_invoices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_inserted_record": invoices_inserted_record},
    }
    return res


async def put_invoices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInvoicesId,
):
    id: str = raw_data.id
    invoice_number: str = raw_data.invoice_number
    branch_id: Union[int, float] = raw_data.branch_id
    customer_id: Union[int, float] = raw_data.customer_id
    user_id: Union[int, float] = raw_data.user_id
    invoice_date_dt: str = convert_to_datetime(raw_data.invoice_date_dt)
    subtotal: float = raw_data.subtotal
    gst_amount: float = raw_data.gst_amount
    discount_amount: float = raw_data.discount_amount
    net_total: float = raw_data.net_total
    payment_method: str = raw_data.payment_method
    fbr_invoice_no: str = raw_data.fbr_invoice_no
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))
    invoices_edited_record = query.first()

    if invoices_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "subtotal": subtotal,
            "branch_id": branch_id,
            "net_total": net_total,
            "gst_amount": gst_amount,
            "customer_id": customer_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "fbr_invoice_no": fbr_invoice_no,
            "invoice_number": invoice_number,
            "payment_method": payment_method,
            "discount_amount": discount_amount,
            "invoice_date_dt": invoice_date_dt,
        }.items():
            setattr(invoices_edited_record, key, value)

        db.commit()

        db.refresh(invoices_edited_record)

        invoices_edited_record = (
            invoices_edited_record.to_dict()
            if hasattr(invoices_edited_record, "to_dict")
            else vars(invoices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_edited_record": invoices_edited_record},
    }
    return res


async def delete_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        invoices_deleted = record_to_delete.to_dict()
    else:
        invoices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_deleted": invoices_deleted},
    }
    return res


async def put_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    barcode: str = raw_data.barcode
    generic_name: str = raw_data.generic_name
    brand: str = raw_data.brand
    drap_category: str = raw_data.drap_category
    dosage_form: str = raw_data.dosage_form
    strength: str = raw_data.strength
    unit: str = raw_data.unit
    reorder_level: Union[int, float] = raw_data.reorder_level
    gst_slab: float = raw_data.gst_slab
    is_controlled: Union[int, float] = raw_data.is_controlled
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))
    products_edited_record = query.first()

    if products_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "unit": unit,
            "brand": brand,
            "barcode": barcode,
            "gst_slab": gst_slab,
            "strength": strength,
            "is_active": is_active,
            "dosage_form": dosage_form,
            "generic_name": generic_name,
            "created_at_dt": created_at_dt,
            "drap_category": drap_category,
            "is_controlled": is_controlled,
            "reorder_level": reorder_level,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(products_edited_record, key, value)

        db.commit()

        db.refresh(products_edited_record)

        products_edited_record = (
            products_edited_record.to_dict()
            if hasattr(products_edited_record, "to_dict")
            else vars(products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_edited_record": products_edited_record},
    }
    return res


async def delete_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        products_deleted = record_to_delete.to_dict()
    else:
        products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_deleted": products_deleted},
    }
    return res


async def get_number_series_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NumberSeries)
    query = query.filter(and_(models.NumberSeries.id == id))

    number_series_one = query.first()

    number_series_one = (
        (
            number_series_one.to_dict()
            if hasattr(number_series_one, "to_dict")
            else vars(number_series_one)
        )
        if number_series_one
        else number_series_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"number_series_one": number_series_one},
    }
    return res


async def post_number_series(
    request: Request,
    db: Session,
    raw_data: schemas.PostNumberSeries,
):
    branch_id: Union[int, float] = raw_data.branch_id
    document_type: str = raw_data.document_type
    prefix: str = raw_data.prefix
    current_number: Union[int, float] = raw_data.current_number
    year: Union[int, float] = raw_data.year

    record_to_be_added = {
        "year": year,
        "prefix": prefix,
        "branch_id": branch_id,
        "document_type": document_type,
        "current_number": current_number,
    }
    new_number_series = models.NumberSeries(**record_to_be_added)
    db.add(new_number_series)
    db.commit()
    db.refresh(new_number_series)
    number_series_inserted_record = new_number_series.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"number_series_inserted_record": number_series_inserted_record},
    }
    return res


async def put_number_series_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNumberSeriesId,
):
    id: str = raw_data.id
    branch_id: Union[int, float] = raw_data.branch_id
    document_type: str = raw_data.document_type
    prefix: str = raw_data.prefix
    current_number: Union[int, float] = raw_data.current_number
    year: Union[int, float] = raw_data.year

    query = db.query(models.NumberSeries)
    query = query.filter(and_(models.NumberSeries.id == id))
    number_series_edited_record = query.first()

    if number_series_edited_record:
        for key, value in {
            "id": id,
            "year": year,
            "prefix": prefix,
            "branch_id": branch_id,
            "document_type": document_type,
            "current_number": current_number,
        }.items():
            setattr(number_series_edited_record, key, value)

        db.commit()

        db.refresh(number_series_edited_record)

        number_series_edited_record = (
            number_series_edited_record.to_dict()
            if hasattr(number_series_edited_record, "to_dict")
            else vars(number_series_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"number_series_edited_record": number_series_edited_record},
    }
    return res


async def delete_number_series_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NumberSeries)
    query = query.filter(and_(models.NumberSeries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        number_series_deleted = record_to_delete.to_dict()
    else:
        number_series_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"number_series_deleted": number_series_deleted},
    }
    return res


async def post_stock_transfer_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostStockTransferItems,
):
    transfer_id: Union[int, float] = raw_data.transfer_id
    product_id: Union[int, float] = raw_data.product_id
    batch_id: Union[int, float] = raw_data.batch_id
    quantity: Union[int, float] = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "batch_id": batch_id,
        "quantity": quantity,
        "product_id": product_id,
        "transfer_id": transfer_id,
        "created_at_dt": created_at_dt,
    }
    new_stock_transfer_items = models.StockTransferItems(**record_to_be_added)
    db.add(new_stock_transfer_items)
    db.commit()
    db.refresh(new_stock_transfer_items)
    stock_transfer_items_inserted_record = new_stock_transfer_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "stock_transfer_items_inserted_record": stock_transfer_items_inserted_record
        },
    }
    return res


async def put_stock_transfer_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStockTransferItemsId,
):
    id: str = raw_data.id
    transfer_id: Union[int, float] = raw_data.transfer_id
    product_id: Union[int, float] = raw_data.product_id
    batch_id: Union[int, float] = raw_data.batch_id
    quantity: Union[int, float] = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StockTransferItems)
    query = query.filter(and_(models.StockTransferItems.id == id))
    stock_transfer_items_edited_record = query.first()

    if stock_transfer_items_edited_record:
        for key, value in {
            "id": id,
            "batch_id": batch_id,
            "quantity": quantity,
            "product_id": product_id,
            "transfer_id": transfer_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(stock_transfer_items_edited_record, key, value)

        db.commit()

        db.refresh(stock_transfer_items_edited_record)

        stock_transfer_items_edited_record = (
            stock_transfer_items_edited_record.to_dict()
            if hasattr(stock_transfer_items_edited_record, "to_dict")
            else vars(stock_transfer_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "stock_transfer_items_edited_record": stock_transfer_items_edited_record
        },
    }
    return res


async def delete_stock_transfer_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockTransferItems)
    query = query.filter(and_(models.StockTransferItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stock_transfer_items_deleted = record_to_delete.to_dict()
    else:
        stock_transfer_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transfer_items_deleted": stock_transfer_items_deleted},
    }
    return res


async def post_invoice_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostInvoiceItems,
):
    invoice_id: Union[int, float] = raw_data.invoice_id
    product_id: Union[int, float] = raw_data.product_id
    batch_id: Union[int, float] = raw_data.batch_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    discount: float = raw_data.discount
    gst_amount: float = raw_data.gst_amount
    total_price: float = raw_data.total_price
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "batch_id": batch_id,
        "discount": discount,
        "quantity": quantity,
        "gst_amount": gst_amount,
        "invoice_id": invoice_id,
        "product_id": product_id,
        "unit_price": unit_price,
        "total_price": total_price,
        "created_at_dt": created_at_dt,
    }
    new_invoice_items = models.InvoiceItems(**record_to_be_added)
    db.add(new_invoice_items)
    db.commit()
    db.refresh(new_invoice_items)
    invoice_items_inserted_record = new_invoice_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_items_inserted_record": invoice_items_inserted_record},
    }
    return res


async def put_invoice_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInvoiceItemsId,
):
    id: str = raw_data.id
    invoice_id: Union[int, float] = raw_data.invoice_id
    product_id: Union[int, float] = raw_data.product_id
    batch_id: Union[int, float] = raw_data.batch_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    discount: float = raw_data.discount
    gst_amount: float = raw_data.gst_amount
    total_price: float = raw_data.total_price
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.InvoiceItems)
    query = query.filter(and_(models.InvoiceItems.id == id))
    invoice_items_edited_record = query.first()

    if invoice_items_edited_record:
        for key, value in {
            "id": id,
            "batch_id": batch_id,
            "discount": discount,
            "quantity": quantity,
            "gst_amount": gst_amount,
            "invoice_id": invoice_id,
            "product_id": product_id,
            "unit_price": unit_price,
            "total_price": total_price,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(invoice_items_edited_record, key, value)

        db.commit()

        db.refresh(invoice_items_edited_record)

        invoice_items_edited_record = (
            invoice_items_edited_record.to_dict()
            if hasattr(invoice_items_edited_record, "to_dict")
            else vars(invoice_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_items_edited_record": invoice_items_edited_record},
    }
    return res


async def delete_invoice_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InvoiceItems)
    query = query.filter(and_(models.InvoiceItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        invoice_items_deleted = record_to_delete.to_dict()
    else:
        invoice_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_items_deleted": invoice_items_deleted},
    }
    return res


async def post_company_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostCompanySettings,
):
    company_name: str = raw_data.company_name
    owner_name: str = raw_data.owner_name
    drap_license_no: str = raw_data.drap_license_no
    ntn: str = raw_data.ntn
    strn: str = raw_data.strn
    address: str = raw_data.address
    logo_path: str = raw_data.logo_path
    stamp_path: str = raw_data.stamp_path
    signature_path: str = raw_data.signature_path
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "ntn": ntn,
        "strn": strn,
        "address": address,
        "logo_path": logo_path,
        "owner_name": owner_name,
        "stamp_path": stamp_path,
        "company_name": company_name,
        "created_at_dt": created_at_dt,
        "signature_path": signature_path,
        "drap_license_no": drap_license_no,
    }
    new_company_settings = models.CompanySettings(**record_to_be_added)
    db.add(new_company_settings)
    db.commit()
    db.refresh(new_company_settings)
    company_settings_inserted_record = new_company_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_settings_inserted_record": company_settings_inserted_record},
    }
    return res


async def put_company_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCompanySettingsId,
):
    id: str = raw_data.id
    company_name: str = raw_data.company_name
    owner_name: str = raw_data.owner_name
    drap_license_no: str = raw_data.drap_license_no
    ntn: str = raw_data.ntn
    strn: str = raw_data.strn
    address: str = raw_data.address
    logo_path: str = raw_data.logo_path
    stamp_path: str = raw_data.stamp_path
    signature_path: str = raw_data.signature_path
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CompanySettings)
    query = query.filter(and_(models.CompanySettings.id == id))
    company_settings_edited_record = query.first()

    if company_settings_edited_record:
        for key, value in {
            "id": id,
            "ntn": ntn,
            "strn": strn,
            "address": address,
            "logo_path": logo_path,
            "owner_name": owner_name,
            "stamp_path": stamp_path,
            "company_name": company_name,
            "created_at_dt": created_at_dt,
            "signature_path": signature_path,
            "drap_license_no": drap_license_no,
        }.items():
            setattr(company_settings_edited_record, key, value)

        db.commit()

        db.refresh(company_settings_edited_record)

        company_settings_edited_record = (
            company_settings_edited_record.to_dict()
            if hasattr(company_settings_edited_record, "to_dict")
            else vars(company_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_settings_edited_record": company_settings_edited_record},
    }
    return res


async def delete_company_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanySettings)
    query = query.filter(and_(models.CompanySettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        company_settings_deleted = record_to_delete.to_dict()
    else:
        company_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_settings_deleted": company_settings_deleted},
    }
    return res


async def post_grn_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostGrnItems,
):
    grn_id: Union[int, float] = raw_data.grn_id
    product_id: Union[int, float] = raw_data.product_id
    batch_no: str = raw_data.batch_no
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    cost_price: float = raw_data.cost_price
    mrp: float = raw_data.mrp
    quantity: Union[int, float] = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "mrp": mrp,
        "grn_id": grn_id,
        "batch_no": batch_no,
        "quantity": quantity,
        "cost_price": cost_price,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
        "expiry_date_dt": expiry_date_dt,
    }
    new_grn_items = models.GrnItems(**record_to_be_added)
    db.add(new_grn_items)
    db.commit()
    db.refresh(new_grn_items)
    grn_items_inserted_record = new_grn_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_items_inserted_record": grn_items_inserted_record},
    }
    return res


async def put_grn_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGrnItemsId,
):
    id: str = raw_data.id
    grn_id: Union[int, float] = raw_data.grn_id
    product_id: Union[int, float] = raw_data.product_id
    batch_no: str = raw_data.batch_no
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    cost_price: float = raw_data.cost_price
    mrp: float = raw_data.mrp
    quantity: Union[int, float] = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GrnItems)
    query = query.filter(and_(models.GrnItems.id == id))
    grn_items_edited_record = query.first()

    if grn_items_edited_record:
        for key, value in {
            "id": id,
            "mrp": mrp,
            "grn_id": grn_id,
            "batch_no": batch_no,
            "quantity": quantity,
            "cost_price": cost_price,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
            "expiry_date_dt": expiry_date_dt,
        }.items():
            setattr(grn_items_edited_record, key, value)

        db.commit()

        db.refresh(grn_items_edited_record)

        grn_items_edited_record = (
            grn_items_edited_record.to_dict()
            if hasattr(grn_items_edited_record, "to_dict")
            else vars(grn_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_items_edited_record": grn_items_edited_record},
    }
    return res


async def delete_grn_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GrnItems)
    query = query.filter(and_(models.GrnItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        grn_items_deleted = record_to_delete.to_dict()
    else:
        grn_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"grn_items_deleted": grn_items_deleted},
    }
    return res


async def delete_product_batches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductBatches)
    query = query.filter(and_(models.ProductBatches.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_batches_deleted = record_to_delete.to_dict()
    else:
        product_batches_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_batches_deleted": product_batches_deleted},
    }
    return res


async def get_warehouses(
    request: Request,
    db: Session,
):

    query = db.query(models.Warehouses)

    warehouses_all = query.all()
    warehouses_all = (
        [new_data.to_dict() for new_data in warehouses_all]
        if warehouses_all
        else warehouses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"warehouses_all": warehouses_all},
    }
    return res


async def get_warehouses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Warehouses)
    query = query.filter(and_(models.Warehouses.id == id))

    warehouses_one = query.first()

    warehouses_one = (
        (
            warehouses_one.to_dict()
            if hasattr(warehouses_one, "to_dict")
            else vars(warehouses_one)
        )
        if warehouses_one
        else warehouses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"warehouses_one": warehouses_one},
    }
    return res


async def post_warehouses(
    request: Request,
    db: Session,
    raw_data: schemas.PostWarehouses,
):
    branch_id: Union[int, float] = raw_data.branch_id
    warehouse_name: str = raw_data.warehouse_name
    warehouse_code: str = raw_data.warehouse_code
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "branch_id": branch_id,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "warehouse_code": warehouse_code,
        "warehouse_name": warehouse_name,
    }
    new_warehouses = models.Warehouses(**record_to_be_added)
    db.add(new_warehouses)
    db.commit()
    db.refresh(new_warehouses)
    warehouses_inserted_record = new_warehouses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"warehouses_inserted_record": warehouses_inserted_record},
    }
    return res


async def put_warehouses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWarehousesId,
):
    id: str = raw_data.id
    branch_id: Union[int, float] = raw_data.branch_id
    warehouse_name: str = raw_data.warehouse_name
    warehouse_code: str = raw_data.warehouse_code
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Warehouses)
    query = query.filter(and_(models.Warehouses.id == id))
    warehouses_edited_record = query.first()

    if warehouses_edited_record:
        for key, value in {
            "id": id,
            "branch_id": branch_id,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "warehouse_code": warehouse_code,
            "warehouse_name": warehouse_name,
        }.items():
            setattr(warehouses_edited_record, key, value)

        db.commit()

        db.refresh(warehouses_edited_record)

        warehouses_edited_record = (
            warehouses_edited_record.to_dict()
            if hasattr(warehouses_edited_record, "to_dict")
            else vars(warehouses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"warehouses_edited_record": warehouses_edited_record},
    }
    return res


async def delete_warehouses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Warehouses)
    query = query.filter(and_(models.Warehouses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        warehouses_deleted = record_to_delete.to_dict()
    else:
        warehouses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"warehouses_deleted": warehouses_deleted},
    }
    return res

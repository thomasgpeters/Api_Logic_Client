# Copyright (c) 2026 Imagery Business Systems, LLC.
# SPDX-License-Identifier: MIT
"""App Builder for FutureBasic: one Save, one transaction (Professional edition).

Installed into an API Logic Server project's api/api_discovery/ folder (als-extensions/install.sh); ALS loads every file
there at start (api/api_discovery/auto_discovery.py calls add_service), so the project's own files are not edited.

A page designed in App Builder can show several entities at once: an Order with its OrderDetail lines, for example, the
lines editable in a grid. Its Save sends the header and every changed, new or deleted row here, in one request, and they
are written in one SQLAlchemy session with one commit. LogicBank runs in that commit (the order's total over all its
lines, the customer's balance, the credit limit), on the batch as a whole - one flush, as for a nested insert; commit
constraints (Rule.commit_constraint) after it - and a rule that refuses rolls back all of it.

The endpoint knows no page and no entity. Each operation names its entity by its JSON:API resource name:

    POST /api/imagery/save-all
    { "operations": [
        { "entity": "Order",       "op": "upsert", "key": {"Id": 10248}, "attributes": {"ShipName": "..."},
          "checksum": "<the S_CheckSum the app read>" },
        { "entity": "OrderDetail", "op": "upsert", "key": null,
          "attributes": {"OrderId": {"ref": 0, "attribute": "Id"}, "ProductId": 11, "Quantity": 3} },
        { "entity": "OrderDetail", "op": "delete", "key": {"Id": 77} } ] }

    upsert  key null: insert. A key: update the record with that key, or insert it with that key when there is none.
    delete  the record with that key (none: refused - another user deleted it first).
    ref     {"ref": n, "attribute": "Id"} is that attribute of the record operation n wrote: a new order's key, made
            by the database, for its new lines (set through the model's relationship, so the key is filled in at the
            flush). n must be an earlier operation.

    200  { "results": [ { "entity", "op", "key": {...}, "attributes": {...}, "S_CheckSum": ... }, ... ] }
         per operation, after the commit: the record as the rules left it (a delete: its key only)
    4xx  { "message": "<what the user reads>", "operation": n }   nothing was saved. n: the operation refused while the
         batch was built; null for a rule's refusal at the flush (the message is the rule's)

Security: with security on, the request carries the sign-in token (verified here, as ALS's own endpoints do); the grants
are checked in LogicBank's row events (security/system/authorization.py Grant.process_updates, called from
logic/logic_discovery/system/all_classes_stamping.py) for every row written here, as for a JSON:API request.
Optimistic locking: an update's "checksum" is the S_CheckSum the app read; it is set on the row before the flush, and
ALS's own check (api/system/opt_locking/opt_locking.py opt_lock_patch) refuses a row another user saved since.

The core, save_all(), needs only SQLAlchemy: tools/check_save_all.py runs it against LogicBank's rules without a server.
"""
import datetime
import decimal
import logging

from sqlalchemy import inspect
from sqlalchemy.sql import sqltypes

log = logging.getLogger(__name__)

ROUTE = "/api/imagery/save-all"


class SaveAllRefused(Exception):
    """An operation that cannot be done: the batch is rolled back and the app reads the message."""

    def __init__(self, message, operation=None, status=400):
        super().__init__(message)
        self.message = message
        self.operation = operation
        self.status = status


def _key_names(cls):
    return [c.key for c in inspect(cls).primary_key]


def _column(cls, name):
    mapper = inspect(cls)
    if name in mapper.columns:
        return mapper.columns[name]
    for prop in mapper.column_attrs:                     # an attribute named apart from its column
        if prop.key == name:
            return prop.columns[0]
    return None


def _value(column, value):
    """A JSON value as the column's Python type (SAFRS does this for JSON:API requests)."""
    if value is None or column is None:
        return value
    kind = column.type
    try:
        if isinstance(kind, sqltypes.DateTime):
            return value if isinstance(value, datetime.datetime) else datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if isinstance(kind, sqltypes.Date):
            return value if isinstance(value, datetime.date) else datetime.date.fromisoformat(str(value)[:10])
        if isinstance(kind, sqltypes.Time):
            return value if isinstance(value, datetime.time) else datetime.time.fromisoformat(str(value))
        if isinstance(kind, sqltypes.Boolean):
            return value if isinstance(value, bool) else str(value).lower() in ("1", "true", "yes")
        if isinstance(kind, sqltypes.Integer):
            return value if isinstance(value, int) else int(str(value).strip())
        if isinstance(kind, sqltypes.Numeric) and not isinstance(kind, sqltypes.Float):
            return value if isinstance(value, decimal.Decimal) else decimal.Decimal(str(value).strip())
        if isinstance(kind, sqltypes.Float):
            return float(value)
    except (ValueError, ArithmeticError):
        raise SaveAllRefused(f"{column.name}: {value!r} is not a {kind}")
    return value


def _plain(value):
    """A column value as JSON."""
    if isinstance(value, (datetime.datetime, datetime.date, datetime.time)):
        return value.isoformat()
    if isinstance(value, decimal.Decimal):
        return float(value)
    return value


def _record(obj):
    mapper = inspect(obj).mapper
    return {prop.key: _plain(getattr(obj, prop.key)) for prop in mapper.column_attrs}


def _key_of(obj):
    return {name: _plain(getattr(obj, name)) for name in _key_names(type(obj))}


def _reference(value, written, n):
    """{"ref": k, "attribute": a}: (the record operation k wrote, a) - a new record's key is made at the flush"""
    k = value.get("ref")
    if not isinstance(k, int) or k < 0 or k >= n or written[k] is None:
        raise SaveAllRefused(f"operation {n} refers to operation {k}, which is not an earlier record")
    target = written[k]
    attribute = value.get("attribute") or (_key_names(type(target)) + [None])[0]
    if attribute is None or not hasattr(target, attribute):
        raise SaveAllRefused(f"operation {n} refers to {attribute!r}, which operation {k}'s record does not have")
    return target, attribute


def _relationship_for(cls, name, target_cls):
    """the many-to-one relationship of cls whose foreign key is the attribute name, to target_cls (Order.OrderDetail's
    OrderId -> OrderDetail.Order): setting it lets SQLAlchemy fill in the new parent's key at the flush"""
    column = _column(cls, name)
    for rel in inspect(cls).relationships:
        if rel.direction.name == "MANYTOONE" and rel.mapper.class_ is target_cls and column in rel.local_columns:
            return rel.key
    return None


def _set(session, obj, cls, name, value, written, n, entity):
    if _column(cls, name) is None:
        raise SaveAllRefused(f"{entity} has no attribute {name!r}", n)
    if isinstance(value, dict) and "ref" in value:
        target, attribute = _reference(value, written, n)
        if getattr(target, attribute) is None:                   # a new record's key: not made yet
            relationship = _relationship_for(cls, name, type(target))
            if relationship is not None:
                setattr(obj, relationship, target)               # one flush for the batch: the key is filled in then
                return
            session.flush()                                      # no relationship to say it: the key made now
        value = getattr(target, attribute)
    setattr(obj, name, _value(_column(cls, name), value))


def _get(session, cls, key, n, entity):
    names = _key_names(cls)
    if not isinstance(key, dict) or any(name not in key for name in names):
        raise SaveAllRefused(f"operation {n}: {entity}'s key is {names}")
    return session.get(cls, tuple(_value(_column(cls, name), key[name]) for name in names))


def save_all(session, resolve_class, operations):
    """Every operation, in order, into the session, then one flush: LogicBank sees the batch as a whole, as it sees a
    nested JSON:API insert (a rule such as "an order that is Ready has lines" holds for the order and its new lines
    together). The caller commits, or rolls back on SaveAllRefused or any other exception. A refusal found while the
    batch is built names its operation; one from a rule at the flush has the rule's message (LogicBank's
    ConstraintException carries no row), and operation None. Returns the records written, one per operation (None
    for a delete)."""
    if not isinstance(operations, list) or not operations:
        raise SaveAllRefused("no operations")
    written = []
    with session.no_autoflush:                                   # nothing reaches the rules until the batch is built
        for n, operation in enumerate(operations):
            if not isinstance(operation, dict):
                raise SaveAllRefused(f"operation {n} is not an object", n)
            entity = operation.get("entity")
            cls = resolve_class(entity)
            if cls is None:
                raise SaveAllRefused(f"no resource {entity!r}", n)
            op = operation.get("op", "upsert")
            key = operation.get("key")
            try:
                if op == "delete":
                    obj = _get(session, cls, key, n, entity)
                    if obj is None:
                        raise SaveAllRefused(f"this {entity} was deleted by another user", n, 409)
                    session.delete(obj)
                    written.append(None)
                    continue
                if op != "upsert":
                    raise SaveAllRefused(f"operation {n}: op {op!r} (upsert or delete)", n)
                attributes = operation.get("attributes") or {}
                if not isinstance(attributes, dict):
                    raise SaveAllRefused(f"operation {n}: attributes is not an object", n)
                obj = _get(session, cls, key, n, entity) if key else None
                if obj is None:
                    obj = cls()
                    for name, value in (key or {}).items():      # an upsert whose key is not there: inserted with it
                        setattr(obj, name, _value(_column(cls, name), value))
                    session.add(obj)
                elif operation.get("checksum") is not None and hasattr(cls, "S_CheckSum"):
                    obj.S_CheckSum = operation["checksum"]       # ALS's opt_lock_patch compares it with the row on disk
                for name, value in attributes.items():
                    if name != "S_CheckSum":
                        _set(session, obj, cls, name, value, written, n, entity)
                written.append(obj)
            except SaveAllRefused as refused:
                if refused.operation is None:
                    refused.operation = n
                raise
    _refusing(session.flush)                                     # LogicBank runs here, on the whole batch
    return written


def _refusing(step):
    """a flush or the commit: a rule's refusal (ConstraintException), a grant's, a database error -> SaveAllRefused"""
    try:
        step()
    except SaveAllRefused:
        raise
    except Exception as error:
        message = getattr(error, "message", None) or str(getattr(error, "orig", None) or error)
        status = getattr(error, "status_code", None) or 400
        raise SaveAllRefused(str(message), None, int(status)) from error


def commit(session):
    """the commit: LogicBank's commit constraints run here (Rule.commit_constraint: after the whole batch, e.g. an order
    made Ready has lines - ALS's sample)"""
    _refusing(session.commit)


def results(operations, written):
    out = []
    for operation, obj in zip(operations, written):
        if obj is None:
            out.append({"entity": operation.get("entity"), "op": "delete", "key": operation.get("key")})
        else:
            out.append({"entity": operation.get("entity"), "op": "upsert", "key": _key_of(obj), "attributes": _record(obj),
                        "S_CheckSum": getattr(obj, "S_CheckSum", None) if hasattr(type(obj), "S_CheckSum") else None})
    return out


def _resource_classes():
    """JSON:API resource name -> model class (SAFRS's _s_type, else the class name)."""
    from database import models
    found = {}
    for value in vars(models).values():
        if isinstance(value, type) and hasattr(value, "__table__"):
            found[getattr(value, "_s_type", None) or value.__name__] = value
            found.setdefault(value.__name__, value)
    return found


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    from flask import jsonify, request
    import safrs
    from config.config import Args

    classes = {}

    @app.route(ROUTE, methods=["POST"])
    def imagery_save_all():
        if Args.instance.security_enabled:                       # the sign-in token, as ALS's own endpoints require
            from flask_jwt_extended import verify_jwt_in_request
            verify_jwt_in_request()
        if not classes:
            classes.update(_resource_classes())
        body = request.get_json(silent=True) or {}
        operations = body.get("operations")
        session = safrs.DB.session
        try:
            written = save_all(session, classes.get, operations)
            commit(session)
            return jsonify({"results": results(operations, written)})
        except SaveAllRefused as refused:
            session.rollback()
            log.info(f"save-all refused at operation {refused.operation}: {refused.message}")
            return jsonify({"message": refused.message, "operation": refused.operation}), refused.status
        except Exception as error:
            session.rollback()
            log.exception("save-all failed")
            return jsonify({"message": str(error), "operation": None}), 500

    app.logger.info(f"..App Builder for FutureBasic: {ROUTE} (one Save, one transaction)")

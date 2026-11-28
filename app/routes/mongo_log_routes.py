from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from bson import ObjectId
from bson.errors import InvalidId
from app.config import Config
from app.schemas.mongo_log_schema import ActivityLogSchema
import datetime

mongo_bp = Blueprint('mongo_logs', __name__, url_prefix='/api/v1/logs')

client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000)
db = client[Config.MONGO_DB_NAME]
log_collection = db['activity_logs']

log_schema = ActivityLogSchema()


def _get_json_or_400():
    if not request.is_json:
        return None, (
            jsonify({
                "status": "fail",
                "code": 400,
                "message": "Header Content-Type wajib application/json"
            }),
            400,
        )

    raw_payload = request.get_json(silent=True)
    if raw_payload is None:
        return None, (
            jsonify({
                "status": "fail",
                "code": 400,
                "message": "Sintaksis JSON pada request body rusak atau kosong"
            }),
            400,
        )

    return raw_payload, None


def catat_audit_log(user_id, action, metadata=None):
    try:
        dokumen = {
            "user_id": user_id,
            "action": action,
            "metadata": metadata or {},
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
        log_collection.insert_one(dokumen)
    except PyMongoError:
        pass


@mongo_bp.route('', methods=['GET'])
def get_all_logs():
    try:
        logs = list(log_collection.find().sort("timestamp", -1).limit(20))
        for log in logs:
            log['_id'] = str(log['_id'])

        return jsonify({
            "status": "success",
            "total": len(logs),
            "data": logs
        }), 200
    except PyMongoError as e:
        return jsonify({
            "status": "error",
            "message": f"Gagal mengakses MongoDB: {str(e)}"
        }), 500


@mongo_bp.route('/<string:log_id>', methods=['GET'])
def get_log_by_id(log_id):
    try:
        log = log_collection.find_one({"_id": ObjectId(log_id)})
        if not log:
            return jsonify({
                "status": "fail",
                "code": 404,
                "message": "Dokumen log tidak ditemukan"
            }), 404

        log['_id'] = str(log['_id'])
        return jsonify({
            "status": "success",
            "data": log
        }), 200
    except InvalidId:
        return jsonify({
            "status": "fail",
            "code": 400,
            "message": "Format ObjectId tidak valid (harus 24 karakter hex)"
        }), 400


@mongo_bp.route('', methods=['POST'])
def create_log():
    raw_payload, err_resp = _get_json_or_400()
    if err_resp:
        return err_resp

    try:
        validated_data = log_schema.load(raw_payload)
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Validasi data log MongoDB gagal",
            "errors": err.messages
        }), 422

    log_document = {
        "user_id": validated_data["user_id"],
        "action": validated_data["action"],
        "metadata": validated_data.get("metadata", {}),
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }

    try:
        result = log_collection.insert_one(log_document)
        log_document['_id'] = str(result.inserted_id)

        return jsonify({
            "status": "success",
            "message": "Log aktivitas tersimpan",
            "data": log_document
        }), 201
    except PyMongoError as e:
        return jsonify({
            "status": "error",
            "message": f"Gagal menyimpan dokumen: {str(e)}"
        }), 500


@mongo_bp.route('/<string:log_id>', methods=['PUT'])
def update_log(log_id):
    raw_payload, err_resp = _get_json_or_400()
    if err_resp:
        return err_resp

    try:
        validated_data = log_schema.load(raw_payload, partial=True)
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Validasi pembaruan log MongoDB gagal",
            "errors": err.messages
        }), 422

    if not validated_data:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Minimal satu field valid ('action' atau 'metadata') harus dikirim."
        }), 422

    validated_data["updated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()

    try:
        res = log_collection.update_one(
            {"_id": ObjectId(log_id)},
            {"$set": validated_data}
        )
        if res.matched_count == 0:
            return jsonify({
                "status": "fail",
                "code": 404,
                "message": "Dokumen log tidak ditemukan"
            }), 404

        return jsonify({
            "status": "success",
            "message": "Dokumen log berhasil diperbarui"
        }), 200
    except InvalidId:
        return jsonify({
            "status": "fail",
            "code": 400,
            "message": "Format ObjectId tidak valid"
        }), 400


@mongo_bp.route('/<string:log_id>', methods=['DELETE'])
def delete_log(log_id):
    try:
        res = log_collection.delete_one({"_id": ObjectId(log_id)})
        if res.deleted_count == 0:
            return jsonify({
                "status": "fail",
                "code": 404,
                "message": "Dokumen log tidak ditemukan"
            }), 404

        return jsonify({
            "status": "success",
            "message": "Dokumen log berhasil dihapus"
        }), 200
    except InvalidId:
        return jsonify({
            "status": "fail",
            "code": 400,
            "message": "Format ObjectId tidak valid"
        }), 400
from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app.repositories.lahan_repo import PetaniRepository, LahanRepository, TanamanRepository
from app.services.lahan_service import PetaniService, LahanService, TanamanService
from app.schemas.lahan_schema import PetaniSchema, LahanSchema
from app.schemas.tanaman_schema import TanamanSchema
from app.utils.response_helper import success_response, error_response

lahan_bp = Blueprint('lahan_bp', __name__, url_prefix='/api/v1')

petani_repo = PetaniRepository()
lahan_repo = LahanRepository()
tanaman_repo = TanamanRepository()

petani_service = PetaniService(petani_repo)
lahan_service = LahanService(lahan_repo, petani_repo)
tanaman_service = TanamanService(tanaman_repo, lahan_repo)

petani_schema = PetaniSchema()
lahan_schema = LahanSchema()
tanaman_schema = TanamanSchema()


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


# ==================== ENDPOINT PETANI ====================

@lahan_bp.route('/petani', methods=['GET'])
def get_all_petani():
    data, code = petani_service.fetch_all()
    return success_response(data=data, status_code=code)


@lahan_bp.route('/petani/<int:id>', methods=['GET'])
def get_petani_by_id(id):
    res, code = petani_service.get_details(id)
    if code != 200:
        return error_response(res["error"], code)
    return success_response(data=res["data"], status_code=code)


@lahan_bp.route('/petani', methods=['POST'])
def create_petani():
    raw_payload, err_resp = _get_json_or_400()
    if err_resp:
        return err_resp

    try:
        validated_data = petani_schema.load(raw_payload)
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Validasi data input petani gagal",
            "errors": err.messages
        }), 422

    res, code = petani_service.add_new_petani(validated_data)
    if code != 201:
        return error_response(res["error"], code)
    return success_response(data=res["data"], message="Data Petani berhasil ditambahkan", status_code=code)


@lahan_bp.route('/petani/<int:id>', methods=['PUT'])
def update_petani(id):
    raw_payload, err_resp = _get_json_or_400()
    if err_resp:
        return err_resp

    try:
        validated_data = petani_schema.load(raw_payload, partial=True)
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Validasi data pembaruan petani gagal",
            "errors": err.messages
        }), 422

    if not validated_data:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Minimal satu field valid wajib dikirim untuk pembaruan."
        }), 422

    res, code = petani_service.update_petani(id, validated_data)
    if code != 200:
        return error_response(res["error"], code)
    return success_response(data=res["data"], message="Data Petani berhasil diperbarui", status_code=code)


@lahan_bp.route('/petani/<int:id>', methods=['DELETE'])
def delete_petani(id):
    res, code = petani_service.delete_petani(id)
    if code != 200:
        return error_response(res["error"], code)
    return success_response(message=res["message"], status_code=code)


# ==================== ENDPOINT LAHAN ====================

@lahan_bp.route('/lahan', methods=['GET'])
def get_all_lahan():
    data, code = lahan_service.fetch_all()
    return success_response(data=data, status_code=code)


@lahan_bp.route('/lahan/<int:id>', methods=['GET'])
def get_lahan_by_id(id):
    res, code = lahan_service.get_details(id)
    if code != 200:
        return error_response(res["error"], code)
    return success_response(data=res["data"], status_code=code)


@lahan_bp.route('/lahan', methods=['POST'])
def create_lahan():
    raw_payload, err_resp = _get_json_or_400()
    if err_resp:
        return err_resp

    try:
        validated_data = lahan_schema.load(raw_payload)
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Validasi data input lahan gagal",
            "errors": err.messages
        }), 422

    res, code = lahan_service.add_new_lahan(validated_data)
    if code != 201:
        return error_response(res["error"], code)
    return success_response(data=res["data"], message="Data Lahan berhasil ditambahkan", status_code=code)


@lahan_bp.route('/lahan/<int:id>', methods=['PUT'])
def update_lahan(id):
    raw_payload, err_resp = _get_json_or_400()
    if err_resp:
        return err_resp

    try:
        validated_data = lahan_schema.load(raw_payload, partial=True)
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Validasi data pembaruan lahan gagal",
            "errors": err.messages
        }), 422

    if not validated_data:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Minimal satu field valid wajib dikirim untuk pembaruan."
        }), 422

    res, code = lahan_service.update_lahan(id, validated_data)
    if code != 200:
        return error_response(res["error"], code)
    return success_response(data=res["data"], message="Data Lahan berhasil diperbarui", status_code=code)


@lahan_bp.route('/lahan/<int:id>', methods=['DELETE'])
def delete_lahan(id):
    res, code = lahan_service.delete_lahan(id)
    if code != 200:
        return error_response(res["error"], code)
    return success_response(message=res["message"], status_code=code)


# ==================== ENDPOINT TANAMAN ====================

@lahan_bp.route('/tanaman', methods=['GET'])
def get_all_tanaman():
    data, code = tanaman_service.fetch_all()
    return success_response(data=data, status_code=code)


@lahan_bp.route('/tanaman/<int:id>', methods=['GET'])
def get_tanaman_by_id(id):
    res, code = tanaman_service.get_details(id)
    if code != 200:
        return error_response(res["error"], code)
    return success_response(data=res["data"], status_code=code)


@lahan_bp.route('/tanaman', methods=['POST'])
def create_tanaman():
    raw_payload, err_resp = _get_json_or_400()
    if err_resp:
        return err_resp

    try:
        validated_data = tanaman_schema.load(raw_payload)
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Validasi data input tanaman gagal",
            "errors": err.messages
        }), 422

    res, code = tanaman_service.add_new_tanaman(validated_data)
    if code != 201:
        return error_response(res["error"], code)
    return success_response(data=res["data"], message="Data Tanaman berhasil ditambahkan", status_code=code)


@lahan_bp.route('/tanaman/<int:id>', methods=['PUT'])
def update_tanaman(id):
    raw_payload, err_resp = _get_json_or_400()
    if err_resp:
        return err_resp

    try:
        validated_data = tanaman_schema.load(raw_payload, partial=True)
    except ValidationError as err:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Validasi data pembaruan tanaman gagal",
            "errors": err.messages
        }), 422

    if not validated_data:
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Minimal satu field valid wajib dikirim untuk pembaruan."
        }), 422

    res, code = tanaman_service.update_tanaman(id, validated_data)
    if code != 200:
        return error_response(res["error"], code)
    return success_response(data=res["data"], message="Data Tanaman berhasil diperbarui", status_code=code)


@lahan_bp.route('/tanaman/<int:id>', methods=['DELETE'])
def delete_tanaman(id):
    res, code = tanaman_service.delete_tanaman(id)
    if code != 200:
        return error_response(res["error"], code)
    return success_response(message=res["message"], status_code=code)


# ==================== ENDPOINT SIMULASI ERROR 500 ====================

@lahan_bp.route('/trigger-500-demo', methods=['GET'])
def trigger_server_error_demo():
    hasil = 100 / 0
    return jsonify({"hasil": hasil}), 200
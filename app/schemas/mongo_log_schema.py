from marshmallow import Schema, fields, validate, validates, ValidationError, EXCLUDE


class ActivityLogSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    user_id = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=50, error="user_id harus antara 2 hingga 50 karakter."),
        error_messages={"required": "Field user_id wajib diisi.", "invalid": "Field user_id harus berupa string."}
    )
    action = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=100, error="action harus antara 3 hingga 100 karakter."),
        error_messages={"required": "Field action wajib diisi.", "invalid": "Field action harus berupa string."}
    )
    metadata = fields.Dict(
        required=False,
        load_default=dict,
        error_messages={"invalid": "Field metadata harus berupa objek JSON (dictionary)."}
    )

    @validates("action")
    def validate_action_value(self, value, **kwargs):
        forbidden_actions = {"test", "dummy", "drop_database", "delete_all"}
        if value.strip().lower() in forbidden_actions:
            raise ValidationError(f"Aksi '{value}' tidak diizinkan oleh kebijakan sistem.")
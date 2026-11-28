from marshmallow import Schema, fields, validate, validates, ValidationError, EXCLUDE


class TanamanSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    id = fields.Int(dump_only=True)
    lahan_id = fields.Int(
        required=True,
        validate=validate.Range(min=1, error="ID Lahan harus berupa bilangan bulat positif."),
        error_messages={"required": "Field lahan_id wajib diisi.", "invalid": "lahan_id harus berupa angka."},
    )
    nama_tanaman = fields.Str(
        required=True,
        validate=[
            validate.Length(min=3, max=100, error="Nama tanaman harus antara 3 hingga 100 karakter."),
            validate.Regexp(
                r"^[a-zA-Z0-9\s\(\)\-]+$",
                error="Nama tanaman hanya boleh berisi huruf, angka, spasi, tanda hubung, atau kurung.",
            ),
        ],
        error_messages={"required": "Field nama_tanaman wajib diisi."},
    )
    jenis = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=50, error="Jenis tanaman harus antara 3 hingga 50 karakter."),
        error_messages={"required": "Field jenis wajib diisi."},
    )
    jumlah_pohon = fields.Int(
        required=True,
        validate=validate.Range(min=1, max=1000000, error="Jumlah pohon minimal 1 dan maksimal 1.000.000."),
        error_messages={"required": "Field jumlah_pohon wajib diisi.", "invalid": "jumlah_pohon harus berupa angka."},
    )

    @validates("nama_tanaman")
    def validate_forbidden_plant_name(self, value, **kwargs):
        forbidden_keywords = {"test", "dummy", "undefined", "null", "admin"}
        if value.strip().lower() in forbidden_keywords:
            raise ValidationError(f"Nama tanaman '{value}' tidak diperbolehkan sebagai data produksi.")
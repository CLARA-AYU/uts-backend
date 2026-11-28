from marshmallow import Schema, fields, validate, validates, ValidationError, EXCLUDE


class PetaniSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    id = fields.Int(dump_only=True)
    nama = fields.Str(
        required=True,
        validate=[
            validate.Length(min=3, max=100, error="Nama petani harus antara 3 hingga 100 karakter."),
            validate.Regexp(r"^[a-zA-Z\s\.\']+$", error="Nama petani hanya boleh berisi huruf, spasi, titik, atau petik.")
        ],
        error_messages={"required": "Field nama wajib diisi.", "invalid": "Field nama harus berupa teks."}
    )
    no_hp = fields.Str(
        required=True,
        validate=validate.Regexp(
            r"^(08|\+62|62)[0-9]{8,13}$",
            error="Format nomor HP tidak valid (gunakan awalan 08, 62, atau +62 dengan 10-15 digit)."
        ),
        error_messages={"required": "Field no_hp wajib diisi.", "invalid": "Field no_hp harus berupa string angka."}
    )
    alamat = fields.Str(
        required=False,
        allow_none=True,
        validate=validate.Length(max=255, error="Alamat maksimal 255 karakter."),
        error_messages={"invalid": "Field alamat harus berupa teks."}
    )

    @validates("nama")
    def validate_reserved_nama(self, value, **kwargs):
        forbidden = {"admin", "root", "test", "dummy", "superuser"}
        if value.strip().lower() in forbidden:
            raise ValidationError(f"Nama petani '{value}' merupakan kata terlarang/dummy.")


class LahanSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    id = fields.Int(dump_only=True)
    petani_id = fields.Int(
        required=True,
        validate=validate.Range(min=1, error="ID Petani harus berupa bilangan bulat positif."),
        error_messages={"required": "Field petani_id wajib diisi.", "invalid": "petani_id harus berupa angka."}
    )
    lokasi = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=150, error="Lokasi lahan harus antara 3 hingga 150 karakter."),
        error_messages={"required": "Field lokasi wajib diisi.", "invalid": "Field lokasi harus berupa teks."}
    )
    luas_m2 = fields.Float(
        required=True,
        validate=validate.Range(min=1.0, max=10000000.0, error="Luas lahan minimal 1 m2 dan maksimal 10.000.000 m2."),
        error_messages={"required": "Field luas_m2 wajib diisi.", "invalid": "luas_m2 harus berupa angka/desimal."}
    )

    @validates("lokasi")
    def validate_lokasi_name(self, value, **kwargs):
        forbidden = {"test", "dummy", "unknown", "null", "undefined"}
        if value.strip().lower() in forbidden:
            raise ValidationError(f"Nama lokasi '{value}' tidak valid sebagai lokasi lahan.")
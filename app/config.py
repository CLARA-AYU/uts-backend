# import os

# class Config:
#     DB_USER = 'root'
#     DB_PASSWORD = ''
#     DB_HOST = 'localhost'
#     DB_PORT = '3306'
#     DB_NAME = 'db_lahan_tanaman'

#     SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
#     SQLALCHEMY_TRACK_MODIFICATIONS = False
#     SECRET_KEY = 'default_secret_key'

import os

class Config:
    # Konfigurasi RDBMS MySQL (Tetap dipertahankan untuk data master Petani, Lahan, Tanaman)
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:@localhost/db_lahan_tanaman'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Konfigurasi NoSQL MongoDB (Baru untuk Audit Trail / Log Aktivitas)
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
    MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'db_lahan_logs')
class Config:
    SECRET_KEY = "eventsync_secret_key_2026"

    SQLALCHEMY_DATABASE_URI = "sqlite:///eventsync.db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
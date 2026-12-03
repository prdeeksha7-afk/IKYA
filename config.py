import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'ikya-scholars-secure-key-2026-xyz')
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATABASE_PATH = os.path.join(BASE_DIR, 'ikya_scholars.db')
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}

    # SMS Provider Configuration
    # Options: 'mock' (local demo), 'fast2sms', 'twilio', 'msg91', 'textbelt'
    SMS_PROVIDER = os.environ.get('SMS_PROVIDER', 'mock')
    
    # Fast2SMS config (Indian SMS Gateway)
    FAST2SMS_API_KEY = os.environ.get('FAST2SMS_API_KEY', '')
    FAST2SMS_ROUTE = os.environ.get('FAST2SMS_ROUTE', 'q')  # 'otp' (DLT) or 'q' (Quick SMS)
    
    # Twilio config
    TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER', '')
    
    # MSG91 config
    MSG91_AUTH_KEY = os.environ.get('MSG91_AUTH_KEY', '')
    MSG91_SENDER_ID = os.environ.get('MSG91_SENDER_ID', 'IKYASCH')
    MSG91_TEMPLATE_ID = os.environ.get('MSG91_TEMPLATE_ID', '')

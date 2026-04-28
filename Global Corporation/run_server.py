from waitress import serve
from app import app

if __name__ == "__main__":
    print("Starting Global Corporation Production Server on port 5002...")
    print("Press Ctrl+C to stop.")
    serve(app, host='0.0.0.0', port=5002, threads=4)

import os

# Roboflow credentials — set via environment variables (never commit real keys).
# For convenience, you can also put them in a .env file (see .env.example).
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

ROBOFLOW_API_KEY = os.getenv("ROBOFLOW_API_KEY", "")
WORKSPACE = os.getenv("ROBOFLOW_WORKSPACE", "garbage-wbsv6")
PROJECT_NAME = os.getenv("ROBOFLOW_PROJECT", "plitter")
DATASET_VERSION = int(os.getenv("ROBOFLOW_VERSION", "4"))
DATASET_FORMAT = os.getenv("ROBOFLOW_FORMAT", "yolov8")

# Model settings
MODEL_TYPE = os.getenv("MODEL_TYPE", "yolov8n.pt")  # Use nano version for speed
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.25"))

# Paths
DATASET_DIR = "datasets"
INPUT_VIDEOS_DIR = "input_videos"
OUTPUT_DIR = "runs"
OUTPUT_NAME = "detects"

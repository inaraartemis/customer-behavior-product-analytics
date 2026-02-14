import os

# Paths
current_dir = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(current_dir)
DATA_PATH = os.path.join(ROOT_DIR, 'data', 'OnlineRetail.csv')
CLEANED_DATA_PATH = os.path.join(ROOT_DIR, 'data', 'cleaned_data.csv')
RFM_DATA_PATH = os.path.join(ROOT_DIR, 'data', 'rfm_data.csv')
DOCS_DIR = os.path.join(ROOT_DIR, 'docs')

# UI Config
APP_TITLE = "Customer & Product Analytics"
APP_ICON = "📊"
THEME_COLOR = "#2E86C1"

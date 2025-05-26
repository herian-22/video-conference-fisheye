from PyInstaller.utils.hooks import collect_data_files

# Include all files under mediapipe/modules recursively
datas = collect_data_files('mediapipe', includes=['modules/**/*'])

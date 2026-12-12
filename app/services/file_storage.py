import os
import uuid


def save_csv(file, upload_folder, user_id):
    base_dir=os.path.join(upload_folder,f"user_{user_id}")
    os.makedirs(base_dir,exist_ok=True)
    filename=f"{uuid.uuid4()}.csv"
    file_path=os.path.join(base_dir, filename)
    file.save(file_path)
    return file_path
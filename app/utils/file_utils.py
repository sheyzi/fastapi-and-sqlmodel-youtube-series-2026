import os
import uuid
from pathlib import Path
import time
from fastapi import UploadFile, HTTPException, status

from app.core.config import settings

async def validate_file(file: UploadFile) -> None:
    """
    Validates the uploaded file to ensure it is a supported document type.
    This is a placeholder function. In a real application, you would implement
    logic to check the file type, size, and potentially scan for viruses.
    """
    _, extension = os.path.splitext(file.filename.lower())

    if extension not in settings.allowed_file_types:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Unsupported file type: {extension}")
    
    if file.content_type not in settings.allowed_mime_types:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Unsupported MIME type: {file.content_type}")
    
    contents = await file.read()
    size_mb = len(contents) / (1024 * 1024) # Explanation: MB = bytes / (1024 * 1024) 1024 bytes in a KB, 1024 KB in a MB
    
    if size_mb > settings.max_upload_size:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"File size exceeds the maximum limit of {settings.max_upload_size} MB")
    
    await file.seek(0)  # Reset file pointer after reading


def generate_unique_filename(filename: str) -> str:
    """
    Generates a unique filename by appending a timestamp to the original filename.
    This is a simple implementation. In a real application, you might want to use
    a more robust method for generating unique filenames, such as UUIDs.
    """
    _, extension = os.path.splitext(filename)
    unique_filename = f"{uuid.uuid4()}{extension}"
    return unique_filename


async def save_file(file: UploadFile, destination_folder: str = "") -> str:
    """
    Saves the uploaded file to the specified destination and returns the file path.
    This is a placeholder function. In a real application, you would implement
    logic to save the file securely, potentially using a unique filename to avoid collisions.

    Args:
        file (UploadFile): The file to be saved.
        destination_folder (str): The folder where the file should be saved (relative to the upload directory).

    Returns:
        str: The path to the saved file.
    """
    project_root = Path(__file__).resolve().parents[2] # Go back ../../ to the project root
    upload_dir = project_root / settings.upload_directory

    safe_dest = destination_folder.strip().strip("/\\")  # This removes leading/trailing whitespace and slashes

    if safe_dest:
        upload_dir = upload_dir / safe_dest

    upload_dir.mkdir(parents=True, exist_ok=True)

    filename = generate_unique_filename(file.filename)
    file_path = upload_dir / filename
    
    with open(file_path, "wb") as buffer:
        contents = await file.read()
        buffer.write(contents)
    
    await file.seek(0)  # Reset file pointer after saving
    return file_path


def delete_file(file_path: str) -> None:
    """
    Deletes a file from the filesystem. This is a placeholder function. In a real application,
    you would implement logic to securely delete files, potentially with error handling.
    """
    try:
        os.remove(file_path)
    except FileNotFoundError:
        print(f"File not found: {file_path}")
    except Exception as e:
        print(f"Error deleting file {file_path}: {e}")
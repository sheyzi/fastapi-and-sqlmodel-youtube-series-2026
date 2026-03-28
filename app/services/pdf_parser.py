import PyPDF2

from app.models.document import StatusEnum
from app.repositories.document import document_repository
from app.core.db import async_session

def extract_text_from_pdf(file_path):
    with open(file_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += f"{page_text}\n"
        return text.strip()
    


async def process_pdf(document_id: int, file_path: str):
    async with async_session() as db:
        document = await document_repository.get_by_id(db, document_id)

        if not document:
            print(f"Document with ID {document_id} not found.")
            return
        

        document.status = StatusEnum.PENDING
        await document_repository.update(db, document.id, document)
        
        try:
            extracted_text = extract_text_from_pdf(file_path)
            document.extracted_text = extracted_text
            document.status = StatusEnum.PROCESSED
            await document_repository.update(db, document.id, document)
            print(f"Successfully processed document {document_id}")
        except Exception as e:
            print(f"Error processing document {document_id}: {e}")
            document.status = StatusEnum.FAILED
            await document_repository.update(db, document.id, document)
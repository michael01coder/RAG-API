import io

from fastapi import HTTPException, UploadFile, status
from pypdf import PdfReader


class DocumentParserService:
    @staticmethod
    async def parse_pdf(file: UploadFile) -> str:
        content_type = file.content_type
        filename = file.filename.lower()

        contents = await file.read()

        if content_type == "text/plain" or filename.endswith(".txt"):
            try:
                return contents.decode("utf-8")
            except UnicodeDecodeError:
                # Fallback encoding if utf-8 fails
                return contents.decode("latin-1")

        elif content_type == "application/pdf" or filename.endswith(".pdf"):
            try:
                pdf_stream = io.BytesIO(contents)
                reader = PdfReader(pdf_stream)
                extracted_text = []
                
                for page in reader.pages:
                    text = page.extract_text()
                    if text:
                        extracted_text.append(text)
                        
                return "\n\n".join(extracted_text)
            except Exception as e:  # noqa: BLE001
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Failed to parse PDF file: {str(e)}"  # noqa: RUF010
                )

        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type: {content_type}. Only .pdf and .txt files are allowed."
            )
class TextChunkerService:
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> list[str]:
        """
        Splits text into overlapping chunks of approximately `chunk_size` characters,
        with an overlap of `chunk_overlap` characters.
        """
        if not text:
            return []

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + chunk_size
            
            if end < text_length:
                break_window = int(chunk_size * 0.2)
                found_break = False
                for i in range(end, max(start + chunk_size - break_window, start), -1):
                    if text[i] in ("\n", " ", ".", "!", "?"):
                        end = i + 1
                        found_break = True
                        break
                
                if not found_break:
                    end = start + chunk_size

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - chunk_overlap
            if start < 0:
                start = 0
            elif start > 0:
                for i in range(start, min(start + 30, text_length)):
                    if text[i] in (" ", "\n"):
                        start = i + 1
                        break
            if end >= text_length:
                break

        return chunks
import re


class TextChunkerService:
    @staticmethod
    def normalize_text(text: str) -> str:
        normalized = text.replace("\r\n", "\n").replace("\r", "\n")
        normalized = re.sub(r"[ \t]+", " ", normalized)
        normalized = re.sub(r" *\n *", "\n", normalized)
        normalized = re.sub(r"\n{3,}", "\n\n", normalized)
        return normalized.strip()

    @staticmethod
    def chunk_text(
        text: str,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
    ) -> list[str]:
        cleaned_text = TextChunkerService.normalize_text(text)
        if not cleaned_text:
            return []

        chunks: list[str] = []
        start = 0
        text_length = len(cleaned_text)

        while start < text_length:
            end = min(start + chunk_size, text_length)

            if end < text_length:
                break_window = int(chunk_size * 0.2)
                min_search = max(start + chunk_size - break_window, start)
                found_break = False

                for i in range(end, min_search, -1):
                    if cleaned_text[i] in ("\n", " ", ".", "!", "?"):
                        end = i + 1
                        found_break = True
                        break

                if not found_break:
                    end = min(start + chunk_size, text_length)

            chunk = cleaned_text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            if end >= text_length:
                break

            next_start = max(0, end - chunk_overlap)
            if next_start > start:
                for i in range(next_start, min(next_start + 30, text_length)):
                    if cleaned_text[i] in (" ", "\n"):
                        next_start = i + 1
                        break
                    
            start = max(next_start, start + 1)

        return chunks
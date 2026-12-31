from document_processor import extract_document_text
from text_chunker import chunk_text


def main():
    file_path = input("Enter your PDF, DOCX or TXT file path: ").strip().strip('"')

    try:
        text = extract_document_text(file_path)
        chunks = chunk_text(text)
        for number, chunk in enumerate(chunks, start=1):
            print(f"\n[Chunk {number}/{len(chunks)} | {len(chunk)} characters]")
            print(chunk)

    except (FileNotFoundError, ValueError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()

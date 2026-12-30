from document_processor import extract_document_text


def main():
    file_path = input("Enter your PDF, DOCX or TXT file path: ").strip().strip('"')

    try:
        text = extract_document_text(file_path)
        print(text)

    except (FileNotFoundError, ValueError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()

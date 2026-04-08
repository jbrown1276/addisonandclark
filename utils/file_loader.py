from pathlib import Path


def load_brief(file_path: str) -> str:
    """
    Load a campaign brief from a .txt or .docx file.
    Returns the text content as a string.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Brief file not found: {file_path}")

    suffix = path.suffix.lower()

    if suffix == ".txt":
        return path.read_text(encoding="utf-8")

    if suffix == ".docx":
        try:
            from docx import Document
        except ImportError as e:
            raise ImportError(
                "python-docx is required to read .docx files. "
                "Install it with: pip install python-docx"
            ) from e
        doc = Document(str(path))
        return "\n".join(para.text for para in doc.paragraphs if para.text.strip())

    raise ValueError(
        f"Unsupported file type: '{suffix}'. Supported formats: .txt, .docx"
    )

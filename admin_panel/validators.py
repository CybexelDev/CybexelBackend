
import re
import unicodedata
from django.core.exceptions import ValidationError
import os
from django.core.validators import validate_email


MAX_RESUME_UPLOAD_SIZE = 20 * 1024 * 1024  # 20 MB original upload
MAX_RESUME_SIZE = 120 * 1024               # 120 KB final file


def validate_required_text(value):
    """
    Prevent empty values and values containing only spaces.
    """

    if value is None or not str(value).strip():
        raise ValidationError(
            "This field is required and cannot be empty."
        )


def validate_safe_text(value):
    """
    Prevent HTML, JavaScript, script tags,
    null bytes and unwanted control characters.
    """

    if value is None:
        return

    value = str(value)

    # Normalize Unicode characters
    normalized_value = unicodedata.normalize("NFKC", value)

    # Prevent HTML tags and HTML-like markup
    if re.search(r"<\s*/?\s*[a-zA-Z!][^>]*>", normalized_value, re.IGNORECASE):
        raise ValidationError(
            "HTML tags and markup are not allowed."
        )

    # Prevent script-related content
    if re.search(
        r"javascript\s*:|vbscript\s*:|data\s*:\s*text/html|"
        r"<\s*script|</\s*script|on[a-z]+\s*=",
        normalized_value,
        re.IGNORECASE
    ):
        raise ValidationError(
            "JavaScript and script-related content are not allowed."
        )

    # Prevent null bytes
    if "\x00" in value:
        raise ValidationError(
            "Null characters are not allowed."
        )

    # Prevent unwanted control characters
    if any(
        unicodedata.category(char) == "Cc"
        and char not in ("\n", "\t")
        for char in value
    ):
        raise ValidationError(
            "Unwanted control characters are not allowed."
        )



def validate_candidate_phone(value):
    if not value:
        raise ValidationError("Phone number is required.")

    if not re.fullmatch(r"\+?[0-9\s().-]{7,20}", value):
        raise ValidationError(
            "Enter a valid phone number."
        )

    digits = re.sub(r"\D", "", value)

    if not 7 <= len(digits) <= 15:
        raise ValidationError(
            "Phone number must contain between 7 and 15 digits."
        )


def validate_candidate_email(value):
    if not value:
        raise ValidationError("Email is required.")

    validate_email(value)


def validate_resume_file(value):
    if not value:
        raise ValidationError("Resume is required.")

    extension = os.path.splitext(value.name)[1].lower()

    allowed_extensions = [".pdf", ".doc", ".docx"]

    if extension not in allowed_extensions:
        raise ValidationError(
            "Only PDF, DOC and DOCX resume files are allowed."
        )

    if value.size > MAX_RESUME_UPLOAD_SIZE:
        raise ValidationError(
            "Original resume size cannot exceed 20 MB."
        )

    # Check actual file signatures, not just the extension.
    file_header = value.read(8)
    value.seek(0)

    if extension == ".pdf":
        if not file_header.startswith(b"%PDF-"):
            raise ValidationError(
                "Invalid PDF file."
            )

    elif extension == ".doc":
        if file_header != bytes.fromhex("D0CF11E0A1B11AE1"):
            raise ValidationError(
                "Invalid DOC file."
            )

    elif extension == ".docx":
        if not file_header.startswith(b"PK"):
            raise ValidationError(
                "Invalid DOCX file."
            )
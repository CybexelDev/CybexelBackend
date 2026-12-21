import os
import shutil
import subprocess
import tempfile
import zipfile

from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile

from .validators import MAX_RESUME_SIZE


def get_ghostscript_path():

    return (
        shutil.which("gswin64c")
        or shutil.which("gswin32c")
        or shutil.which("gs")
    )


def compress_pdf(uploaded_file):

    ghostscript = get_ghostscript_path()

    if not ghostscript:
        raise ValidationError(
            "Ghostscript is not installed. "
            "PDF compression is unavailable."
        )

    uploaded_file.seek(0)

    with tempfile.TemporaryDirectory() as temp_dir:

        input_path = os.path.join(temp_dir, "input.pdf")
        output_path = os.path.join(temp_dir, "compressed.pdf")

        with open(input_path, "wb") as file:
            for chunk in uploaded_file.chunks():
                file.write(chunk)

        command = [
            ghostscript,
            "-sDEVICE=pdfwrite",
            "-dCompatibilityLevel=1.4",
            "-dPDFSETTINGS=/screen",
            "-dNOPAUSE",
            "-dBATCH",
            "-dQUIET",
            "-dDetectDuplicateImages=true",
            "-dCompressFonts=true",
            f"-sOutputFile={output_path}",
            input_path,
        ]

        try:
            subprocess.run(
                command,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=120
            )

        except subprocess.TimeoutExpired:
            raise ValidationError(
                "PDF compression timed out. Please upload another file."
            )

        except subprocess.CalledProcessError:
            raise ValidationError(
                "Unable to compress this PDF. Please upload a valid PDF."
            )

        if not os.path.exists(output_path):
            raise ValidationError(
                "PDF compression failed."
            )

        with open(output_path, "rb") as file:
            compressed_data = file.read()

    if not compressed_data.startswith(b"%PDF-"):
        raise ValidationError("Invalid compressed PDF.")

    return compressed_data


def compress_docx(uploaded_file):

    uploaded_file.seek(0)

    output = BytesIO()

    try:
        with zipfile.ZipFile(uploaded_file, "r") as source:

            names = source.namelist()

            if (
                "[Content_Types].xml" not in names
                or "word/document.xml" not in names
            ):
                raise ValidationError("Invalid DOCX document.")

            with zipfile.ZipFile(
                output,
                "w",
                compression=zipfile.ZIP_DEFLATED,
                compresslevel=9
            ) as destination:

                for item in source.infolist():

                    data = source.read(item.filename)

                    destination.writestr(
                        item,
                        data,
                        compress_type=zipfile.ZIP_DEFLATED,
                        compresslevel=9
                    )

    except zipfile.BadZipFile:
        raise ValidationError("Invalid DOCX document.")

    return output.getvalue()


def process_resume(uploaded_file):

    extension = os.path.splitext(uploaded_file.name)[1].lower()

    uploaded_file.seek(0)
    original_data = uploaded_file.read()
    uploaded_file.seek(0)

    if extension == ".pdf":

        if len(original_data) <= MAX_RESUME_SIZE:
            compressed_data = original_data

        else:
            compressed_data = compress_pdf(uploaded_file)

    elif extension == ".docx":

        if len(original_data) <= MAX_RESUME_SIZE:
            compressed_data = original_data

        else:
            compressed_data = compress_docx(uploaded_file)

    elif extension == ".doc":

        compressed_data = original_data

    else:
        raise ValidationError(
            "Only PDF, DOC and DOCX files are supported."
        )

    if len(compressed_data) > MAX_RESUME_SIZE:
        raise ValidationError(
            "Resume must be 120 KB or smaller after compression. "
            "Please upload a smaller or more optimized document."
        )

    filename = os.path.basename(uploaded_file.name)

    return ContentFile(
        compressed_data,
        name=filename
    )
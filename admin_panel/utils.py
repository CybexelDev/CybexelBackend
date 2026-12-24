
from PIL import Image
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile


def compress_blog_image(image):

    try:
        img = Image.open(image)

        # Convert to RGB or RGBA
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert(
                "RGBA" if "transparency" in img.info else "RGB"
            )

        # Initial maximum dimensions
        max_size = (1920, 1920)
        img.thumbnail(max_size, Image.Resampling.LANCZOS)

        target_size = 100 * 1024  # 120 KB
        quality = 85

        while True:

            output = BytesIO()

            img.save(
                output,
                format="WEBP",
                quality=quality,
                method=6
            )

            file_size = output.tell()

            # Stop when image is within 120 KB
            if file_size <= target_size:
                break

            output.close()

            # Reduce quality gradually
            if quality > 20:
                quality -= 5

            else:
                # If quality is already low, resize further
                width, height = img.size

                if width <= 400 or height <= 400:
                    raise ValueError(
                        "Unable to compress image within 120 KB."
                    )

                img = img.resize(
                    (int(width * 0.85), int(height * 0.85)),
                    Image.Resampling.LANCZOS
                )

                quality = 75

        output.seek(0)

        compressed_image = InMemoryUploadedFile(
            output,
            "image",
            f"{image.name.rsplit('.', 1)[0]}.webp",
            "image/webp",
            file_size,
            None
        )

        return compressed_image

    except Exception as e:
        raise ValueError(
            f"Image compression failed: {str(e)}"
        )

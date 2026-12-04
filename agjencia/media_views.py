
from io import BytesIO

from django.core.files.storage import default_storage
from django.http import Http404, FileResponse
from django.views.decorators.http import require_safe
from PIL import Image, ImageOps

from .models import Prona, FotoProne


@require_safe
def fotografia_prones(request, path):
    ekziston = (
        Prona.objects.filter(foto=path).exists()
        or FotoProne.objects.filter(foto=path).exists()
    )

    if not ekziston:
        raise Http404("Fotografia nuk u gjet.")

    try:
        with default_storage.open(path, "rb") as skedari:
            with Image.open(skedari) as fotografia:
                if fotografia.format not in ("JPEG", "PNG", "WEBP"):
                    raise Http404("Formati nuk lejohet.")

                if fotografia.width * fotografia.height > 20000000:
                    raise Http404("Fotografia eshte shume e madhe.")

                fotografia = ImageOps.exif_transpose(fotografia)
                fotografia = fotografia.convert("RGBA")

                imazhi = Image.new("RGBA", fotografia.size)
                imazhi.paste(fotografia)

                rezultati = BytesIO()
                imazhi.save(rezultati, format="WEBP", quality=90)
                rezultati.seek(0)

    except (OSError, ValueError, Image.DecompressionBombError):
        raise Http404("Fotografia nuk u gjet.")

    response = FileResponse(
        rezultati,
        content_type="image/webp"
    )

    response["X-Content-Type-Options"] = "nosniff"

    return response

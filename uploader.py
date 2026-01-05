import csv
import hashlib
import traceback
import sys
import io
import pathlib
import urllib
import urllib.parse
import datetime
import mimetypes

# make sure requests is installed
import requests
import requests.auth

HTTP_USER = "HTTP_USER"
HTTP_PASS = "HTTP_PASSWORD"
IMG_GET = "GET_IMAGE"
IMG_PUT = "UPLOAD_IMAGE"
BASE_URL = "SERVER_URL"

try:
    settings_location = pathlib.Path("./uploader_config.csv").resolve()
    with open(settings_location, encoding="utf-8") as settings_file:
        reader = csv.DictReader(settings_file)
        rows = [ row for row in reader ]
        if len(rows) < 1:
            raise ValueError("No rows in the config")
        settings = rows[0]

    sys.stdin = io.TextIOWrapper(sys.stdin.buffer, newline="", encoding="utf-8")
    raw_filepath = sys.stdin.read().strip()
    filepath = pathlib.Path(raw_filepath).resolve()
    dot_limited_filename = filepath.name.split(".")
    if len(dot_limited_filename) < 1:
        extension = ""
    else:
        extension = f".{dot_limited_filename[-1]}"
    content_type, _ = mimetypes.guess_type(filepath.name)

    with open(filepath, "rb") as cover_art_file:
        cover_art_file_data = cover_art_file.read()

    md5_hash = hashlib.md5(cover_art_file_data).hexdigest()
    now = datetime.datetime.now(tz=datetime.UTC)
    datetime_part = f"{now.day:0>2}-{now.month:0>2}-{now.year}-{now.hour:0>2}-{now.minute:0>2}-{now.second:0>2}"
    filename_for_upload = f"{datetime_part}--{md5_hash}{extension}"

    auth = requests.auth.HTTPBasicAuth(settings[HTTP_USER], settings[HTTP_PASS])
    url_put_base = f"{urllib.parse.urljoin(settings[BASE_URL], settings[IMG_PUT])}"
    if len(settings[IMG_PUT]) > 0:
        url_put_base += "/"
    url_get_base = f"{urllib.parse.urljoin(settings[BASE_URL], settings[IMG_GET])}"
    if len(settings[IMG_GET]) > 0:
        url_get_base += "/"
    url_put = urllib.parse.urljoin(url_put_base, filename_for_upload)
    url_get = urllib.parse.urljoin(url_get_base, filename_for_upload)
    if len(url_get) > 254:
        raise ValueError(f"URL too long: {url_get}")

    request = requests.put(
        url=url_put,
        auth=auth,
        data=cover_art_file_data,
        headers={"Content-Type": content_type}
    )

    if not request.ok:
        print(request.text[:1000])
        raise RuntimeError("Request error")

    print(url_get, end='')

except:
    traceback.print_exc(file=sys.stdout)
    exit(1)
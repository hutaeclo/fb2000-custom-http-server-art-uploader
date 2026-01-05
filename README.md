<a name="up"></a>
# HTTP server uploader script for foobar2000 Discord Rich Presence Integration plugin 

This script lets foobar2000 upload an album cover of a currently played song for displaying it in Discord Rich Presence to a configured HTTP server (possibly also self-hosted).

<a name="how-to-use"></a>
## How to use

This script is intended to be used with the [foobar2000 Discord Rich Presence Integration plugin](https://theqwertiest.github.io/foo_discord_rich/). It is an art uploader script as described in [uploading artwork section](https://theqwertiest.github.io/foo_discord_rich/docs/features/advanced_users/art_upload) for the plugin.

Before usage, make sure to have installed Python 3.11 or newer with the [requests](https://requests.readthedocs.io/en/latest/user/install/#install) library. For optional resizing of album covers, make sure you have installed [FFMPEG](https://ffmpeg.org/). The plugin versions older than 2.0.1 were **not** tested.

Note the full path for the python executable (you can use `where python` or `where python3` commands in the Windows commandline for retrieving the path). 

Put script file (`uploader.py`) in a place of choice and note the full path to the file.

Put the uploader configuration file (`uploader_config.csv`) in the directory from which foobar2000 is run (i.e. usually where `foobar2000.exe` resides) and fill it out as per [Configuration](#config).

In foobar2000, select `File > Preferences`, then `Tools > Discord Rich Presence Integration`, then select `Advanced` tab. 

In the `Art uploader` section, check the `Upload and display art (disables MusicBrainz fetcher)` checkbox. 

In the `Upload command` field, put the following:
```
"<full path to the python executable>" "<full path to the uploader script>"
```

Click `Apply` then `OK`.

<a name="config"></a>
## Configuration

See also: [example uploader config file](uploader_config.csv). 

The configuration file is a single csv file (i.e. text table with columns separated by commas) with two rows. The first one is for column names (i.e. names for parameters), the second one is for values of the parameters. Any additional rows are ignored. Order of columns does not matter.

The file should be encoded with UTF8. It is highly encouraged to put every parameter value in double quotes.

### Parameters

Currently, there are six parameters:

| Parameter                         | Parameter name in the config | Description                                                                                                                                                                                                                                                                                              | Optional | 
|:----------------------------------|:-----------------------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:---------|
| Base URL of the HTTP Server       | `SERVER_URL`                 | Beginning of the URL of the HTTP server for constructing the uploading and retrieving endpoint paths; see also below                                                                                                                                                                                     | No       |
| URL part for retrieval            | `GET_IMAGE`                  | Part of the retrieval endpoint path; it is joined with the base URL to form full URL (for example: base URL `https://some-super-server.com:8080/` and URL part `covers/get` -> path `https://some-super-server.com:8080/covers/get/`); empty part means the base URL will be used                        | No       |
| URL part for uploading            | `UPLOAD_IMAGE`               | Part of the uploading endpoint path; it is joined with the base URL to form full URL (for example: base URL `https://some-super-server.com:8080/` and URL part `covers/upload` -> path `https://some-super-server.com:8080/covers/upload/`); empty part means the base URL will be used                  | No       |
| Username for HTTP Auth            | `HTTP_USER`                  | Username used in the HTTP Authentication; please do **not** specify it in the base URL                                                                                                                                                                                                                   | No       |
| Password for HTTP Auth            | `HTTP_PASSWORD`              | Password used in the HTTP Authentication; please do **not** specify it in the base URL                                                                                                                                                                                                                   | No       |
| Dimensions for resized cover arts | `RESIZE_TO`                  | Dimensions of the resized picture to be uploaded, instead of the art cover file provided by the plugin; format: `<height>x<width>`; only whole number dimensions are accepted, any dimension less than 1 is interpreted as disabling the resizing, **NOTE:** resized images are always of the PNG format | Yes      |

<a name="http-setup"></a>
## HTTP server setup

See also: [example nginx configuration file](example_nginx_config.conf).

HTTP server, *at the very least*, has to:

- recognize two endpoints: one for uploading and one for retrieval of uploaded album covers 
- accept `PUT` method and require HTTP Basic Authentication for the uploading endpoint; single file upload only (no multipart)
- let files from the retrieval endpoint be readable for the Discord crawler (user agent: `Mozilla/5.0 (compatible; Discordbot/2.0; +https://discordapp.com)`) without any authentication.

**It is highly encouraged that the HTTP server supports HTTPS due to security concerns.**

Note that the example configuration allows everyone to read uploaded album covers without any authentication.

### Files
If client (uploader script) does not resize files, it will attempt uploading the file provided by the plugin; otherwise the resized file, always of the PNG format.

The scheme for file names is as follows:
```
<client utc day>-<client utc month>-<client utc year>-<client utc hour>-<client utc minute>-<client utc second>--<md5 hash of the uploaded file>.<extension>
```

**It is server's owner's responsibility to correctly manage uploaded files.**
# IPulse

A small command-line tool that looks up public IPv4 and IPv6 addresses and displays approximate location and network information. It uses the [ipapi.co](https://ipapi.co/) geolocation API.

## Features

- Country, region, and city
- ISP / organization and ASN when available
- Approximate latitude and longitude
- Timezone
- Input validation, timeouts, and clear API/network error messages
- IPv4 and IPv6 support

IP geolocation is approximate and may identify a network's registered location rather than a person's physical location. Results depend on the API provider and its availability and usage limits. Private and reserved addresses are rejected.

## Requirements

- Python 3.9 or newer
- Internet connection

## Install

```bash
python -m pip install .
```

Or install directly from GitHub:

```bash
python -m pip install git+https://github.com/DavidRazi/IPulse.git
```

### Windows executable

Download `IPulse-Windows-x64.zip` from the [latest GitHub release](https://github.com/DavidRazi/IPulse/releases/latest) and extract it. Run `ipulse.exe` from PowerShell with an IP address:

```powershell
.\ipulse.exe 8.8.8.8
```

The standalone executable does not require a separate Python installation.
If you open `ipulse.exe` directly, enter the IP address at its prompt; the window will wait for Enter after showing the result so it does not disappear before you can read it.

## Usage

```bash
ipulse 8.8.8.8
ipulse 2001:4860:4860::8888
```

Run without an argument for the interactive prompt:

```bash
ipulse
```

Example output:

```text
IP Information
========================================
IP address             8.8.8.8
Version                IPv4
Country                United States
Region                 California
City                   Mountain View
ISP / organization     AS15169 — Google LLC
Coordinates            37.4056, -122.0775
Timezone               America/Los_Angeles
```

The command returns a nonzero exit status for invalid input or a lookup failure. Use `ipulse --help` for options.

### Custom API endpoint

Override the endpoint with `--api-url` or the `IP_LOOKUP_API_URL` environment variable. The URL must contain the `{ip}` placeholder and return compatible JSON.

```bash
ipulse 8.8.8.8 --api-url "https://ipapi.co/{ip}/json/"
```

## Release on GitHub

Create and push a version tag to start a GitHub Release build:

   ```bash
   git tag v1.1.2
   git push origin v1.1.2
   ```

The included workflow builds wheel and source distributions and a standalone Windows x64 executable, then attaches them to the GitHub Release. GitHub also provides source archives for each release. Installing from the GitHub repository is supported; publishing to PyPI is a separate optional setup.

## License

MIT. See [LICENSE](LICENSE).

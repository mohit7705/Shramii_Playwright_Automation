# Shramii QA · Sauce Demo login

These three pytest cases run against [the public Sauce Demo shop](https://www.saucedemo.com/). Playwright starts a headless Chromium browser and gives each case an independent browser context. No Shramii account or application is involved.

## What the suite verifies

| Login attempt | Required result |
| --- | --- |
| `standard_user` with the displayed password | The browser reaches `/inventory.html`. The Products heading, inventory, at least one item and the Logout control are visible. The login form is gone. |
| `locked_out_user` with the displayed password | The login screen stays open with “Epic sadface: Sorry, this user has been locked out.” |
| `standard_user` with a generated wrong password | The login screen stays open with “Epic sadface: Username and password do not match any user in this service” |

The two negative cases check the full error text, login URL, visible Login button and absence of the inventory list. Each wrong password is generated in memory with a different length from the real one.

## Set up on Ubuntu or Debian

Use Bash, Git, Python 3.12 with venv and pip, and an internet connection. You may need administrator access to install the Linux browser libraries. On Ubuntu, install missing prerequisites with `sudo apt-get install git python3 python3-venv python3-pip`.

If starting from GitHub, run the following commands. For an extracted copy, open a terminal in the directory containing `pytest.ini` and skip this block.

```bash
git clone https://github.com/mohit7705/Shramii_Playwright_Automation.git
cd Shramii_Playwright_Automation
```

Create a virtual environment and install the pinned packages and Chromium.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install --with-deps chromium
```

If your Linux image already has all browser libraries, `python -m playwright install chromium` is enough. For a managed environment that supplies its own compatible Chromium, set `CHROMIUM_EXECUTABLE` to its absolute executable path instead. For example, if Chromium is installed on your PATH, use `export CHROMIUM_EXECUTABLE="$(command -v chromium)"`. A managed network can set `SAUCEDEMO_PROXY` to the approved HTTP proxy URL. Both overrides are optional.

## Provide the public practice password

Visit [Sauce Demo](https://www.saucedemo.com/). Copy the value displayed below “Password for all users” and paste it at the hidden Bash prompt. Use only the practice password. The value stays out of shell history and project files. Repeat this step when opening a new shell.

```bash
read -r -s -p "Sauce Demo practice password: " SAUCEDEMO_PASSWORD
echo
export SAUCEDEMO_PASSWORD
```

## Run and inspect

```bash
mkdir -p reports evidence/logs evidence/screenshots
set -o pipefail
python -m pytest -s --color=no --junitxml=reports/junit.xml | tee evidence/logs/pytest.txt
```

A successful run ends with **3 passed**. The terminal and `evidence/logs/pytest.txt` show the target URL, browser version and observed login outcomes. Check `reports/junit.xml` for per-case status and duration. The command replaces the previous log and XML. Copy those files before running again if you need a history. Pytest exits with a nonzero code on failure.

When a test fails with an open page, the suite saves a timestamped PNG in `evidence/screenshots/`. The password input and the page’s password hint are masked. A browser launch failure has no page to capture. Generated reports, screenshots, local environments and logs are excluded from Git.

To rerun only the locked account case, use `python -m pytest -s -k locked_out`. To finish the session, clear the variable and deactivate the environment.

```bash
unset SAUCEDEMO_PASSWORD
deactivate
```

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Missing environment variable or unexpected password rejection | Use the hidden prompt again in the same shell. Copy only the password value from the site. |
| Missing pytest or Playwright | Activate the virtual environment and repeat the requirements installation. |
| Missing executable or browser library | Run the Chromium installation command in the active environment. Check any configured executable path. |
| Browser download blocked | Use an approved installed Chromium build with `CHROMIUM_EXECUTABLE`. |
| Timeout, network error or certificate warning | Confirm the public site opens on the same network. Check the approved proxy and system certificate trust. Keep HTTPS checks enabled. |
| Different text or unexpected page | Review the PNG, console and XML. Reproduce the same login manually before changing an expected result. |

The reference execution used Python 3.12.16 and Chromium 158.0.8127.0 on Debian 13 with the executable and proxy overrides. The Playwright browser download server was unavailable in that environment. The tests use the live public site without intercepted responses or local replicas.

AI assistance was used to write and run these checks and prepare the documentation.

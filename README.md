# Website Monitoring Automation

A Python-based website monitoring tool that checks the availability of multiple websites, captures screenshots of unavailable websites, identifies possible connectivity issues, and sends a **consolidated email alert** with screenshots and failure details.

The project supports two email providers:

* **Gmail API** — OAuth-based email sending
* **SendGrid** — API-based email sending

---

## 1. Prerequisites

### a) Windows PC or Laptop

This project is designed primarily for Windows.

### b) Internet Connection

An active internet connection is required for:

* Checking websites
* Downloading ChromeDriver when required
* Sending email alerts

### c) Google Chrome

Install **Google Chrome**:

https://www.google.com/chrome/

### d) Python

Install **Python 3.10 or higher**:

https://www.python.org/downloads/

During installation, make sure to check:

> **Add Python to PATH**

---

## 2. Project Folder Setup

Create a folder anywhere on your computer, for example:

```text
Desktop\Stefanini_website_project
```

Place the project files inside the folder:

```text
Stefanini_website_project/
│
├── main.py
├── gmail_service.py
├── sendgrid_service.py
├── websites.txt
├── requirements.txt
├── README.md
├── credentials.json
├── token.json
├── .gitignore
│
└── Screenshots/
```

### `websites.txt`

Add the websites you want to monitor, with **one URL per line**.

Example:

```text
https://www.google.com
https://www.github.com
https://www.python.org
```

Some websites may already be included for demonstration. You can add or remove websites as required.

---

## 3. Install Required Libraries

### Using VS Code

1. Open the project folder in VS Code.
2. Open the terminal using:

```text
Ctrl + `
```

3. Run:

```bash
python -m pip install -r requirements.txt
```

### Without VS Code

Open Command Prompt or PowerShell inside the project folder and run:

```bash
python -m pip install -r requirements.txt
```

The required libraries include:

* `requests`
* `sendgrid`
* `selenium`
* `webdriver-manager`
* `google-api-python-client`
* `google-auth-httplib2`
* `google-auth-oauthlib`

---

## 4. Email Configuration

The application provides two options when it starts:

```text
1. Gmail
2. SendGrid
```

You can choose either provider depending on your requirement.

---

## 5. Gmail API Setup

Gmail is recommended if you want to send emails through your Gmail account using the **Gmail API**.

### Step 1: Create a Google OAuth Desktop Client

Open the Google Cloud Console:

https://console.cloud.google.com/

Use an existing Google Cloud project or create a suitable project.

Make sure the **Gmail API** is enabled.

Go to:

**Google Auth Platform → Clients → Create Client**

Select:

> **Desktop app**

Download the generated OAuth credentials JSON file.

---

### Step 2: Add the Credentials

Rename the downloaded JSON file to:

```text
credentials.json
```

Place it in the same folder as `main.py`:

```text
Stefanini_website_project/
├── main.py
├── gmail_service.py
├── credentials.json
└── ...
```

### Important

Do **not** upload or share `credentials.json` anywhere or to GitHub.

It is already included in `.gitignore`.

---

### Step 3: Add a Test User

If your Google OAuth application is in **Testing** mode:

1. Open **Google Auth Platform**
2. Go to **Audience**
3. Add the Gmail account that you will use to authorize the application as a **Test User**

The Gmail API scope used by this project is:

```text
https://www.googleapis.com/auth/gmail.send
```

This permission allows the application to send emails through the authorized Gmail account.

---

### Step 4: First Gmail Run

Run:

```bash
python main.py
```

Select:

```text
1. Gmail
```

A browser window will open.

Sign in with the authorized Gmail account and grant the requested permission.

After successful authorization, the application automatically creates:

```text
token.json
```

The project will then use this token for future Gmail API requests.

### Important

You **do not manually create `token.json`**.

It is automatically generated after the first successful Gmail authorization.

Do not upload either of these files to GitHub:

```text
credentials.json
token.json
```

---

## 6. SendGrid Setup

If you choose:

```text
2. SendGrid
```

you will be asked to provide:

* SendGrid API Key
* Verified sender email
* Receiver email

To use SendGrid:

1. Create an account:

https://app.sendgrid.com/

2. Verify your sender email under **Sender Authentication**.
3. Go to:

**Settings → API Keys**

4. Create an API key with the required Mail Send permission.
5. Copy the API key and enter it when prompted by the application.

### Security Note

Never hard-code or upload your SendGrid API key to GitHub.

---

## 7. Running the Script

Run:

```bash
python main.py
```

The program will ask you to select an email provider:

```text
1. Gmail
2. SendGrid
```

After selecting the provider, enter the required email information.

The script will then:

1. Read websites from `websites.txt`
2. Check whether each website is accessible
3. Perform additional connectivity checks if a website appears to be down
4. Capture screenshots of affected websites
5. Collect failure information
6. Generate one consolidated email alert
7. Attach relevant screenshots
8. Send the alert using the selected email provider

---

## 8. Website Monitoring Process

For each website, the application first attempts to access the URL.

If the website cannot be accessed, additional checks are performed to determine whether the problem may be related to network connectivity.

If the website remains unavailable, the application records the failure and captures a screenshot where possible.

Instead of sending a separate email for every website, the application generates **one consolidated email** containing the status and failure information for all affected websites.

---

## 9. Screenshots

Screenshots are stored temporarily in:

```text
Screenshots/
```

The screenshots can be attached to the consolidated email alert.

The `Screenshots/` directory is excluded from Git using `.gitignore`.

---

## 10. First-Time Setup Notes

### ChromeDriver

On the first Selenium run, `webdriver-manager` can automatically download the appropriate ChromeDriver.

Make sure:

* Google Chrome is installed
* Internet access is available
* Windows does not block the driver when prompted

### Gmail

The first Gmail run requires browser-based OAuth authorization.

After successful authorization, `token.json` is automatically generated.

### SendGrid

The sender email must be verified in SendGrid.

---

## 11. Security

The following files contain credentials or authentication information and **must not be committed to GitHub**:

```text
credentials.json
token.json
```

API keys should also never be hard-coded in the source code or uploaded to a public repository.

The project includes a `.gitignore` file to prevent sensitive files from being committed accidentally.

---

## 12. Scheduling Automatic Monitoring

The script can be automated using **Windows Task Scheduler**.

You can configure Task Scheduler to execute:

```bash
python main.py
```

at a desired interval.

For example, the script can be configured to run every:

* 15 minutes
* 30 minutes
* 1 hour

Make sure the required Python environment and project paths are correctly configured when creating the scheduled task.

---

## 13. Troubleshooting

### `'pip' is not recognized`

Try:

```bash
python -m pip install -r requirements.txt
```

If Python itself is not recognized, reinstall Python and make sure:

> **Add Python to PATH**

is selected during installation.

---

### ChromeDriver Errors

Make sure:

* Google Chrome is installed
* Internet access is available
* Chrome can be launched normally

The project uses `webdriver-manager` to handle ChromeDriver installation.

---

### Gmail Authorization Errors

If Gmail authorization fails:

* Make sure the Gmail API is enabled
* Make sure `credentials.json` belongs to the correct Desktop OAuth client
* Make sure the Gmail account is added as a Test User if the application is in Testing mode
* Delete an old `token.json` and authorize again if necessary

---

### Email Not Received

Check:

* Receiver email address
* Gmail/SendGrid authentication
* SendGrid sender verification, if using SendGrid
* Spam/Junk folder

If the email is in Spam, mark it as **Not Spam**.

---

## 14. Project Structure

```text
Stefanini_website_project/
│
├── main.py                  # Main monitoring program
├── gmail_service.py         # Gmail API email functionality
├── sendgrid_service.py     # SendGrid email functionality
├── websites.txt             # Websites to monitor
├── requirements.txt         # Python dependencies
├── README.md
├── credentials.json         # Google OAuth credentials (private)
├── token.json               # Gmail OAuth token (private)
├── .gitignore
│
└── Screenshots/             # Temporary website screenshots
```

---

## 15. Support

If you encounter an issue:

1. Check the troubleshooting section above.
2. Verify that all required libraries are installed.
3. Check your internet connection.
4. Verify your Gmail or SendGrid configuration.
5. Check the terminal output for the specific error.

---

## 16. Internship Presentation

A presentation created during the original internship is also included with this project.

The presentation documents the **original version of the Website Monitoring Automation**, which used **SendGrid** for sending email alerts.

The project has since been updated to additionally support **Gmail API** for email delivery. Therefore, the presentation covers only the **SendGrid-based implementation** and may not reflect the latest Gmail API functionality present in the code.

The presentation is included to provide context about the project's original development and implementation during the internship.

**All set. Happy monitoring! 🚀**

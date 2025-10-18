Website Monitoring Automation - README

1️. Prerequisites

 a) Windows PC or laptop  
 b) Internet connection

 Install **Google Chrome**:  
  Download: https://www.google.com/chrome/

 Install **Python (recommended 3.10 or higher)**:  
  Download: https://www.python.org/downloads/  
  During installation, CHECK the box "Add Python to PATH".


2️. Project Folder Setup

 a) Create a folder anywhere (e.g., Desktop\WebsiteMonitor).  
 b) Place your Python monitoring script files (main.py, etc.) and 'websites.txt' inside this folder.  
 c) 'websites.txt' should contain the list of websites to monitor, **one URL per line**.
 d) By default some website are written in 'websites.txt' for demonstration you can add or remove any website.

3️. Install Required Libraries:

- If you do NOT have a code editor:
   • Go to your project folder.
   • Hold **SHIFT + Right Click** in the folder.
   • Select "Open PowerShell window here" or "Open Command Prompt here".

- If using **VS Code**:
   • Open the folder in VS Code.
   • Open Terminal (press CTRL + `).

Type the following command and press Enter:

pip install requests sendgrid selenium webdriver_manager


4️. Running the Script:

In the **Command Prompt** or **VS Code terminal**, run:

python main.py

The script will:
- Read websites from 'websites.txt'
- Check if websites are up or down
- Capture screenshots of websites
- Send a consolidated email alert with reasons and screenshots of down sites


5️. First Time Setup Notes

 a) On the first run, ChromeDriver will auto-download.  
 b) You may need to allow Windows permissions if prompted.  
 c) You will be asked:
   - If you want to use your own SendGrid API Key and sender email (optional)
   - To enter the receiver email for alerts

   To use your own SendGrid setup:
   - Go to https://app.sendgrid.com/
   - Register and log in to your account
   - Verify your sender email address under "Sender Authentication"
   - Go to Settings → API Keys → Create API Key (with "Full Access" or "Mail Send" permission)
   - Copy the generated API key and enter it when prompted during script execution

   Note: The default configuration option has been **removed for security reasons**. 
   You must now use your own verified SendGrid API credentials.

6️. Additional Notes

 Your sender email must be verified in SendGrid to avoid delivery issues.  
 If emails go to Spam, mark them as "Not Spam" to improve delivery.  
 You can schedule this script using **Windows Task Scheduler** to run automatically at intervals.


Support : 

If you see ''pip' is not recognized':
   - Ensure Python was added to PATH during installation
   - Restart your PC if needed

If ChromeDriver errors occur:
   - Ensure Google Chrome is installed
   - Ensure you have an internet connection for the driver download

All set. Happy monitoring!

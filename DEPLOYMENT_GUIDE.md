# 🚀 Deployment Guide: Winmin Solar App on Ubuntu

Use this guide to deploy your Flask application to an Ubuntu server using the domain **winminsolar.aagasoftsystems.space**.

## Prerequisites
- An Ubuntu Server.
- Domain `winminsolar.aagasoftsystems.space` pointing to your server's IP.
- Root or Sudo access.

---

## Step 1: Update Server & Install Dependencies
First, log in to your server via SSH and update the package list.

```bash
sudo apt update
sudo apt upgrade -y
```

Install Python, pip, Nginx, and git:

```bash
sudo apt install python3-pip python3-venv nginx git -y
```

## Step 2: Set Up the Project Verification Directory
We will store your application in `/var/www/final_calculation`.

Create the directory:
```bash
sudo mkdir -p /var/www/final_calculation
```

Set ownership to your current user (so you can edit files easily):
```bash
sudo chown -R $USER:$USER /var/www/final_calculation
```

**Transfer your files**:
Use FileZilla, SCP, or Git to upload files from `d:\final solar porject\final calculation` to `/var/www/final_calculation`.
Ensure you include:
- `requirements.txt`
- `run.py`
- `routes.py`
- `app_init.py`
- `models.py`
- `static/`
- `templates/`
- `.env`

## Step 3: Configure Virtual Environment
Navigate to your project folder:

```bash
cd /var/www/final_calculation
```

Create and activate the virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

## Step 4: Test Gunicorn Configuration
Ensure Gunicorn works manually before automating it.

```bash
# Adjust run:app if needed (file run.py, variable app)
gunicorn --bind 0.0.0.0:8000 run:app
```
If you see "Listening at: http://0.0.0.0:8000", press `Ctrl+C` to stop it. It works.

## Step 5: Create a Systemd Service
Keep the app running automatically.

Create the file:
```bash
sudo nano /etc/systemd/system/final_calculation.service
```

Paste the following (Change `User=ubuntu` to your actual username if different):

```ini
[Unit]
Description=Gunicorn instance to serve final_calculation
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/var/www/final_calculation
Environment="PATH=/var/www/final_calculation/venv/bin"
# pointing to run:app
ExecStart=/var/www/final_calculation/venv/bin/gunicorn --workers 3 --bind unix:final_calculation.sock -m 007 run:app

[Install]
WantedBy=multi-user.target
```

Start and enable the service:
```bash
sudo systemctl start final_calculation
sudo systemctl enable final_calculation
sudo systemctl status final_calculation
```
It should say "Active (running)".

## Step 6: Configure Nginx (Reverse Proxy)
Configure Nginx to handle the domain `winminsolar.aagasoftsystems.space`.

Create the config file:
```bash
sudo nano /etc/nginx/sites-available/final_calculation
```

**Paste this configuration:**

```nginx
server {
    listen 80;
    server_name winminsolar.aagasoftsystems.space;

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/final_calculation/final_calculation.sock;
    }

    # Serve static files directly for better performance
    location /static {
        alias /var/www/final_calculation/static;
    }
}
```

Enable the site and restart Nginx:
```bash
sudo ln -s /etc/nginx/sites-available/final_calculation /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

## Step 7: Firewall Setup (Optional)
If using UFW:
```bash
sudo ufw allow 'Nginx Full'
```

## Step 8: Add SSL (HTTPS)
Secure the domain with Let's Encrypt.

```bash
sudo apt install python3-certbot-nginx
sudo certbot --nginx -d winminsolar.aagasoftsystems.space
```

## 🎉 Done!
Your application is live at **https://winminsolar.aagasoftsystems.space**.

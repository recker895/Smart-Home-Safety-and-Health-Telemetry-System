import os
import subprocess
import platform
import logging
import requests
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Notifier")

class AlertNotifier:
    """Manages system alerts via Email, Webhooks, and Desktop Notifications."""
    
    @staticmethod
    def send_desktop_notification(title: str, message: str) -> bool:
        """Sends a platform-native desktop notification without external Python dependencies."""
        system_type = platform.system()
        try:
            if system_type == "Windows":
                # Use a lightweight PowerShell command to trigger a Toast notification
                ps_script = f"""
                [void] [System.Reflection.Assembly]::LoadWithPartialName("System.Windows.Forms")
                $objNotification = New-Object System.Windows.Forms.NotifyIcon
                $objNotification.Icon = [System.Drawing.SystemIcons]::Information
                $objNotification.BalloonTipIcon = "Warning"
                $objNotification.BalloonTipTitle = "{title}"
                $objNotification.BalloonTipText = "{message}"
                $objNotification.Visible = $True
                $objNotification.ShowBalloonTip(5000)
                """
                subprocess.run(["powershell", "-Command", ps_script], capture_output=True)
                logger.info(f"Desktop Alert (Windows) triggered: {title} - {message}")
                return True
            elif system_type == "Darwin": # macOS
                apple_script = f'display notification "{message}" with title "{title}"'
                subprocess.run(["osascript", "-e", apple_script], capture_output=True)
                logger.info(f"Desktop Alert (macOS) triggered: {title} - {message}")
                return True
            elif system_type == "Linux":
                subprocess.run(["notify-send", title, message], capture_output=True)
                logger.info(f"Desktop Alert (Linux) triggered: {title} - {message}")
                return True
        except Exception as e:
            logger.error(f"Failed to send desktop notification: {str(e)}")
            
        logger.info(f"[Fallback Alert Console Log] {title}: {message}")
        return False

    @staticmethod
    def send_email_alert(recipient: str, subject: str, body: str) -> bool:
        """Sends email alert. Simulates SMTP and logs the message in detail."""
        logger.info(f"--- Sending Email ---")
        logger.info(f"To: {recipient}")
        logger.info(f"Subject: {subject}")
        logger.info(f"Body: {body}")
        logger.info(f"---------------------")
        # In production, SMTP details can be read from environment variables and sent using smtplib
        return True

    @staticmethod
    def trigger_webhook(webhook_url: str, payload: Dict[str, Any]) -> bool:
        """Triggers a POST request webhook to a external service."""
        try:
            response = requests.post(webhook_url, json=payload, timeout=5)
            if response.status_code in [200, 201, 202]:
                logger.info(f"Webhook delivered successfully to {webhook_url}")
                return True
            else:
                logger.warning(f"Webhook returned status code {response.status_code} for {webhook_url}")
                return False
        except Exception as e:
            logger.error(f"Failed to post to webhook {webhook_url}: {str(e)}")
            return False

    @classmethod
    def dispatch_alert(cls, alert_type: str, severity: str, description: str, settings: dict) -> None:
        """Dispatches alerts across configured channels based on settings."""
        title = f"Smart Home Safety ALERT - {severity.upper()}"
        message = f"[{alert_type}] {description}"
        
        # 1. Desktop Notification
        if settings.get("desktop_notifications_enabled", True):
            cls.send_desktop_notification(title, message)
            
        # 2. Email
        if settings.get("email_alerts_enabled", True):
            recipient = settings.get("email_recipient", "user@example.com")
            subject = f"Smart Home telemetry: {severity.upper()} Warning"
            body = (
                f"Hello,\n\n"
                f"An alert has been triggered in the Smart Home Safety System:\n"
                f"Type: {alert_type}\n"
                f"Severity: {severity.upper()}\n"
                f"Details: {description}\n\n"
                f"Please review the live dashboard immediately."
            )
            cls.send_email_alert(recipient, subject, body)
            
        # 3. Webhook
        if settings.get("webhook_enabled", False):
            url = settings.get("webhook_url", "")
            if url:
                payload = {
                    "alert_type": alert_type,
                    "severity": severity,
                    "description": description,
                    "timestamp": str(requests.utils.datetime.datetime.utcnow())
                }
                cls.trigger_webhook(url, payload)

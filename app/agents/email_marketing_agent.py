"""Email Marketing Agent - Manages email campaigns"""

from typing import Dict, Any, List
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from jinja2 import Template
from app.agents.base_agent import BaseAgent
from app.core.config import settings


class EmailMarketingAgent(BaseAgent):
    """Agent for managing email marketing campaigns"""
    
    def __init__(self):
        super().__init__(
            agent_type="email_marketing",
            description="Creates and sends email marketing campaigns with personalization"
        )
        self.capabilities = [
            "Email campaign creation",
            "Template rendering",
            "Personalization",
            "Bulk sending",
            "Tracking preparation"
        ]
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute email marketing campaign
        
        Args:
            input_data: Must contain 'recipients', 'subject', 'template' or 'content'
            
        Returns:
            Campaign execution results
        """
        recipients = input_data.get("recipients", [])
        subject = input_data.get("subject")
        template_str = input_data.get("template")
        content = input_data.get("content")
        
        if not recipients:
            raise ValueError("Recipients list is required")
        
        if not subject:
            raise ValueError("Email subject is required")
        
        if not template_str and not content:
            raise ValueError("Either template or content is required")
        
        results = {
            "total_recipients": len(recipients),
            "sent": 0,
            "failed": 0,
            "errors": []
        }
        
        # Prepare template if provided
        template = Template(template_str) if template_str else None
        
        for recipient in recipients:
            try:
                # Render personalized content
                if template:
                    personalized_content = template.render(**recipient)
                else:
                    personalized_content = content
                
                # Send email
                await self._send_email(
                    to_email=recipient.get("email"),
                    subject=subject,
                    content=personalized_content,
                    recipient_name=recipient.get("name", "")
                )
                
                results["sent"] += 1
                
            except Exception as e:
                self.logger.error(f"Failed to send email to {recipient.get('email')}: {e}")
                results["failed"] += 1
                results["errors"].append({
                    "email": recipient.get("email"),
                    "error": str(e)
                })
        
        # Store campaign results in vector database
        await self.store_memory(
            collection="email_campaigns",
            content=f"Campaign: {subject}, Sent: {results['sent']}, Failed: {results['failed']}",
            metadata=results,
            doc_id=f"campaign_{subject}_{len(recipients)}"
        )
        
        return results
    
    async def _send_email(
        self,
        to_email: str,
        subject: str,
        content: str,
        recipient_name: str = ""
    ):
        """Send individual email"""
        
        if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
            self.logger.warning("SMTP credentials not configured, skipping actual send")
            return
        
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = settings.EMAIL_FROM
        message["To"] = to_email
        
        # Add HTML content
        html_part = MIMEText(content, "html")
        message.attach(html_part)
        
        # Send email
        try:
            await aiosmtplib.send(
                message,
                hostname=settings.SMTP_HOST,
                port=settings.SMTP_PORT,
                username=settings.SMTP_USER,
                password=settings.SMTP_PASSWORD,
                start_tls=True
            )
            self.logger.info(f"Email sent to {to_email}")
        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")
            raise
    
    async def create_template(self, template_data: Dict[str, Any]) -> str:
        """Create email template"""
        template_name = template_data.get("name", "default")
        
        # Basic HTML email template
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background-color: #4CAF50; color: white; padding: 20px; text-align: center; }
                .content { padding: 20px; background-color: #f9f9f9; }
                .footer { padding: 20px; text-align: center; font-size: 12px; color: #666; }
                .button { background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>{{ title }}</h1>
                </div>
                <div class="content">
                    <p>Hi {{ name }},</p>
                    {{ content }}
                </div>
                <div class="footer">
                    <p>{{ footer_text }}</p>
                    <p><a href="{{ unsubscribe_link }}">Unsubscribe</a></p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_template

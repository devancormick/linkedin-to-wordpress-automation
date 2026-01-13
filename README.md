# LinkedIn to WordPress Automation

An automated system that retrieves LinkedIn post content, transforms it into blog articles using AI, publishes them to WordPress, and sends email notifications with article URLs for review.

## Features

- **LinkedIn Content Retrieval**: Fetches post content from LinkedIn
- **AI Transformation**: Converts LinkedIn posts into well-structured blog articles using OpenAI or Anthropic
- **WordPress Publishing**: Automatically publishes articles to WordPress via REST API
- **Email Notifications**: Sends email alerts with published article URLs for human review

## Architecture

```
LinkedIn Posts → AI Transformer → WordPress Publisher → Email Notifier
```

## Installation

1. Clone or download this repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables (see Configuration section)

## Configuration

Create a `.env` file in the project root with the following variables:

### Required
- `WORDPRESS_URL` - Your WordPress site URL (e.g., https://example.com)
- `WORDPRESS_USERNAME` - WordPress username
- `WORDPRESS_PASSWORD` - WordPress application password (recommended)
- `TO_EMAIL` - Email address to receive notifications

### AI Service (at least one required)
- `OPENAI_API_KEY` - OpenAI API key (if using OpenAI)
- `ANTHROPIC_API_KEY` - Anthropic API key (if using Anthropic)
- `AI_PROVIDER` - AI provider to use: "openai" or "anthropic" (default: "openai")

### LinkedIn (optional, for API access)
- `LINKEDIN_EMAIL` - LinkedIn account email
- `LINKEDIN_PASSWORD` - LinkedIn account password

### Email Service
Choose one of the following:

**SMTP:**
- `EMAIL_PROVIDER` - Set to "smtp"
- `FROM_EMAIL` - Sender email address
- `SMTP_SERVER` - SMTP server (default: smtp.gmail.com)
- `SMTP_PORT` - SMTP port (default: 587)
- `SMTP_USERNAME` - SMTP username
- `SMTP_PASSWORD` - SMTP password

**SendGrid:**
- `EMAIL_PROVIDER` - Set to "sendgrid"
- `FROM_EMAIL` - Sender email address
- `SENDGRID_API_KEY` - SendGrid API key

## Usage

### Basic Usage

```bash
python main.py "https://www.linkedin.com/posts/activity-1234567890" --status draft
```

### Multiple Posts

```bash
python main.py \
  "https://www.linkedin.com/posts/activity-1234567890" \
  "https://www.linkedin.com/posts/activity-0987654321" \
  --status draft
```

### Publish Immediately

```bash
python main.py "https://www.linkedin.com/posts/activity-1234567890" --status publish
```

### Using Configuration File

```bash
python main.py "https://www.linkedin.com/posts/activity-1234567890" --config-file config.json
```

## WordPress Setup

1. Enable WordPress REST API (enabled by default in WordPress 4.7+)
2. Create an Application Password:
   - Go to Users → Profile in WordPress admin
   - Scroll to "Application Passwords"
   - Create a new application password
   - Use this password in `WORDPRESS_PASSWORD`

## Module Structure

- `linkedin_retriever.py` - Retrieves content from LinkedIn posts
- `ai_transformer.py` - Transforms posts into blog articles using AI
- `wordpress_publisher.py` - Publishes articles to WordPress
- `email_notifier.py` - Sends email notifications
- `main.py` - Main orchestration script

## Workflow

1. **Retrieve**: Fetches LinkedIn post content
2. **Transform**: Uses AI to convert post into blog article format
3. **Publish**: Posts article to WordPress (as draft by default)
4. **Notify**: Sends email with article URLs for review

## Error Handling

The system includes comprehensive error handling and logging:
- All errors are logged to `automation.log`
- Failed posts are tracked in the results
- Email notifications are sent only for successfully published articles

## Logging

Logs are written to:
- Console output (stdout)
- `automation.log` file

## Notes

- Posts are published as **drafts** by default for human review
- The system preserves original LinkedIn post URLs in WordPress metadata
- Email notifications include both view and edit URLs
- Supports both OpenAI and Anthropic AI services

## Troubleshooting

### LinkedIn API Issues
- Ensure LinkedIn credentials are correct
- LinkedIn API access may require special permissions
- Consider using web scraping as an alternative (not implemented)

### WordPress Publishing Fails
- Verify WordPress REST API is enabled
- Check application password is correct
- Ensure WordPress site URL is accessible

### Email Not Sending
- Verify email provider credentials
- Check SMTP server settings
- For Gmail, you may need an app-specific password

## License

This project is provided as-is for automation purposes.

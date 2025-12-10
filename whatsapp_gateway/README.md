# WhatsApp Gateway Service

A FastAPI service that acts as a bridge between WhatsApp Cloud API and Langflow. This gateway receives WhatsApp webhooks, forwards user messages to Langflow flows, and sends the Langflow responses back to WhatsApp.

## Architecture

```
WhatsApp Cloud API → WhatsApp Gateway → Langflow API → WhatsApp Gateway → WhatsApp Cloud API
```

The gateway:
1. Receives webhooks from WhatsApp Cloud API
2. Extracts user messages from the webhook payload
3. Calls Langflow's `/api/v1/run/{flow_id}` endpoint with the user message
4. Extracts the response from Langflow's output
5. Sends the response back to WhatsApp using WhatsApp Cloud API

## Features

- ✅ Receives WhatsApp webhooks and processes incoming messages
- ✅ Integrates with Langflow via HTTP API (non-breaking, treats Langflow as black-box)
- ✅ Sends responses back to WhatsApp
- ✅ Supports both plain text and template messages (extensible design)
- ✅ Proper error handling and logging
- ✅ Webhook verification endpoint for WhatsApp setup
- ✅ Modular, production-ready code structure

## Prerequisites

- Python 3.8+
- A running Langflow instance (default: http://localhost:7860)
- A Langflow flow configured with:
  - A Chat Input component that accepts user messages
  - An LLM or other processing components
  - A Chat Output component that returns text responses
- WhatsApp Business API access (Cloud API)
  - Access Token
  - Phone Number ID
  - Webhook Verify Token

## Installation

1. **Clone or navigate to the gateway directory:**
   ```bash
   cd whatsapp_gateway
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp env.example .env
   # Edit .env with your actual values
   ```

## Configuration

### Environment Variables

Create a `.env` file in the `whatsapp_gateway` directory with the following variables:

#### Langflow Configuration
- `LANGFLOW_BASE_URL`: Base URL of your Langflow instance (default: `http://localhost:7860`)
- `LANGFLOW_API_KEY`: Your Langflow API key (optional if Langflow doesn't require auth)
- `LANGFLOW_FLOW_ID`: The ID or endpoint name of the flow to run

#### WhatsApp Cloud API Configuration
- `WA_ACCESS_TOKEN`: Your WhatsApp Cloud API access token
- `WA_PHONE_NUMBER_ID`: Your WhatsApp Business Phone Number ID
- `WA_VERIFY_TOKEN`: A token for webhook verification (you'll set this in WhatsApp's webhook config)

#### Server Configuration
- `PORT`: Port to run the gateway service on (default: `8000`)

### Getting Your Langflow Flow ID

1. Open your Langflow instance in a browser
2. Navigate to the flow you want to use
3. Click on the flow's **API access** pane (or check the flow's URL)
4. Copy the Flow ID or endpoint name
5. Set it as `LANGFLOW_FLOW_ID` in your `.env` file

### Setting Up Your Langflow Flow

Your Langflow flow should:
- Have a **Chat Input** component (or Text Input) that receives `input_value`
- Process the input through LLM/tools/etc.
- Have a **Chat Output** component (or Text Output) that returns the response

The gateway will call Langflow with:
```json
{
  "input_value": "<user message from WhatsApp>",
  "input_type": "chat",
  "output_type": "chat"
}
```

Langflow should return a response with the text in the output component.

## Running the Service

### Development Mode

```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

The service will start on `http://localhost:8000` (or your configured PORT).

## WhatsApp Webhook Configuration

### 1. Expose Your Gateway (for local development, use ngrok or similar)

```bash
ngrok http 8000
```

This will give you a public URL like `https://abc123.ngrok.io`

### 2. Configure Webhook in WhatsApp Cloud API

1. Go to [Meta for Developers](https://developers.facebook.com/)
2. Navigate to your WhatsApp app
3. Go to **Configuration** → **Webhooks**
4. Click **Edit** or **Add webhook**
5. Set the **Callback URL** to: `https://your-domain.com/webhook/whatsapp`
6. Set the **Verify token** to match your `WA_VERIFY_TOKEN` environment variable
7. Subscribe to the `messages` field

### 3. Webhook Verification

WhatsApp will call `/webhook/whatsapp/verify` to verify your webhook. The gateway handles this automatically using your `WA_VERIFY_TOKEN`.

## API Endpoints

### `POST /webhook/whatsapp`
Receives webhooks from WhatsApp Cloud API and processes messages.

**Request:** WhatsApp webhook payload

**Response:**
```json
{
  "status": "ok"
}
```

### `GET /webhook/whatsapp/verify`
Webhook verification endpoint for WhatsApp setup.

**Query Parameters:**
- `mode`: Should be "subscribe"
- `token`: Should match `WA_VERIFY_TOKEN`
- `challenge`: Challenge string from WhatsApp

**Response:** The challenge value (integer)

### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

### `GET /`
Root endpoint with service info.

**Response:**
```json
{
  "status": "ok",
  "service": "whatsapp-gateway",
  "version": "1.0.0"
}
```

## Message Flow

### Incoming WhatsApp Message

1. User sends a message on WhatsApp
2. WhatsApp Cloud API sends webhook to `/webhook/whatsapp`
3. Gateway extracts the message text and user ID
4. Gateway calls Langflow API: `POST /api/v1/run/{flow_id}`
5. Langflow processes the message and returns a response
6. Gateway extracts the response text from Langflow's output
7. Gateway sends the response back to WhatsApp via Cloud API
8. User receives the response on WhatsApp

### Template Messages (Future Extension)

The gateway is designed to support template messages. If Langflow returns a structured response like:

```json
{
  "type": "template",
  "template_name": "order_update_v1",
  "params": ["Salamath", "12345", "Shipped"],
  "language_code": "en_US"
}
```

The gateway will automatically detect this and send a WhatsApp template message instead of plain text.

For now, the gateway sends plain text responses. To enable template support, ensure your Langflow flow returns the structured format above.

## Error Handling

- **Invalid webhook payloads**: Logged and return 200 to prevent WhatsApp retries
- **Langflow API errors**: Logged and error message sent to user
- **WhatsApp API errors**: Logged and retried (if applicable)
- **Network errors**: Logged with full stack traces

All errors are logged with appropriate levels (ERROR, WARNING, INFO).

## Logging

The service uses Python's standard logging module. Logs include:
- Incoming webhook payloads
- Langflow API requests and responses
- WhatsApp API requests and responses
- Errors with full stack traces

Log level can be adjusted in `main.py`:
```python
logging.basicConfig(level=logging.INFO)  # Change to DEBUG for more detail
```

## Development

### Project Structure

```
whatsapp_gateway/
├── main.py              # FastAPI application and webhook endpoints
├── langflow_client.py   # Client for calling Langflow API
├── whatsapp_client.py   # Client for sending messages to WhatsApp
├── models.py            # Pydantic models for data validation
├── requirements.txt     # Python dependencies
├── env.example          # Example environment variables
└── README.md           # This file
```

### Adding New Features

The code is modular and extensible:

- **New message types**: Extend `WhatsAppMessage` in `models.py`
- **Template messages**: Already supported via `build_message()` in `whatsapp_client.py`
- **Custom Langflow inputs**: Modify `run_flow()` in `langflow_client.py`
- **Response parsing**: Extend `extract_response()` in `langflow_client.py`

## Troubleshooting

### Gateway not receiving webhooks
- Check that your webhook URL is publicly accessible
- Verify webhook is configured correctly in WhatsApp Cloud API
- Check that `WA_VERIFY_TOKEN` matches in both places
- Check gateway logs for verification attempts

### Langflow not responding
- Verify `LANGFLOW_BASE_URL` is correct and accessible
- Check that `LANGFLOW_FLOW_ID` is correct
- Verify Langflow API key if required
- Check Langflow logs for errors

### Messages not being sent to WhatsApp
- Verify `WA_ACCESS_TOKEN` is valid and not expired
- Check `WA_PHONE_NUMBER_ID` is correct
- Verify recipient phone numbers are in correct format (country code, no +)
- Check WhatsApp API rate limits

### Response extraction issues
- Check Langflow response structure in logs
- Modify `extract_response()` in `langflow_client.py` to match your flow's output format
- Ensure your Langflow flow has a Chat Output component

## Security Considerations

- **API Keys**: Never commit `.env` file to version control
- **Webhook Verification**: Always use a strong `WA_VERIFY_TOKEN`
- **HTTPS**: Use HTTPS in production (WhatsApp requires it)
- **Rate Limiting**: Consider adding rate limiting for production use
- **Authentication**: Add authentication to gateway endpoints if needed

## License

This gateway service is designed to work with Langflow and WhatsApp Cloud API. Ensure you comply with both services' terms of service.

## Support

For issues related to:
- **Langflow**: See [Langflow Documentation](https://docs.langflow.org/)
- **WhatsApp Cloud API**: See [WhatsApp Business API Documentation](https://developers.facebook.com/docs/whatsapp)
- **This Gateway**: Check logs and ensure all environment variables are set correctly


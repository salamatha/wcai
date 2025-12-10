# WhatsApp Gateway Service v2.0

A FastAPI service that acts as a bridge between WhatsApp Cloud API (and other social channels) and Langflow. Now includes a database-backed configuration system and admin UI.

## New Features in v2.0

- ✅ **Database-backed configuration** - No more .env files for credentials
- ✅ **Admin UI** - Web interface for managing channels, flows, and mappings
- ✅ **Multi-channel support** - Ready for WhatsApp, Facebook, Instagram, Web
- ✅ **User authentication** - JWT-based login system
- ✅ **Channel-Flow mappings** - Flexible routing with trigger types (default/keyword/template)
- ✅ **REST API** - Full CRUD API for all entities

## Architecture

```
WhatsApp Cloud API → Gateway Webhook → Database Lookup → Langflow API → Gateway → WhatsApp Cloud API
                                                              ↑
                                                         Admin UI (Config)
```

## Quick Start

### 1. Install Dependencies

```bash
cd whatsapp_gateway
pip install -r requirements.txt
```

### 2. Initialize Database

```bash
python init_db.py
```

This creates:
- Database tables
- Default admin user: `admin@example.com` / `admin123`

### 3. Start the Server

```bash
python main.py
```

The server will start on `http://localhost:8000`

### 4. Access Admin UI

Open your browser: `http://localhost:8000/static/index.html`

Login with:
- Email: `admin@example.com`
- Password: `admin123`

⚠️ **Change the default password after first login!**

## Configuration via Admin UI

### Step 1: Create a Channel

1. Go to **Channels** tab
2. Click **+ Add Channel**
3. Fill in:
   - **Name**: e.g., "My WhatsApp Business"
   - **Type**: Select "WhatsApp"
   - **Config** (JSON):
     ```json
     {
       "access_token": "YOUR_WHATSAPP_ACCESS_TOKEN",
       "phone_number_id": "YOUR_PHONE_NUMBER_ID",
       "verify_token": "YOUR_VERIFY_TOKEN",
       "langflow_api_key": "OPTIONAL_LANGFLOW_API_KEY"
     }
     ```
4. Click **Save**

### Step 2: Create a Flow

1. Go to **Flows** tab
2. Click **+ Add Flow**
3. Fill in:
   - **Name**: e.g., "Customer Support Bot"
   - **Langflow Flow ID**: Your Langflow flow ID (UUID)
   - **Langflow Base URL**: e.g., `http://localhost:7860`
   - **Description**: Optional description
4. Click **Save**

### Step 3: Create a Mapping

1. Go to **Mappings** tab
2. Click **+ Add Mapping**
3. Fill in:
   - **Channel**: Select the channel you created
   - **Flow**: Select the flow you created
   - **Trigger Type**: "default" (for now)
   - **Priority**: 0 (higher = checked first)
4. Click **Save**

### Step 4: Configure WhatsApp Webhook

In Meta for Developers:
- Webhook URL: `https://your-domain.com/webhook/whatsapp`
- Verify Token: The same token you used in Channel config

## Database Schema

### User
- `id`, `email`, `password_hash`, `role`, `is_active`, `created_at`

### Channel
- `id`, `name`, `type` (whatsapp/facebook/instagram/web), `config` (JSON), `is_active`, `created_at`, `updated_at`

### Flow
- `id`, `name`, `langflow_flow_id`, `langflow_base_url`, `description`, `is_active`, `created_at`, `updated_at`

### ChannelFlowMapping
- `id`, `channel_id`, `flow_id`, `trigger_type` (default/keyword/template), `trigger_value`, `priority`, `is_active`, `created_at`

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user info

### Channels
- `GET /api/channels` - List all channels
- `POST /api/channels` - Create channel
- `GET /api/channels/{id}` - Get channel
- `PUT /api/channels/{id}` - Update channel
- `DELETE /api/channels/{id}` - Delete channel

### Flows
- `GET /api/flows` - List all flows
- `POST /api/flows` - Create flow
- `GET /api/flows/{id}` - Get flow
- `PUT /api/flows/{id}` - Update flow
- `DELETE /api/flows/{id}` - Delete flow

### Mappings
- `GET /api/channel-mappings` - List all mappings
- `POST /api/channel-mappings` - Create mapping
- `GET /api/channel-mappings/{id}` - Get mapping
- `PUT /api/channel-mappings/{id}` - Update mapping
- `DELETE /api/channel-mappings/{id}` - Delete mapping

### Webhooks (Public)
- `GET /webhook/whatsapp` - Webhook verification
- `POST /webhook/whatsapp` - Receive WhatsApp messages

## Environment Variables

Only basic app config needs env vars now:

```env
# Optional - defaults shown
PORT=8000
DATABASE_URL=sqlite:///./gateway.db
JWT_SECRET_KEY=your-secret-key-change-in-production
DEFAULT_ADMIN_EMAIL=admin@example.com
DEFAULT_ADMIN_PASSWORD=admin123
```

## Migration from v1.0

If you were using v1.0 with .env files:

1. Start the new server
2. Access Admin UI
3. Create a Channel with your old WhatsApp credentials
4. Create a Flow with your old Langflow config
5. Create a Mapping to connect them
6. Remove old env vars (they're no longer needed)

## Security Notes

- Change default admin password immediately
- Set a strong `JWT_SECRET_KEY` in production
- Use HTTPS in production
- Restrict CORS origins in production
- Consider adding rate limiting

## Troubleshooting

### Can't login
- Check default credentials: `admin@example.com` / `admin123`
- Run `python init_db.py` to recreate admin user

### Webhook not working
- Verify channel config has correct `phone_number_id` and `verify_token`
- Check webhook URL in Meta for Developers matches your server
- Check server logs for errors

### Messages not routing
- Verify mapping exists with `trigger_type="default"`
- Check channel and flow are both `is_active=true`
- Verify `phone_number_id` in webhook matches channel config

## Future Enhancements

- [ ] Keyword-based routing (trigger_type="keyword")
- [ ] Template-based routing (trigger_type="template")
- [ ] Facebook Messenger support
- [ ] Instagram DM support
- [ ] Web chat widget
- [ ] Analytics dashboard
- [ ] Message history/logs
- [ ] Multi-user roles and permissions

## License

MIT


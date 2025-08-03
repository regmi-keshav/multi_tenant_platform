# Multi-Tenant Platform

This project implements a scalable multi-tenant platform with role-based access control, centralized logging, and resilience via circuit breaker middleware. It includes:

- Multi-Tenant Invitation System
- Permission-Aware Endpoint Decorators
- Centralized Logging with Grafana Loki
- Circuit Breaker Middleware for failing external services

---


### Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/regmi-keshav/multi_tenant_platform.git
cd multi_tenant_platform
```

---

### 2. Set Up Virtual Environment

```bash
python3 -m venv env
source env/bin/activate  # On Windows: .\env\Scripts\activate
```

---

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Multi-Tenant Invitation System

This module implements a secure, token-based invitation flow for onboarding users into a multi-tenant platform with role-based access.

Each tenant represents an isolated organization with its own users and permissions. Only tenant admins can invite new users to join their tenant with specific roles (e.g., `viewer`, `editor`, `admin`).

###  Features:

* **Tenant Registration:** Users can register a new tenant. The creator becomes the **tenant admin** by default.
* **Role-Based Invitations:** Tenant admins can invite others by email and assign a role.
* **Tokenized Invitations:** Each invitation includes a **unique UUID token** and a 7-day expiry time.
* **Secure Invitation Acceptance:** Invitees sign up via the token-based endpoint. They choose a username and password.
* **Invitation Cancellation:** Admins can cancel invitations before they're accepted.
* **Invitation Expiry Management:**

  * Expired invitations are automatically marked using a custom Django management command.

---

### Access Control

All sensitive endpoints in this system are protected with **JWT-based authentication** and **role-based authorization**.

**Invitation routes:**

* Require valid `access_token` via the `Authorization` header.
* Only **tenant admins** can:

  * Create new invitations
  * Cancel invitations
  * Manage users within their tenant

The **accept invitation** route is publicly accessible for users to set up their account (username and password) via the link.

Other roles like `viewer` or `editor` have restricted access, enforced through a structured permission system.

---

### Fine-Grained Permission Enforcement via Decorator for RBAC

A custom permission decorator provides declarative, reusable enforcement:

```python
@check_permission(product_id="invitation", feature="core", permission="read")
```

This checks for access based on:

* The user's role within the tenant
* Feature-specific access tied to a product
* The required permission type (`read`, `write`, etc.)

#### How It Works

1. **User & Tenant Context Extraction**

   * Extracts the authenticated user (via JWT)
   * Determines tenant context
   * Retrieves the user’s role (e.g., admin, editor, viewer)

2. **Role-Permission Mapping Check**

   Permissions are configured like:

   ```json
   {
     "admin": {
       "dashboard": ["read", "write"],
       "invitations": ["create", "cancel"]
     },
     "viewer": {
       "dashboard": ["read"]
     }
   }
   ```

3. **Access Decision**
   If the user's role lacks the required permission, access is denied with for e.g. HTTP 403 Forbidden or 401 Unauthorized:

   ```json
   {
     "detail": "You do not have permission to perform this action."
   }
   ```

This decorator keeps view logic clean while enforcing robust, declarative access control at the endpoint level.

---

## Postman Testing Guide – Multi-Tenant Invitation System

This guide through the step-by-step testing process for the multi-tenant invitation system using **JWT authentication**, **tenant-aware routing**, and **role-based permissions**.

---

### 1. **Register a New User (Sign Up)**

**Endpoint:** `POST /api/auth/register/`
**Purpose:** Registers a new user who can later create a tenant or accept an invitation.

**Request Body:**

```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "Password@1"
}
```

**Expected Response:**

* `HTTP 201 Created`
* User details (excluding password)

---

### 2. **Login to Get JWT Token**

**Endpoint:** `POST /api/auth/login/`
**Purpose:** Logs in the user to receive `access` and `refresh` tokens.

**Request Body:**

```json
{
  "username": "alice",
  "password": "Password@1"
}
```

**Expected Response:**

```json
{
  "access": "<JWT_ACCESS_TOKEN>",
  "refresh": "<JWT_REFRESH_TOKEN>"
}
```

#### 🔁 To refresh your access token:
  `POST /api/auth/token/refresh/` with:

```json
{
  "refresh": "<JWT_REFRESH_TOKEN>"
}
```

---

### 3. **Create a Tenant** : Creator Becomes Tenant Admin by default
**Endpoint:** `POST /api/auth/tenants/register`
**Headers:**
`Authorization: Bearer <JWT_ACCESS_TOKEN>`

**Request Body:**

```json
{
  "name": "Apple Inc."
}
```

**Expected Response:**

* `HTTP 201 Created`
* Tenant object with `id` and `name`
* This user becomes the **admin** of the tenant

---

### 4. **Create Invitation (Admin Only)**

**Endpoint:** `POST /api/invitations/`
**Headers:**
`Authorization: Bearer <JWT_ACCESS_TOKEN>`

**Request Body:**

```json
{
  "tenant": <TENANT_ID>,
  "email": "bob@example.com",
  "name": "Bob Example",
  "role": "viewer"
}
```

👥 Roles can be: `"admin"`, `"editor"`, `"viewer"`

**Expected Response:**

```json
{
  "id": 1,
  "email": "bob@example.com",
  "status": "PENDING",
  "token": "<INVITATION_TOKEN>"
}
```

---

### Email Notification Sent to Invitee

Upon successful creation, the system sends an email to the invitee (`bob@example.com`) using the provided name and role. The email includes a secure invitation link and relevant details:

#### Example Email:

```
Subject: You're invited to join our platform

Hi Bob Example,

You have been invited to join [Tenant Name].

Your assigned role will be: Viewer.

Please click the link below to accept your invitation and set your password:
http://127.0.0.1:8000/api/invitations/accept/3be78752-24a8-4ea4-848c-811d236d37a3/

This link expires on 2025-08-10 23:59:59.

If you did not expect this invitation, please ignore this email.

Best regards,  
Your Team
```

This email is automatically generated and sent via the configured email backend (`send_mail`), ensuring the invitation flow is seamless for end users.

---

### 5. **Accept Invitation (Invitee Joins Tenant)**

**Endpoint:**
`POST /api/invitations/accept/<invitation_token>/`

**Request Body:**

```json
{
  "username": "bob",
  "password": "BobStrongPassword!"
}
```

**Expected Response:**

* `HTTP 200 OK`
* Success message and user details

DB Changes:

* User created (`bob@example.com`)
* Linked to the same tenant as inviter with role `viewer`

---

### 6. **Cancel Invitation (Admin Only)**

**Endpoint:**
`POST /api/invitations/cancel/<invitation_id>/`
**Headers:**
`Authorization: Bearer <JWT_ACCESS_TOKEN>`

**Request Body:**

```json
{
  "tenant": <TENANT_ID>
}
```

**Expected Response:**

* `HTTP 200 OK`
* Message:

```json
{
  "message": "Invitation cancelled successfully."
}
```

🔄 Status in DB changes to: `"CANCELLED"`

---

### 7. **Unauthorized Access Scenarios**

| Action                    | Attempted By | Expected Response |
| ------------------------- | ------------ | ----------------- |
| Create Invitation         | Non-admin    | `403 Forbidden`   |
| Cancel Invitation         | Non-admin    | `403 Forbidden`   |
| Accept with invalid token | Anyone       | `400/404` Error   |

---

## Centralized Logging with Docker + Loki + Promtail

We containerize **Grafana**, **Loki**, and **Promtail** using Docker Compose, so logs from the Django app can be shipped and monitored in real time.

---

###  Directory Layout

```
monitoring/
├── docker-compose.yml
├── promtail-config.yaml
└── loki-config.yaml
```

---

### 1. `docker-compose.yml`

```yaml
version: '3.7'

services:
  loki:
    image: grafana/loki:2.8.2
    container_name: loki
    ports:
      - "3100:3100"
    command: -config.file=/etc/loki/local-config.yaml
    volumes:
      - ./loki-config.yaml:/etc/loki/local-config.yaml
      - ./loki_data/chunks:/loki/chunks
      - ./loki_data/index:/loki/index
      - ./loki_data/cache:/loki/cache
      - ./loki_data/wal:/wal
    restart: unless-stopped

  promtail:
    image: grafana/promtail:2.8.2
    container_name: promtail
    command: -config.file=/etc/promtail/promtail-config.yaml
    volumes:
      - ../logs:/var/log/myapp     # Your external logs directory
      - ./promtail-config.yaml:/etc/promtail/promtail-config.yaml
    restart: unless-stopped

  grafana:
    image: grafana/grafana:9.3.6
    container_name: grafana
    depends_on:
      - loki
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana-storage:/var/lib/grafana
    restart: unless-stopped

volumes:
  grafana-storage:
```

---

###  2. `loki-config.yaml`

```yaml
auth_enabled: false

server:
  http_listen_port: 3100
  grpc_listen_port: 9095

ingester:
  lifecycler:
    ring:
      kvstore:
        store: inmemory
      replication_factor: 1
  chunk_idle_period: 5m
  chunk_retain_period: 30s
  max_transfer_retries: 0

schema_config:
  configs:
    - from: 2022-01-01
      store: boltdb-shipper
      object_store: filesystem
      schema: v11
      index:
        prefix: index_
        period: 24h

storage_config:
  boltdb_shipper:
    active_index_directory: /loki/index
    cache_location: /loki/cache
    shared_store: filesystem

  filesystem:
    directory: /loki/chunks

compactor:
  working_directory: /loki/compactor
  shared_store: filesystem

limits_config:
  enforce_metric_name: false
  reject_old_samples: true
  reject_old_samples_max_age: 168h

chunk_store_config:
  max_look_back_period: 0s

table_manager:
  retention_deletes_enabled: true
  retention_period: 744h
```

---

### 3. `promtail-config.yaml`

```yaml
server:
  http_listen_port: 9080
  grpc_listen_port: 0

positions:
  filename: /tmp/positions.yaml

clients:
  - url: http://loki:3100/loki/api/v1/push

scrape_configs:
  - job_name: tenant_platform_logs
    static_configs:
      - targets:
          - localhost
        labels:
          job: tenant_platform
          __path__: /var/log/myapp/app.log 
    pipeline_stages:
      - json:
          expressions:
            level: levelname   
            service: service
            trace_id: trace_id
            status_code: status_code
      - labels:
          level:
          service:
          trace_id:
```

 Make sure your Django logs (from `/var/log/myapp/django.log`) are **mounted correctly** into the container using the volume path in `docker-compose.yml`.

---

#### How to Run

```bash
cd logging/
docker-compose up -d
```

* Loki is available at: `http://localhost:3100`
* Grafana is available at: `http://localhost:3000`
* Default Grafana credentials:
  **Username:** `admin`
  **Password:** `admin`

  >  You can configure Grafana login and dashboards as needed.

---

###  Verifying

1. Visit `http://localhost:3000`
2. Add **Loki** as a data source.

   * URL: `http://loki:3100`
3. Go to **Explore**, select your data source
4. Run query: `{job="django"}` to view your log entries

---


## Circuit Breaker in Django Middleware

**Goal**

To prevent a Django application from repeatedly calling a failing external service (e.g., Stripe, Auth, Billing APIs) by implementing a **Circuit Breaker** mechanism using Django middleware and caching.

---
Here, it have:
* **Custom Middleware** to monitor outgoing service failures.
* **Circuit Breaker Logic** to track failure counts and block calls after thresholds.
* Automatically opens the circuit (blocks requests) after **3 failures within 1 minute**.
* **Circuit remains open for 2 minutes** before allowing traffic again.
* **Django Cache or Redis** for failure count and circuit state persistence.
* **Logging** of circuit transitions and blocked request attempts.
* **Real external service integration** with Stripe API (or simulated failure).



### How It Works

| **State**    | **Trigger Condition**                  | **Behavior**                     |
|--------------|----------------------------------------|----------------------------------|
| `CLOSED`     | Fewer than 3 failures in 1 minute      | Requests are allowed             |
| `OPEN`       | 3 or more failures within 60 seconds   | All requests are blocked for 2 minutes |
| `HALF-OPEN`  | After cooldown period (optional)       | One request is allowed to test   |



### Middleware Responsibility

The middleware (`ExternalServiceCircuitBreakerMiddleware`) intercepts requests **before views are called** and blocks them if the circuit is open for the requested domain.

---

####  Configure `.env` For API Key

```env
STRIPE_API_KEY=sk_test_...
```

---

###  Testing the Circuit Breaker

```bash
curl -X POST http://localhost:8000/api/circuit-breaker/charge/
```

* After 3 simulated failures, the middleware will block further requests with:

  ```json
  {
    "detail": "Stripe service is temporarily unavailable due to repeated failures. Circuit is open."
  }
  ```



###  Redis Setup

To use Redis for caching, add these in `settings.py`:

```python
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/1",
        ...
    }
}
```

**Install `django-redis`:**

```bash
pip install django-redis
````

---

### 4. **Logging Samples**

Include example logs that are printed when the circuit state changes:

```markdown
### Example Logs
[INFO] Circuit opened for domain: stripe.com due to repeated failures.
[INFO] Request to stripe.com blocked (circuit open).
[INFO] Circuit reset for domain: stripe.com
```

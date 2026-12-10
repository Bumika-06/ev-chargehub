# API conventions (to be agreed by Members 1, 2 and 3)

Base URL in development: `http://127.0.0.1:5000/api`
Requests with a body send JSON (`Content-Type: application/json`).

## Success
```json
{ "success": true, "data": { } }
```

## Error
```json
{ "success": false, "error": { "code": "NOT_FOUND", "message": "Readable message" } }
```
React code should check `error.code` and may show `error.message` to the user.

| Status | code | When |
|---|---|---|
| 404 | NOT_FOUND | URL or record does not exist |
| 405 | METHOD_NOT_ALLOWED | Wrong HTTP method |
| 500 | INTERNAL_SERVER_ERROR | Unexpected server error |
| 503 | DATABASE_UNAVAILABLE | Server cannot connect to MySQL |

## GET /api/health
Checks that the server is running and can reach the database. No login needed.

Request body: none

Response 200:
```json
{ "success": true, "data": { "status": "ok", "database": "connected" } }
```
Errors: 503 `DATABASE_UNAVAILABLE`

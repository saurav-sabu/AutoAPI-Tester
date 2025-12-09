## POSITIVE TEST SCENARIOS

### GET /users
1. **Valid pagination**
   - endpoint: /users
   - method: GET
   - params: page=1, limit=10
   - expected_status: 200
   - expected_behavior: Returns first page with 10 users

### GET /users/{userId}
1. **Valid user ID**
   - endpoint: /users/123
   - method: GET
   - expected_status: 200
   - expected_behavior: Returns details for user 123

### POST /users
1. **Valid user creation**
   - endpoint: /users
   - method: POST
   - headers: {"X-Admin-Token": "valid_token"}
   - body: {"name": "John Doe", "email": "john@example.com", "age": 30}
   - expected_status: 201
   - expected_behavior: Creates new user with full data

### POST /login
1. **Valid login**
   - endpoint: /login
   - method: POST
   - body: {"email": "user@example.com", "password": "validpass"}
   - expected_status: 200
   - expected_behavior: Returns authentication token

## NEGATIVE TEST SCENARIOS

### GET /users
1. **Invalid page parameter**
   - endpoint: /users
   - method: GET
   - params: page=no, limit=10
   - expected_status: 400
   - expected_behavior: Rejects non-integer page value

### POST /users
1. **Missing admin token**
   - endpoint: /users
   - method: POST
   - body: {"name": "Test", "email": "test@example.com"}
   - expected_status: 401
   - expected_behavior: Rejected due to missing X-Admin-Token

2. **Missing required fields**
   - endpoint: /users
   - method: POST
   - headers: {"X-Admin-Token": "valid_token"}
   - body: {"name": "Test"}
   - expected_status: 400
   - expected_behavior: Rejects request missing email

3. **Invalid email format**
   - endpoint: /users
   - method: POST
   - headers: {"X-Admin-Token": "valid_token"}
   - body: {"name": "Test", "email": "bad-email", "age": 10}
   - expected_status: 400
   - expected_behavior: Validates email format

### POST /login
1. **Missing credentials**
   - endpoint: /login
   - method: POST
   - body: {"password": "123456"}
   - expected_status: 400
   - expected_behavior: Rejects request missing email

2. **Invalid data types**
   - endpoint: /login
   - method: POST
   - body: {"email": 123, "password": "pass"}
   - expected_status: 400
   - expected_behavior: Validates email as string
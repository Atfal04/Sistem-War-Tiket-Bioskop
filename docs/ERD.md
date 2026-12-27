# ERD
```mermaid
erDiagram
  audit_logs {
    Integer id PK
    String ip_address
    String endpoint
    Integer status_code
    DateTime created_at
  }
  cinemas {
    Integer id PK
    String name
  }
  films {
    Integer id PK
    String title
    String genre
    Integer duration
    Integer price
    String status
    Text cast_names
    String director
    Double rating
    String age
    Text synopsis
    String poster
  }
  users {
    Integer id PK
    String name
    String email
    String password_hash
    String role
  }
  film_cinemas {
    Integer film_id PK
    Integer cinema_id PK
  }
  films ||--o{ film_cinemas : film_id
  cinemas ||--o{ film_cinemas : cinema_id
  film_times {
    Integer film_id PK
    String time PK
  }
  films ||--o{ film_times : film_id
  reviews {
    Integer id PK
    Integer user_id FK
    Integer film_id FK
    Text content
    String grade
    Double similarity_score
    Text notes
    Boolean is_fallback
  }
  films ||--o{ reviews : film_id
  users ||--o{ reviews : user_id
  studios {
    Integer id PK
    Integer cinema_id FK
    String name
    Integer rows
    Integer cols
  }
  cinemas ||--o{ studios : cinema_id
  film_studios {
    Integer film_id PK
    Integer studio_id PK
  }
  films ||--o{ film_studios : film_id
  studios ||--o{ film_studios : studio_id
  schedules {
    Integer id PK
    Integer film_id FK
    Integer cinema_id FK
    Integer studio_id FK
    Date date
    String time
  }
  films ||--o{ schedules : film_id
  studios ||--o{ schedules : studio_id
  cinemas ||--o{ schedules : cinema_id
  bookings {
    Integer id PK
    String token
    Integer user_id FK
    Integer schedule_id FK
    Integer total
    DateTime created_at
  }
  users ||--o{ bookings : user_id
  schedules ||--o{ bookings : schedule_id
  booking_seats {
    Integer id PK
    Integer booking_id FK
    Integer schedule_id FK
    String seat
  }
  schedules ||--o{ booking_seats : schedule_id
  bookings ||--o{ booking_seats : booking_id
  payments {
    Integer id PK
    Integer booking_id FK
    String method
    String reference
    Integer amount
  }
  bookings ||--o{ payments : booking_id
```
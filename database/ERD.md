# ER Diagram для Блога

```mermaid
erDiagram
    users {
        integer id PK
        varchar email UK
        varchar login UK  
        varchar password_hash
        timestamp created_at
        timestamp updated_at
    }
    
    categories {
        integer id PK
        varchar name UK
        varchar slug UK
        timestamp created_at
    }
    
    posts {
        integer id PK
        integer author_id FK
        varchar title
        text content
        timestamp created_at
        timestamp updated_at
    }
    
    comments {
        integer id PK
        integer post_id FK
        integer user_id FK
        text content
        timestamp created_at
        timestamp updated_at
    }
    
    likes {
        integer post_id PK,FK
        integer user_id PK,FK
        timestamp created_at
    }
    
    favorites {
        integer user_id PK,FK
        integer post_id PK,FK
        timestamp created_at
    }
    
    subscriptions {
        integer subscriber_id PK,FK
        integer target_user_id PK,FK
        timestamp created_at
    }
    
    post_categories {
        integer post_id PK,FK
        integer category_id PK,FK
    }

    users ||--o{ posts : "автор"
    users ||--o{ comments : "автор"
    users ||--o{ likes : "лайкнул"
    users ||--o{ favorites : "добавил в избранное"
    users ||--o{ subscriptions : "подписчик"
    users ||--o{ subscriptions : "автор на которого подписались"
    posts ||--o{ comments : "имеет"
    posts ||--o{ likes : "имеет"
    posts }o--o{ categories : "принадлежит к"
```
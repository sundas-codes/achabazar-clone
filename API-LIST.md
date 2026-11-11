# Backend API List

Base URL (apne computer par): `http://127.0.0.1:8000`

Sab URLs `GET` hain (sirf data dekhne ke liye). Images ke poore links (`http://127.0.0.1:8000/media/...`) khud aate hain, seedha `<img src>` me laga sakte ho.

## Categories

| URL | Kya deta hai |
|---|---|
| `/api/categories/` | Sirf 10 main categories, har ek ke andar `subcategories` ki list |
| `/api/categories/<id>/` | Ek category ka data (main ya sub) |

Misaal jawab (`/api/categories/`):

```json
{
  "id": 8,
  "name": "Milk & Dairy",
  "parent": null,
  "image": "http://127.0.0.1:8000/media/categories/milk-dairy.jpg",
  "is_featured": false,
  "subcategories": [
    { "id": 31, "name": "Butter & Ghee", "image": "..." }
  ]
}
```

## Products

| URL | Kya deta hai |
|---|---|
| `/api/products/` | Saare products |
| `/api/products/<id>/` | Ek product |
| `/api/products/?category=<id>` | Kisi category ke products (main category ho to us ki saari subcategories ke bhi) |
| `/api/products/?featured=true` | Sirf featured products (home page ke liye) |
| `/api/products/?search=milk` | Naam, category ya description me lafz dhoondo |

Filters aik saath bhi lag sakte hain, jaise `/api/products/?category=3&featured=true`.

Misaal jawab (ek product):

```json
{
  "id": 18,
  "name": "Chocolate Cones (6 pack)",
  "category": 32,
  "description": "Chocolate ice cream cones",
  "price": "420.00",
  "discount_price": null,
  "stock": 25,
  "image": "http://127.0.0.1:8000/media/products/chocolate-cones.jpg",
  "is_featured": false
}
```

Note: `price` aur `discount_price` text me aate hain (`"420.00"`), `discount_price` khali ho to `null`.





## Auth (register aur login)

Dono `POST` hain (data bhejna hota hai). Body JSON me bhejo.

| URL | Kaam | Body me kya bhejna hai |
|---|---|---|
| `/api/auth/register/` | Naya account banana | `username`, `email`, `password` |
| `/api/auth/login/` | Login karna | `username`, `password` |

Username me **space nahi** chalta (sirf huroof, number aur `@ . + - _`). Password kam az kam 6 akshar.

Register ka jawab (`201 Created`):

```json
{
  "user": { "id": 2, "username": "sundas_tariq", "email": "sundas@example.com" },
  "token": "93c0c835483f098b1d6e0cb85227dbbc38c6aa..."
}
```

Login ka jawab (`200 OK`):

```json
{ "token": "93c0c835483f098b1d6e0cb85227dbbc38c6aa..." }
```

Galat password par login `400` deta hai:

```json
{ "non_field_errors": ["Unable to log in with provided credentials."] }
```

### Token kaise istemal karna hai

Login ke baad token ko save rakho (jaise `localStorage` me), aur aage jin API ko login chahiye (jaise cart/orders, jab banengi) un ki **har request ke header me** ye bhejo:

```
Authorization: Token 93c0c835483f098b1d6e0cb85227dbbc38c6aa...
```

## Categories

| URL | Kya deta hai |
|---|---|
| `/api/categories/` | Sirf main categories (10), har ek ke andar `subcategories` ki list |
| `/api/categories/?featured=true` | Sirf wo main categories jo admin me "featured" hain (home page ke liye) |
| `/api/categories/<slug>/` | Ek category (main ya sub) **slug** se, jaise `/api/categories/milk-dairy/` |

Slug URL ke liye chhota naam hai (`milk-dairy`, `fresh-fruits`). Category ka link `/category/<slug>` isi se banao. Main categories id ke hisaab se tarteeb me aati hain.

Misaal jawab (`/api/categories/`):

```json
{
  "id": 8,
  "name": "Milk & Dairy",
  "slug": "milk-dairy",
  "parent": null,
  "image": "http://127.0.0.1:8000/media/categories/milk-dairy.jpg",
  "is_featured": true,
  "subcategories": [
    { "id": 31, "name": "Butter & Ghee", "slug": "butter-ghee", "image": "..." }
  ]
}
```

Note: `image` khali (`null`) ho sakti hai, us waqt placeholder dikhao. Kisi category ke products ke liye us ki `id` se `/api/products/?category=<id>` use karo.


## Products

| URL | Kaam |
|---|---|
| `/api/products/` | Saare products |
| `/api/products/?category=<id>` | Category ke products (main category ki id do to uski subcategories ke bhi aate hain) |
| `/api/products/?featured=true` | Sirf featured products |
| `/api/products/?search=<text>` | Naam, category ya description me dhoondo |
| `/api/products/?limit=<number>` | Sirf itne products do (jaise `?category=7&limit=10`) |
| `/api/products/<id>/` | Ek product ki detail |

Filters ko saath bhi laga sakte ho: `/api/products/?category=7&limit=10`

### Product ke fields

| Field | Matlab |
|---|---|
| `price` | Asli price |
| `discount_price` | Sale wali price (`null` agar discount nahi) |
| `final_price` | Customer ko jo dena hai (discount ho to wo, warna `price`) |
| `discount_percent` | Kitne % sasta (discount na ho to `0`) |
| `rating` | 0 se 5 tak, jaise `4.5` |
| `reviews_count` | Kitne reviews hain |
| `image` | Poora URL, jaise `http://127.0.0.1:8000/media/products/banana.jpg` |

`price`, `final_price`, `rating` number me aate hain, text me nahi.

```json
{
  "id": 4,
  "name": "Brown Bread 450g",
  "category": 39,
  "description": "Healthy whole wheat bread",
  "price": 200.0,
  "discount_price": 180.0,
  "final_price": 180.0,
  "discount_percent": 10,
  "stock": 25,
  "image": "http://127.0.0.1:8000/media/products/brown-bread.jpg",
  "is_featured": false,
  "rating": 4.5,
  "reviews_count": 8
}
```
### Frontend ke ShopProduct se mapping

| Frontend | Backend |
|---|---|
| `price` | `final_price` |
| `originalPrice` | `price` (sirf jab `discount_percent > 0`) |
| `discount` | `discount_percent` |
| `rating` | `rating` |
| `reviews` | `reviews_count` |


## Orders

| URL | Method | Kaam |
|---|---|---|
| `/api/orders/` | `POST` | Naya order (guest ya login wala) |
| `/api/orders/` | `GET` | Login user ke apne orders (token zaroori) |

### POST `/api/orders/`

Header (optional): `Authorization: Token <key>`. Token ho to order us user ka banta hai, warna guest.

```json
{
  "customer": {
    "fullName": "Sania",
    "phone": "03001234567",
    "email": "test@gmail.com",
    "address": "House 1, Street 2",
    "city": "Lahore"
  },
  "payment": "cod",
  "items": [
    { "id": 2, "quantity": 2 },
    { "id": 4, "quantity": 1 }
  ]
}
```

- `payment`: `cod` ya `card`
- `items` me sirf product `id` aur `quantity`. Price aur total **server** khud database se nikalta hai.
- Jawab (`201`): `{ "id": "AB-1", "date": "...", "total": 540.0, "status": "pending" }`
- Galat product id par `404`: `{ "message": "Product 99999 not found" }`
- Galat data par `400`

### GET `/api/orders/`

Token ke baghair `401`: `{ "message": "Login required" }`. Token ho to us user ke orders, naye pehle, har order me `items` bhi.
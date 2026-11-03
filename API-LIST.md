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

## Aane wali APIs (abhi nahi bani)

- Register / Login
- Orders (Cash on Delivery)
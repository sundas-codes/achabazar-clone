# Backend API List

Base URL (apne computer par): `http://127.0.0.1:8000`

Zyada tar URLs `GET` hain (data dekhne ke liye). Auth aur Orders me `POST` bhi hai (data bhejne ke liye). Images ke poore links (`http://127.0.0.1:8000/media/...`) khud aate hain, seedha `<img src>` me laga sakte ho.

## Auth (register aur login)

Sab `POST` hain (data bhejna hota hai). Body JSON me bhejo.

| URL | Kaam | Body me kya bhejna hai |
|---|---|---|
| `/api/auth/register/` | Naya account banana | `username`, `email`, `password` |
| `/api/auth/login/` | Login karna | `username`, `password` |
| `/api/auth/google/` | Google se login | `credential` |

Username me **space nahi** chalta (sirf huroof, number aur `@ . + - _`). Password kam az kam 6 akshar. `email` **zaroori** hai: khali chhoda to `400` (`{ "email": ["This field may not be blank."] }`), aur wahi email pehle se registered ho to `This email is already registered`.

Register ka jawab (`201 Created`):

```json
{
  "user": { "id": 2, "username": "sundas_tariq", "email": "sundas@example.com" },
  "token": "93c0c835483f098b1d6e0cb85227dbbc38c6aa..."
}
```

Login ka jawab (`200 OK`):

```json
{
  "token": "93c0c835483f098b1d6e0cb85227dbbc38c6aa...",
  "user": { "id": 2, "username": "sundas_tariq", "email": "sundas@example.com" }
}
```

Galat password par login `400` deta hai:

```json
{ "non_field_errors": ["Unable to log in with provided credentials."] }
```

### Google login

`POST /api/auth/google/`. Token ki zaroorat nahi.

Bhejo: `{ "credential": "<Google ka ID token>" }`

Kamyab (`200`): `{ "token": "...", "user": { "id", "username", "email" } }` (normal login jaisa). Naya email ho to customer account ban jata hai.

Errors: `400` `{ "message": "Google login failed" }` (token ghalat), `400` agar `credential` na ho, `503` agar server par `GOOGLE_CLIENT_ID` set nahi.

### Token kaise istemal karna hai

Login ke baad token ko save rakho (jaise `localStorage` me), aur aage jin API ko login chahiye (jaise orders) un ki **har request ke header me** ye bhejo:

```
Authorization: Token 93c0c835483f098b1d6e0cb85227dbbc38c6aa...
```

### Profile: `/api/auth/me/`

Token zaroori hai (`Authorization: Token <key>`). Token ke baghair `401`: `{ "message": "Login required" }`.

| Method | Kaam |
|---|---|
| `GET` | Apni profile dekho |
| `PATCH` | Profile badlo (sirf wohi bhejo jo badalna ho) |

Jawab (`200`):

```json
{
  "id": 1,
  "username": "sundas",
  "name": "Sundas Tariq",
  "email": "sundas@example.com",
  "phone": "03001234567",
  "image": "http://127.0.0.1:8000/media/profiles/me.jpg",
  "is_staff": false,
  "role": "customer"
}
```

`name` khali ho to `username` aata hai. `image` na ho to `null`.

`role`: `admin` (jis ka `is_staff` on ho), `employee` ya `customer`. Is ke baare me neeche **Roles** section dekho.

`PATCH` ke fields:

| Field | Qaida |
|---|---|
| `name` | Koi bhi naam |
| `email` | Sahi email, kisi aur ke paas na ho (warna `400`) |
| `phone` | 10 se 15 akshar: number, `+`, `-`, space |
| `image` | Sirf jpeg, png ya webp, 1MB se chhoti |
| `remove_image` | `"true"` bhejo to image hat jati hai |

Naam, email, phone ke liye JSON bhejo. **Image ke liye `FormData` (multipart)** bhejo, aur `Content-Type` header khud mat lagao, browser laga deta hai:

```js
const form = new FormData();
form.append("name", "Sundas Tariq");
form.append("image", file); // input se chuni hui file
await fetch(`${API}/api/auth/me/`, {
  method: "PATCH",
  headers: { Authorization: `Token ${token}` },
  body: form,
});
```

Galti par `400`: `{ "message": "Sahi email likhein" }`

## Forgot Password aur Reset Password

Dono `POST` hain, login ya token zaroori nahi. Body JSON me bhejo.

| URL | Kaam | Body me kya bhejna hai |
|---|---|---|
| `/api/auth/forgot-password/` | Email par reset ka link bhejna | `email` |
| `/api/auth/reset-password/` | Naya password set karna | `uid`, `token`, `password` |

### 1. Forgot password

Bhejo:

```json
{ "email": "sundas@example.com" }
```

Jawab hamesha `200` aata hai, email registered ho ya na ho (taake koi ye pata na laga sake ke kis ki email registered hai):

```json
{ "message": "Agar ye email registered hai to reset ka link bhej diya gaya hai" }
```

Email khali ho to `400`: `{ "message": "Email likho" }`. Ye `message` customer ko dikhao.

Email me ye link jata hai:

```
http://localhost:3000/reset-password?uid=MQ&token=diq6kv-6d73e204dcdfbf607c2f8c1791896b50
```

Link ka pehla hissa server ke `FRONTEND_URL` se banta hai. Apne computer par ye email asal me nahi jati, runserver wale terminal me print hoti hai.

### 2. Reset password

Frontend ka `/reset-password` page URL se `uid` aur `token` le, user se naya password le, aur bheje:

```json
{ "uid": "MQ", "token": "diq6kv-6d73e204dcdfbf607c2f8c1791896b50", "password": "newpass123" }
```

Kamyab (`200`):

```json
{ "message": "Password badal gaya, ab login karo" }
```

Galtiyan (`400`):

| Galti | Jawab |
|---|---|
| Password 6 akshar se chhota | `{ "message": "Password kam az kam 6 characters ka ho" }` |
| `uid` ya `token` galat, ya link purana ho chuka | `{ "message": "Link galat ya purana ho chuka hai" }` |

Note:
- Link sirf aik baar chalta hai (password badalte hi purana ho jata hai), aur kuch din baad bhi khatam ho jata hai.
- Password badalne par purane login token delete ho jate hain. Frontend kamyabi par `localStorage` ka token saaf kare aur user ko login page par bheje.

Frontend ke 2 pages: `/forgot-password` (email lo aur `forgot-password/` ko bhejo) aur `/reset-password` (upar wala). Login page par "Forgot password?" ka link bhi.

## Roles (admin, employee, customer)

`/api/auth/me/` ke jawab me `role` aata hai. Frontend isi se tay kare ke kaun sa panel dikhana hai.

| Role | Kaun hai | Kya kar sakta hai |
|---|---|---|
| `customer` | Website par register karne wala har user | Dukaan, cart, apni profile aur apne orders |
| `employee` | Jisay admin Django admin se employee banaye | Dashboard (sirf ginti), Orders, Products (neeche dekho) |
| `admin` | Jis ka `is_staff` on ho | Sab kuch |

Employee register se nahi banta. Admin use Users page (`PATCH /api/admin/users/<id>/`) se employee banata hai, ya Django admin (`/admin/`) me user ke **Profile** me **Role = Employee** chun kar (Staff status tick nahi karte).

### Employee ko kya milta hai

| API | Employee |
|---|---|
| `GET /api/admin/dashboard/` | Sirf ginti (neeche dekho), paise ki sales nahi |
| `GET /api/admin/orders/` | Haan |
| `PATCH /api/admin/orders/<id>/` | Haan (status badalna) |
| `GET /api/admin/products/` | Haan |
| `POST /api/admin/products/` | Haan (naya product) |
| `PATCH /api/admin/products/<id>/` | Sirf `stock` badal sakta hai |
| `DELETE /api/admin/products/<id>/` | Nahi (`403`) |
| `GET /api/admin/categories/` | Haan (product form ke dropdown ke liye) |
| Categories `POST`, `PATCH`, `DELETE` | Nahi (`403`) |
| Coupons, Campaigns, Attributes, Product Sliders | Nahi (`403`) |

Employee product me `stock` ke ilawa koi aur field badle to `403`: `{ "message": "Employee sirf stock badal sakta hai" }`

### Dashboard: admin aur employee ka jawab alag

Admin ko poora jawab milta hai (neeche Admin Dashboard me likha hai). **Employee** ko sirf ye milta hai (`summary`, `weekly`, `bestSelling`, `recentOrders` nahi hote):

```json
{
  "counts": { "total": 5, "pending": 4, "processing": 1, "delivered": 0 },
  "stock": { "outOfStock": 0, "lowStock": 3 }
}
```

`lowStock` = jin products ka stock 1 se 9 ke beech ho. Frontend `role === "employee"` par ye shakal samjhe.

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
| `/api/products/?discounted=true` | Sirf wo products jin par sale chal rahi hai (Offers, Flash Sale ke liye) |
| `/api/products/?minPrice=100&maxPrice=500` | Price ki hadd (discount wali `final_price` ke hisab se). Dono me se koi ek bhi chalta hai |
| `/api/products/?min_rating=5` | Kam az kam itni rating (5-Star Rated page ke liye `min_rating=5`) |
| `/api/products/?sort=<naam>` | Tarteeb badlo (neeche dekho) |
| `/api/products/<id>/` | Ek product ki detail |

Filters ko saath bhi laga sakte ho: `/api/products/?category=7&limit=10`

### Sort

`?sort=` me ye naam chalte hain:

| Naam | Tarteeb |
|---|---|
| `price-low` | Sasta pehle (`final_price` ke hisab se) |
| `price-high` | Mehnga pehle |
| `rating` | Zyada rating pehle (barabar ho to zyada reviews pehle) |
| `best-selling` | Zyada bikne wale pehle (`sold`) |
| `newest` | Naye products pehle |

Galat naam diya to sort ignore hota hai (normal list aati hai). Sab filters aik saath bhi lag sakte hain, jaise:

`/api/products/?discounted=true&sort=price-low&limit=10`

`/api/products/?category=7&minPrice=100&maxPrice=500&sort=rating`

### Product ke fields

| Field | Matlab |
|---|---|
| `price` | Asli price |
| `discount_price` | Sale wali price (`null` agar discount nahi) |
| `final_price` | Customer ko jo dena hai (discount ho to wo, warna `price`) |
| `discount_percent` | Kitne % sasta (discount na ho to `0`) |
| `rating` | 0 se 5 tak, jaise `4.5` |
| `reviews_count` | Kitne reviews hain |
| `sold` | Ab tak kitni bik chuki hain (har order par badhta hai) |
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
  "reviews_count": 8,
  "sold": 12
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

### Frontend pages ke URLs

| Page | URL |
|---|---|
| Offers | `/api/products/?discounted=true` |
| Flash Sale | `/api/products/?discounted=true&sort=price-high` |
| 5-Star Rated | `/api/products/?min_rating=5&sort=rating` |
| Best-Selling | `/api/products/?sort=best-selling` |
| Shop (filters) | `/api/products/?category=7&minPrice=100&maxPrice=500&sort=price-low` |

## Orders

| URL | Method | Kaam |
|---|---|---|
| `/api/orders/` | `POST` | Naya order (guest ya login wala) |
| `/api/orders/` | `GET` | Login user ke apne orders (token zaroori) |
| `/api/orders/track/` | `GET` | Order number aur phone se order track karo (login zaroori nahi) |
| `/api/orders/<id>/cancel/` | `POST` | Apna pending order cancel karo (token zaroori) |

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

- `payment`: `cod` ya `card` (na likho to `cod`)
- `customer.email` optional hai.
- `items` me sirf product `id` aur `quantity`. Price aur total **server** khud database se nikalta hai (`discount_price` ho to wo, warna `price`).
- Jawab (`201`): `{ "id": "AB-1", "date": "...", "total": 540.0, "discount": 0.0, "coupon": "", "status": "pending", "cancelled_by": "" }`
- Galat product id par `404`: `{ "message": "Product 99999 not found" }`
- Kisi product ki price khali ho to `400`: `{ "message": "Product 5 has no price" }`
- Galat data par `400`
- Stock se zyada mangne par `400`: `{ "message": "Not enough stock for Banana 1 Dozen" }`. Order bana hi nahi, stock nahi ghatta.
- Order kamyab hone par us product ka `stock` kam aur `sold` zyada ho jata hai.

### GET `/api/orders/`

Token ke baghair `401`: `{ "message": "Login required" }`. Token ho to us user ke orders, naye pehle, har order me `items` bhi.

Misaal jawab:

```json
[
  {
    "id": "AB-3",
    "date": "2026-11-13T08:53:33Z",
    "total": 540.0,
    "discount": 0.0,
    "coupon": "",
    "status": "pending",
    "cancelled_by": "",
    "payment": "cod",
    "items": [
      { "productId": 2, "name": "Banana 1 Dozen", "price": 180.0, "quantity": 1 }
    ]
  }
]
```

### GET `/api/orders/track/?id=AB-5&phone=03001234567`

Bina login ke order track karo (guest bhi). Order number aur wohi phone jo checkout me diya tha, dono zaroori. Phone me space, `-`, `+` ho to koi masla nahi.

Jawab (`200`): ek order (list nahi):

```json
{
  "id": "AB-4",
  "date": "2026-11-16T17:31:37Z",
  "total": 360.0,
  "status": "pending",
  "cancelled_by": "",
  "payment": "cod",
  "discount": 0.0,
  "coupon": "",
  "items": [
    { "productId": 2, "name": "Banana 1 Dozen", "price": 180.0, "quantity": 2 }
  ]
}
```

- Galat number ya galat phone: `404` `{ "message": "Order not found" }`
- Number ya phone na ho: `400` `{ "message": "Order number and phone are required" }`

## Admin Orders

Ye APIs **admin aur employee** dono ke liye hain. Token zaroori hai (`Authorization: Token <key>`).

| Haalat | Jawab |
|---|---|
| Token nahi | `401` |
| Token hai magar user customer hai | `403` |

Login karne ke baad `GET /api/auth/me/` me `role` dekho: `admin` ya `employee` ho to admin panel dikhao, `customer` ho to na dikhao.

| URL | Method | Kaam |
|---|---|---|
| `/api/admin/orders/` | `GET` | Saare orders, naye pehle |
| `/api/admin/orders/<id>/` | `PATCH` | Order ka status badlo |

### GET `/api/admin/orders/`

Filters (sab optional, saath bhi chalte hain):

| Query | Kaam |
|---|---|
| `?status=pending` | `pending`, `processing`, `delivered` ya `cancelled` |
| `?payment=cod` | `cod` ya `card` |
| `?search=sania` | Customer ke naam se, ya invoice number se (`AB-4` ya `4`) |

Jawab (`200`): orders ki list:

```json
[
  {
    "id": 5,
    "invoice": "AB-5",
    "date": "2026-11-18T08:22:43Z",
    "customer": "Test",
    "phone": "0300",
    "email": "",
    "address": "x",
    "city": "Lahore",
    "payment": "cod",
    "status": "pending",
    "cancelled_by": "",
    "total": 360.0,
    "discount": 0.0,
    "coupon": "",
    "items": [
      { "productId": 2, "name": "Banana 1 Dozen", "price": 180.0, "quantity": 2 }
    ]
  }
]
```

### PATCH `/api/admin/orders/<id>/`

Body: `{ "status": "processing" }`

- Jawab (`200`): update hua order (upar wali shakal, aik order).
- Galat status par `400`: `{ "message": "Invalid status" }`
- Galat order id par `404`: `{ "message": "Order not found" }`
- `status` `"cancelled"` karne par `cancelled_by` `"admin"` ho jata hai.

### Frontend ke admin page se mapping

| Frontend | Backend |
|---|---|
| `invoice` | `invoice` |
| `time` | `date` |
| `customer` | `customer` |
| `method` (Cash / Card) | `payment` (`cod` / `card`) |
| `amount` | `total` |
| `status` (Pending...) | `status` (`pending`...), capital dost khud karegi |
| `items` | `items` (`name`, `quantity`) |

## Admin Products

**Admin** poori tarah, **employee** thori ijazat ke saath (upar Roles section dekho: dekh sakta hai, naya bana sakta hai, sirf `stock` badal sakta hai, delete nahi). Token zaroori hai (`Authorization: Token <key>`). Token na ho to `401`, customer ko `403`.

| URL | Method | Kaam | Employee |
|---|---|---|---|
| `/api/admin/products/` | `GET` | Saare products (unpublished bhi), naye pehle | Haan |
| `/api/admin/products/` | `POST` | Naya product | Haan |
| `/api/admin/products/<id>/` | `GET` | Aik product | Haan |
| `/api/admin/products/<id>/` | `PATCH` | Product badlo (sirf wohi bhejo jo badalna ho) | Sirf `stock` |
| `/api/admin/products/<id>/` | `DELETE` | Product hatao (`204`) | Nahi (`403`) |

### GET filters (sab optional)

| Query | Kaam |
|---|---|
| `?search=bread` | Naam se dhoondo |
| `?category=8` | Category ki **id** se |
| `?stock=in` / `?stock=out` | Stock hai / khatam |

Jawab:

```json
{
  "id": 60,
  "name": "Test Product",
  "category": 8,
  "category_name": "Milk & Dairy",
  "description": "",
  "price": 100.0,
  "discount_price": 80.0,
  "stock": 10,
  "image": "http://127.0.0.1:8000/media/products/test.jpg",
  "is_featured": false,
  "is_published": true,
  "sold": 0
}
```

### Frontend se mapping

| Frontend | Backend |
|---|---|
| `name` | `name` |
| `category` (naam) | `category` (**id**) aur `category_name` (naam, sirf dikhane ke liye) |
| `price` | `price` |
| `salePrice` | `discount_price` (sale na ho to `null`) |
| `stock` | `stock` |
| `published` | `is_published` |
| `image` | `image` (poora URL, ya `null`) |

Category dropdown ke liye `/api/categories/` se list lo (naam dikhao, **id** bhejo).

### POST aur PATCH

Image na ho to JSON bhejo:

```json
{ "name": "Brown Bread", "category": 39, "price": "200", "discount_price": "180", "stock": 25 }
```

`name`, `category`, `price` zaroori hain. `discount_price` khali chhodo to koi sale nahi. Published ka switch: `PATCH` me `{ "is_published": false }`.

**Image ke saath `FormData` (multipart)** bhejo, aur `Content-Type` header khud mat lagao:

```js
const form = new FormData();
form.append("name", "Brown Bread");
form.append("category", "39");
form.append("price", "200");
form.append("stock", "25");
form.append("image", file); // input se chuni hui file
await fetch(`${API}/api/admin/products/`, {
  method: "POST",
  headers: { Authorization: `Token ${token}` },
  body: form,
});
```

Image sirf jpeg, png ya webp aur 1MB se chhoti. Image hatane ke liye `PATCH` me `image` khali (`""`) bhejo.

### Galti par `400`

Har field ke naam ke saath message aata hai:

```json
{ "discount_price": ["Sale price asli price se kam honi chahiye"] }
```

`is_published: false` wale products customers ko nahi dikhte (`/api/products/` me nahi aate, detail par `404`).

### Employee ke liye `403`

Employee `stock` ke ilawa koi aur field `PATCH` kare to:

```json
{ "message": "Employee sirf stock badal sakta hai" }
```

Employee `DELETE` kare to bhi `403`.

## Admin Categories

**Admin** poori tarah, **employee** sirf dekh sakta hai (`GET`), taake product form ka dropdown bhar sake. `POST`, `PATCH`, `DELETE` employee ke liye `403`. Token zaroori hai (`Authorization: Token <key>`). Token na ho to `401`, customer ko `403`.

| URL | Method | Kaam |
|---|---|---|
| `/api/admin/categories/` | `GET` | Saari categories (main aur sub dono) |
| `/api/admin/categories/` | `POST` | Nayi category |
| `/api/admin/categories/<id>/` | `GET` | Aik category |
| `/api/admin/categories/<id>/` | `PATCH` | Category badlo (sirf wohi bhejo jo badalna ho) |
| `/api/admin/categories/<id>/` | `DELETE` | Category hatao (`204`) |

### GET filters (sab optional)

| Query | Kaam |
|---|---|
| `?search=milk` | Naam ya slug se dhoondo |
| `?type=main` / `?type=sub` | Sirf main / sirf subcategories |
| `?featured=true` | Sirf featured |

Jawab (list, har category sada, subcategories andar nahi hoti):

```json
{
  "id": 8,
  "name": "Milk & Dairy",
  "slug": "milk-dairy",
  "parent": null,
  "image": "http://127.0.0.1:8000/media/categories/milk-dairy.jpg",
  "is_featured": true
}
```

### Frontend se mapping

| Frontend | Backend |
|---|---|
| `name` | `name` |
| `slug` | `slug` |
| `parentId` (`null` = main) | `parent` (id ya `null`) |
| `featured` | `is_featured` |
| `image` | `image` (poora URL, ya `null`) |

Subcategories ki ginti aur "Sub of ..." ka naam frontend khud list se nikal le (`parent` ki id se).

### POST aur PATCH

```json
{ "name": "Test Cat", "slug": "test-cat", "parent": null, "is_featured": false }
```

`name` aur `slug` zaroori hain. `parent` main category ki **id** ya `null`. Image ke liye `FormData` (multipart) bhejo, jaise Admin Products me. Image hatane ke liye `PATCH` me `image` khali (`""`) bhejo.

### Qaide aur galtiyan (`400`)

| Galti | Message |
|---|---|
| Slug pehle se kisi aur ka hai | `{ "slug": ["category with this slug already exists."] }` |
| Parent khud sub-category hai | `{ "parent": ["Parent sirf main category ho sakti hai"] }` |
| Category apni hi parent | `{ "parent": ["Category apni hi parent nahi ho sakti"] }` |
| Jis ki subcategories hain use sub banana | `{ "parent": ["Is ki subcategories hain, ye main hi rahegi"] }` |
| Image galat ya 1MB se bari | `{ "image": ["..."] }` |

### DELETE

Agar category ya us ki subcategories me **products** hain to `400` aata hai aur category nahi hatti:

```json
{ "message": "Is category me products hain, pehle unhein hatao ya doosri category me daalo" }
```

Dost ka delete wala popup is `message` ko dikhaye.

## Admin Coupons, Campaigns, Attributes, Product Sliders

Sab **sirf admin (staff) user** ke liye (employee ko `403`). Token zaroori hai (`Authorization: Token <key>`). Token na ho to `401`, admin na ho to `403`. Chaaron ka tareeqa aik jaisa hai:

| URL | Method | Kaam |
|---|---|---|
| `/api/admin/<naam>/` | `GET` | Saari entries, naye pehle |
| `/api/admin/<naam>/` | `POST` | Nayi entry |
| `/api/admin/<naam>/<id>/` | `GET` | Aik entry |
| `/api/admin/<naam>/<id>/` | `PATCH` | Badlo (sirf wohi bhejo jo badalna ho) |
| `/api/admin/<naam>/<id>/` | `DELETE` | Hatao (`204`) |

`<naam>` ye chaar me se: `coupons`, `campaigns`, `attributes`, `product-sliders`.

### Fields (frontend ke naam se mapping)

| Frontend | Backend |
|---|---|
| `published` (sab me) | `is_published` |
| `startDate`, `endDate` | `start_date`, `end_date` (`"2026-11-01"`) |
| `minAmount` | `min_amount` |

### Coupon

```json
{ "id": 1, "name": "Welcome Offer", "code": "WELCOME10", "discount": 10,
  "min_amount": 20.0, "start_date": "2026-11-01", "end_date": "2026-12-31", "is_published": true }
```

`code` hamesha bare huroof me save hota hai aur dobara nahi chalta. `discount` 1 se 100.

### Campaign

```json
{ "id": 1, "name": "Eid Campaign", "discount": 20,
  "start_date": "2027-03-01", "end_date": "2027-03-31", "is_published": true }
```

### Attribute

```json
{ "id": 1, "name": "Size", "type": "Dropdown", "values": "Small, Medium, Large", "is_published": true }
```

`type`: `Dropdown`, `Radio` ya `Checkbox`. `values` comma laga kar alag alag.

### Product Slider

```json
{ "id": 1, "title": "Up to 30% Off", "subtitle": "Grab our latest offers", "link": "/offers",
  "image": "http://127.0.0.1:8000/media/sliders/banner.jpg", "is_published": true }
```

Image ke liye `FormData` (multipart) bhejo (jaise Admin Products me), jpeg, png ya webp, 1MB se chhoti. Image na ho to `null`.

### Galtiyan (`400`)

| Galti | Jawab |
|---|---|
| End date start se pehle | `{ "end_date": ["End date start date se pehle nahi ho sakti"] }` |
| Discount 1 se 100 se bahar | `{ "discount": ["Discount 1 se 100 percent ke beech hona chahiye"] }` |
| Coupon code pehle se hai | `{ "code": ["coupon with this code already exists."] }` |

## Admin Dashboard

**Admin aur employee** ke liye. Token zaroori hai (`Authorization: Token <key>`). Token na ho to `401`, customer ko `403`. Admin ko poora jawab milta hai, employee ko sirf ginti (upar Roles section me employee ka jawab likha hai).

| URL | Method | Kaam |
|---|---|---|
| `/api/admin/dashboard/` | `GET` | Dashboard ke saare numbers aik hi jawab me |

Admin ka jawab dost ke `DashboardData` jaisi shakal ka hai, seedha laga sakte ho:

```json
{
  "summary": {
    "todayOrders": 0.0,
    "todayByMethod": { "cash": 0.0, "card": 0.0, "credit": 0 },
    "yesterdayOrders": 0.0,
    "yesterdayByMethod": { "cash": 0.0, "card": 0.0, "credit": 0 },
    "thisMonth": 1980.0,
    "lastMonth": 0.0,
    "allTimeSales": 1980.0
  },
  "counts": { "total": 5, "pending": 4, "pendingAmount": 1620.0, "processing": 1, "delivered": 0 },
  "weekly": {
    "labels": ["Nov 18", "Nov 19", "Nov 20", "Nov 21", "Nov 22", "Nov 23", "Nov 24"],
    "sales": [360.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    "orders": [1, 0, 0, 0, 0, 0, 0]
  },
  "bestSelling": [{ "name": "Banana 1 Dozen", "value": 2 }],
  "recentOrders": [
    { "invoice": "AB-5", "time": "2026-11-18T08:22:43Z", "customer": "Test",
      "method": "Cash", "amount": 360.0, "status": "Processing" }
  ]
}
```

| Cheez | Matlab |
|---|---|
| `todayOrders`, `thisMonth`... | **Paisa** (Rs), orders ki ginti nahi. Dost ke demo me bhi yehi hai |
| Sales ka hisaab | **Cancelled orders nahi** ginte |
| `credit` | Hamare paas credit payment nahi, hamesha `0` |
| `weekly` | Pichhle 7 din, purana pehle aur aaj aakhir me |
| `bestSelling` | Zyada bikne wale 4 products (`sold` ke hisaab se), jo bik chuke hon sirf wohi |
| `recentOrders` | Aakhri 10 orders. `time` ISO format me hai (`2026-11-18T08:22:43Z`), dost khud "Nov 18, 2026 8:22 AM" bana le |
| `method`, `status` | Pehle se `Cash`/`Card` aur `Pending`/`Processing`/`Delivered`/`Cancelled` (bara pehla harf) |

## Public Sliders (home page ke liye)

| URL | Method | Kaam |
|---|---|---|
| `/api/sliders/` | `GET` | Sirf **published** sliders, bina login ke |

```json
[
  { "id": 1, "title": "Up to 30% Off", "subtitle": "Grab our latest offers",
    "link": "/offers", "image": "http://127.0.0.1:8000/media/sliders/banner.jpg", "is_published": true }
]
```

`image` na ho to `null` (placeholder dikhao). `link` par click karne par us page par jao.

## Order Rules (naye qaide)

- Chhupa hua (unpublished) product order nahi ho sakta: `400 {"message": "<name> is not available"}`
- Order **cancel** karne par stock wapas barh jata hai aur `sold` kam hota hai.
- Cancelled order dobara active nahi ho sakta: `400 {"message": "Cancelled order dobara active nahi ho sakta"}`

### Order cancel (customer)

`POST /api/orders/<id>/cancel/` (jaise `/api/orders/AB-12/cancel/`). Token zaroori (`Authorization: Token <key>`), body khali.

- Sirf apna order. Kisi aur ka ho to `404` `{ "message": "Order not found" }`.
- Sirf `pending` order. Warna `400` `{ "message": "Only pending orders can be cancelled." }` (pehle se cancelled ho to `"This order is already cancelled."`).
- Token ke baghair `401` `{ "message": "Login required" }`.
- Kamyab (`200`): updated order (GET `/api/orders/` ke aik order ki shakal), `status` `"cancelled"`, `cancelled_by` `"customer"`. Stock wapas barh jata hai aur `sold` kam hota hai.

### cancelled_by

Har order me `cancelled_by` aata hai: `"customer"` (customer ne cancel kiya), `"admin"` (admin ya employee ne `PATCH /api/admin/orders/<id>/` se cancel kiya) ya `""` (cancel nahi hua, ya purana order). Ye field order list, track, admin orders aur admin PATCH, sab me hai.

## Coupons (checkout par)

### 1. Coupon check karna (Apply button)

| URL | Method | Login |
|---|---|---|
| `/api/coupons/apply/` | `POST` | Nahi chahiye |

Bhejo:

```json
{ "code": "welcome10", "subtotal": 1000 }
```

Theek ho to (200):

```json
{ "code": "WELCOME10", "percent": 10, "discount": 100.0, "total": 900.0 }
```

Ghalat ho to (400) `{ "message": "..." }`. Wajah ye ho sakti hai: coupon galat, expire ya abhi shuru nahi hua, ya kam az kam amount (`min_amount`) poori nahi hui. Ye `message` customer ko dikhao.

### 2. Order me coupon lagana

`POST /api/orders/` ki body me `"coupon": "WELCOME10"` bhi bhejo (optional):

```json
{
  "customer": { "fullName": "Ali", "phone": "03001234567", "address": "x", "city": "Lahore" },
  "payment": "cod",
  "coupon": "WELCOME10",
  "items": [{ "id": 2, "quantity": 2 }]
}
```

Jawab (201) me ab `"total"` chhoot ke **baad** ka hai, saath `"discount"` aur `"coupon"` bhi:

```json
{ "id": "AB-9", "total": 324.0, "discount": 36.0, "coupon": "WELCOME10", "status": "pending" }
```

- Server subtotal aur chhoot **khud** nikalta hai, frontend ka total nahi maanta.
- Coupon ghalat ho to order **nahi** banta, `400 { "message": "Coupon galat hai" }`.
- Order list, order track aur admin orders me bhi `discount` aur `coupon` aate hain.

## Public Campaign (home page ke Eid Campaign ke liye)

| URL | Method | Kaam |
|---|---|---|
| `/api/campaigns/active/` | `GET` | Aaj ki chalti hui (published aur tareekh ke andar) campaign, bina login ke |

Campaign chal rahi ho to:

```json
{ "campaign": { "id": 1, "name": "Eid Campaign", "discount": 20, "start_date": "2026-11-01", "end_date": "2026-12-31" } }
```

Koi campaign na chal rahi ho to `{ "campaign": null }`, us waqt Eid Campaign wala hissa chhupa do.

Frontend: Countdown ka `targetDate` = `` `${campaign.end_date}T23:59:59` `` aur heading = `campaign.name`. Agar do campaign chal rahi hon to jo pehle khatam ho wo aati hai.

## Admin Users (sirf admin)

Admin panel ke Users page ke liye. **Sirf admin** (employee aur customer ko `403`). Token zaroori hai (`Authorization: Token <key>`). Token na ho to `401`.

| URL | Method | Kaam |
|---|---|---|
| `/api/admin/users/` | `GET` | Saare users ki list aur ginti |
| `/api/admin/users/<id>/` | `PATCH` | User ka role badlo |

### GET `/api/admin/users/`

Filters (optional, saath bhi chalte hain):

| Query | Kaam |
|---|---|
| `?role=customer` | `customer`, `employee` ya `admin` |
| `?search=nimra` | Username ya email se dhoondo |

`counts` hamesha **sab** users ki ginti hoti hai (filter se nahi badalti). Naye users pehle.

```json
{
  "counts": { "customer": 6, "employee": 1, "admin": 1 },
  "users": [
    { "id": 5, "username": "nimra", "email": "nimra@gmail.com", "phone": "",
      "role": "employee", "joined": "2026-11-16T17:29:14+00:00" }
  ]
}
```

### PATCH `/api/admin/users/<id>/`

Bhejo: `{ "role": "employee" }` ya `{ "role": "customer" }`. Jawab (`200`): us user ka naya role (upar wali `users` ki shakal, aik user).

| Galti | Jawab |
|---|---|
| Admin nahi | `403` |
| User nahi mila | `404` `{ "message": "User not found." }` |
| Apna role badalna | `400` `{ "message": "You cannot change your own role." }` |
| Admin ka role badalna | `400` `{ "message": "Admin role cannot be changed here." }` |
| `role` customer/employee ke ilawa | `400` `{ "message": "Role must be 'customer' or 'employee'." }` |

Admin banana is page se nahi hota (sirf Django admin se).
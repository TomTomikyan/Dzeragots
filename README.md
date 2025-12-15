# Dzeragorts - Armenian Handmade Craft Shop

A Django-based e-commerce platform for Armenian handmade crafts with a warm, artisanal design.

## Project Status: Step 2 Complete

### ✅ Step 1 - Database Foundation (Previously Completed)
- Django project initialization
- Database models (Product, Order, OrderItem)
- Admin panel configuration
- Database migrations

### ✅ Step 2 - Views and Visual Design (Just Completed)

#### Backend Implementation
- **Updated `shop/views.py`** with 3 views:
  - `home()` - Displays featured products (first 6)
  - `product_list()` - Shows all active products
  - `product_detail(pk)` - Displays single product details

- **Updated `shop/urls.py`** with URL patterns:
  - `/` - Home page
  - `/products/` - Product catalog
  - `/product/<id>/` - Product detail page

#### Frontend Templates (with extensive Russian comments)
- **`shop/templates/shop/base.html`** - Base layout with navigation
- **`shop/templates/shop/home.html`** - Landing page with hero section
- **`shop/templates/shop/product_list.html`** - Product catalog
- **`shop/templates/shop/product_detail.html`** - Product details

#### Design System
- **`static/css/main.css`** (800+ lines with detailed Russian comments)
  - Warm color palette: Beige (#FAF7F2), Clay (#D4A574), Brown (#4A3C2F)
  - CSS variables for consistency
  - Responsive grid layouts (mobile-first)
  - Product card designs with hover effects
  - Armenian typography support
  - Media queries for tablet and desktop

### Design Features

**Color Palette:**
- Background: Soft beige and cream tones
- Accents: Clay and terracotta
- Text: Dark brown for readability
- Success/Error: Natural green and red tones

**Layout:**
- Mobile-first responsive design
- CSS Grid for product layouts
- Sticky navigation
- Card-based product display
- 8px spacing system

**User Experience:**
- Hover effects on products
- Smooth transitions
- Image zoom on hover
- Breadcrumb navigation
- Stock availability indicators

### Armenian Text Elements

All UI text in Armenian:
- **Գլխավոր** - Home
- **Տեսականի** - Catalog
- **Զամբյուղ** - Cart
- **Դիտել** - View
- **Գին** - Price
- **Ավելացնել զամբյուղին** - Add to Cart

### Next Steps (Step 3)

- [ ] Implement shopping cart with Django Sessions
- [ ] Add to cart functionality
- [ ] Cart view and management
- [ ] Checkout process
- [ ] Order creation

## Running the Project

```bash
# Activate virtual environment
source venv/bin/activate

# Run migrations (if not done)
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Visit:
# - Main site: http://127.0.0.1:8000/
# - Admin: http://127.0.0.1:8000/admin/
```

## Project Structure

```
├── shop/
│   ├── views.py              # View functions (home, product_list, product_detail)
│   ├── urls.py               # URL routing
│   ├── models.py             # Database models
│   ├── admin.py              # Admin configuration
│   └── templates/shop/
│       ├── base.html         # Base template with nav
│       ├── home.html         # Landing page
│       ├── product_list.html # Catalog page
│       └── product_detail.html # Product page
├── static/css/
│   └── main.css              # Main stylesheet (800+ lines)
├── media/products/           # Product images
└── manage.py
```

## Code Documentation

All Python code includes extensive Russian comments explaining:
- Django concepts (ORM, views, templates)
- Data flow from database to template
- Template language features
- URL routing patterns

CSS includes detailed comments on:
- Design decisions
- Color usage
- Layout techniques
- Responsive breakpoints

## Technologies

- **Backend:** Python 3.13, Django 5.2.8
- **Database:** SQLite
- **Frontend:** HTML5, CSS3 (no frameworks)
- **Language:** Armenian (Հայերեն)
- **Documentation:** Russian (Русский)

## Features

- ✅ Responsive product grid (1-4 columns based on screen)
- ✅ Product cards with images and hover effects
- ✅ Search-friendly URLs
- ✅ Breadcrumb navigation
- ✅ Stock availability display
- ✅ Clean, artisanal design aesthetic
- ✅ Mobile-first approach
- ⏳ Shopping cart (placeholder)
- ⏳ Checkout process (future)

## License

Educational project for university coursework.

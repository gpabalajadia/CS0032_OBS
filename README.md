# 📚 Online Bookstore System (OBS) - Frontend Prototype

This branch contains the enhanced **Frontend Prototype** for the Online Bookstore System. As the **Frontend Lead**, I focused on implementing interactive UI components, responsive design, and robust user feedback loops to meet both Functional (FR) and Non-Functional (NFR) requirements.

## 🚀 Key Features Implemented

### 1. Interactive Product Discovery (FR-03, FR-05)
* **Interactive Modals**: Users can click any book card to trigger a detailed popup modal containing the full description and a quantity selector.
* **Real-time Search**: Integrated a high-performance search bar that filters by Title, Author, or ISBN.

### 2. Enhanced Shopping Experience (FR-06, FR-08)
* **Dynamic Cart**: Updated the `add_to_cart` logic to handle custom quantities (1-10) directly from the product modal.
* **Order Status Tracking**: Implemented color-coded badges (Processing, Shipped, Delivered) in the User Dashboard for real-time delivery tracking.
* **Order Confirmation**: Designed a dedicated `Success` page to provide immediate post-purchase feedback.

### 3. Professional Admin Suite (FR-11, FR-12)
* **Multimedia Inventory**: Enhanced the Admin Panel to support high-quality image uploads and rich text descriptions.
* **Status Management**: Admins can now toggle order statuses via a professional dropdown menu to update customer dashboards.

## 🛠️ Technical Stack
* **Backend**: Flask (Python) with SQLAlchemy
* **Frontend**: Jinja2, HTML5, CSS3, Bootstrap 5
* **Security**: Bcrypt password hashing and Flask-Login session management

## 🧪 Compliance & Standards (NFR-06, NFR-11)
* **Responsive Design**: Fully optimized for Desktop, iOS 14+, and Android 10+.
* **Usability**: Adheres to modern UI/UX principles with high-contrast typography (Inter font) and intuitive navigation.
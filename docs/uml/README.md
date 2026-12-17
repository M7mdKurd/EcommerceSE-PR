# 37 Vibes — Final UML and architecture models (Part B)

CSE301 Team Software Engineering Project | University of Kurdistan Hewlêr | 2026–2027

## Scope and sources

These diagrams update the submitted `CSE301_PartA_37Vibes.pdf`, sections 5–6 (pp. 12–16), against the implementation in the [EcommerceSE-PR main branch](https://github.com/M7mdKurd/EcommerceSE-PR/tree/main). Story IDs follow the submitted Part A backlog (p. 19), not older GitHub issue titles. The Part B brief, Task 1, requires the final class diagram, changed sequence/state diagrams, and a change table with reasons. The use case and architecture views are included for consistency. The diagrams show the local implementation, not a proposed deployment.

## Files

- `37Vibes_Final_UML.drawio` — editable, eight-page diagrams.net document. Open with https://app.diagrams.net/ or draw.io Desktop. Individual shapes, labels and connector lines are editable; connectors use fixed positions, so adjust them when moving shapes.
- `01`–`08` PNG files — high-resolution images for the report and presentation.
- Corresponding SVG files — scalable exports for printing or editing in vector software.

## Design changes from Part A

| Model / source | Part A design | Part B implemented design | Reason / evidence |
|---|---|---|---|
| Class model (new) | Part A did not include a class diagram. | Eight domain classes: Django User, Category, Products, Cart, CartItem, Order, OrderItem, OrderNotification. | Reflect actual ORM models and relationships in `products/models.py`, `cart/models.py`, `orders/models.py`. |
| Service classes (new) | Generic CatalogController and OrderController in design. | Six separate business services for cart, checkout, status, inventory, alerts and sales. | Separate business logic from HTTP request handling; see `cart/services.py`, `orders/checkout_service.py`, `orders/status_service.py`, `orders/sales_service.py`, `products/inventory_service.py`, `products/stock_alert_service.py`. |
| Use case, p. 12 | Customer, Admin, external Payment Gateway; core shopping and administration. | Customer and staff; simulated payment inside system; registration, sales dashboard, stock alerts and API cancellation represented. | No real payment provider is implemented; Should-have stories US-06 and US-07 were also implemented. |
| Search sequence, p. 13 | SearchPage calls CatalogController, which queries Product. | `products.storefront_views.home` filters active `Products` by name/description and trims the search keyword; template renders results or empty state. | Actual Django MVT implementation, case-insensitive search and inactive-item exclusion. |
| Checkout sequence, p. 14 | OrderController checks stock and calls external PaymentGateway. | `CheckoutForm` validates demo payment, `CheckoutService.place_order` executes an atomic transaction, conditionally reduces stock, records item prices and clears purchased cart items. | Simulated payment is within project scope; atomic rollback prevents partial orders, price snapshots preserve historical totals. |
| Order update sequence, p. 14 | Admin sends new status to OrderController and gets success/error. | Staff-only view calls `OrderStatusService.change_status`, validates transitions, conditionally updates the order and persists a notification; cancellation restores stock. | US-05 requires invalid transitions to be blocked and the customer notified; service shared with REST API. |
| Order state machine, p. 15 | Pending while awaiting payment; payment confirmation moves to Confirmed; failure may create Cancelled. | Successful demo checkout creates Pending; staff explicitly confirm. Failed payment creates no order. Pending, Confirmed and Processing can be cancelled; Shipped/Delivered cannot. | Matches `CheckoutService` and `OrderStatusService.TRANSITIONS`. Internal stored value `shipping` displays as Shipped. Delivered and Cancelled are terminal. |
| MVC architecture, p. 16 | Generic View, Controller, Model and external gateway. | Django templates (View), URL routing/views/DRF (Controller), business services and ORM models (Model/data), SQLite, simulated payment validation. | Retains the chosen MVC separation, adapted to Django's MVT conventions and the actual implementation. |

## Consistency check

The use cases trace to Part A story IDs: search (US-01), cart (US-02), checkout (US-03), stock updates (US-04), status updates (US-05), sales (US-06), low-stock alerts (US-07), and order history (US-08). Registration is an implemented supporting function. The three sequence views show the actual request handlers and service calls rather than inventing generic controller classes. Successful checkout creates a Pending order; the status sequence invokes the same transition rules shown in the state machine. OrderNotification belongs to Order, and the customer history view filters orders by the logged-in user. CartItem's unique cart/product constraint and OrderItem's stored unit_price reflect the implemented database schema. The diagrams intentionally omit inherited Django framework internals, most authentication/API details and implementation-level ORM calls where they would obscure the design; this is a design-level model, not an exhaustive execution trace. Customer cancellation is exposed through the authenticated REST API; the storefront history does not contain a cancellation control.

## Review and disclosure

Drafted with AI assistance from the submitted design and repository code. A team member should verify the diagrams and change table against `main` before the reviewed documentation PR is merged. Record the actual contributors and AI assistance in the Part B report. No claim of independent member authorship or test execution is made by these diagrams.

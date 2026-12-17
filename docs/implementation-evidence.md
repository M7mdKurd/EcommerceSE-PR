# 37 Vibes — Implementation evidence

CSE301 Team Software Engineering Project · Part B · 17 December 2026

This document supports Task 1 of the Part B brief. It is based on the submitted `CSE301_PartA_37Vibes.pdf` (Section 3, pp. 5–8, and Section 5, pp. 12–15) and the implemented `main` branch of [EcommerceSE-PR](https://github.com/M7mdKurd/EcommerceSE-PR/tree/main). The submitted Part A story IDs take precedence over older GitHub backlog issue labels. No new application code is introduced by this documentation.

## 1. SOLID evidence (Template B)

| SOLID principle | Where (class / file) | How it is applied | What would go wrong without it |
|---|---|---|---|
| Single Responsibility (SRP) | [CartService](../cart/services.py), [storefront views](../cart/storefront_views.py), [CartViewSet](../cart/views.py) | Cart quantity validation, additions, updates and totals are handled by CartService; the views handle HTTP input, responses and messages. | Stock validation would be repeated in both interfaces. Changes could make the API and website behave inconsistently. |
| Single Responsibility (SRP) | [CheckoutService](../orders/checkout_service.py), [checkout view](../orders/checkout_views.py), [CheckoutForm](../orders/forms.py) | The service coordinates the transactional purchase; the form validates input and the view handles rendering and redirection. | Purchase rules would become coupled to the UI. Changes to the checkout form could accidentally affect stock and order persistence. |
| Single Responsibility (SRP) | [SalesService](../orders/sales_service.py), [StockAlertService](../products/stock_alert_service.py), [dashboard view](../orders/dashboard_views.py) | Sales aggregation and stock warning calculations are separate services, combined by the dashboard view. | Inventory changes could alter sales calculations, and the dashboard would be harder to test independently. |
| Open/Closed (OCP) | [RegistrationForm](../users/forms.py) extending Django's UserCreationForm | The registration form adds a required email field and a clean_email hook for normalization and duplicate checking without editing the framework's base class. | Editing framework code or recreating authentication validation would increase upgrade risk and could discard built-in password safeguards. |
| Interface Segregation (ISP), framework-level illustration | [OrderViewSet](../orders/views.py) and [CartViewSet](../cart/views.py) | Narrow DRF mixins expose the required generic operations, with explicit domain actions for creation, cancellation, or cart changes instead of inheriting every CRUD endpoint. | A broad CRUD interface would expose operations clients do not need and increase the number of endpoints requiring permission and business-rule checks. |

These are concrete applications or illustrations of SOLID, not a claim that the entire system satisfies all five principles. In particular, services still use Django ORM models directly; dependency inversion through repository interfaces has not been implemented.

### Selected code evidence

**SRP — shared cart business logic** (`cart/storefront_views.py`):

```python
CartService.add_item(request.user, product_id)
```

The website delegates to the same cart service used by the REST API. `CartService.validate_quantity()` checks positive quantities, active products and available stock.

**SRP — separate dashboard calculations** (`orders/dashboard_views.py`):

```python
daily_sales = SalesService.get_daily_sales(today)
weekly_sales = SalesService.get_weekly_sales()
stock_summary = StockAlertService.get_summary()
```

**OCP — extending a framework form** (`users/forms.py`):

```python
class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
```

The subclass also implements `clean_email()`; it reuses the base form's password validation and user creation behavior.

## 2. Clean Code evidence

The declared coding standard is **PEP 8**, recorded in [CODING_STANDARD.md](../CODING_STANDARD.md). The following examples demonstrate selected practices; no automated PEP 8 compliance audit is claimed.

| Practice | Actual code evidence | Benefit |
|---|---|---|
| Meaningful names | `CartService.validate_quantity`, `InventoryService.update_stock`, `OrderStatusService.change_status` | Intent is understandable without deciphering short variable names. |
| Small, focused functions | `CartService.get_total`, `RegistrationForm.clean_email`, `CheckoutForm.get_shipping_address` | Calculations and validation can be understood and tested separately. |
| Avoid duplicated validation (DRY) | `ProductSerializer.validate_stock` calls `InventoryService.validate_stock`; storefront stock updates use the same validator. | The permitted stock range is shared between the API and website. |
| Named business-rule constants | `StockAlertService.THRESHOLD = 5`, `CheckoutService.DEMO_PAYMENT_CODE`, `InventoryService.MAX_STOCK` | Thresholds and rules are named rather than buried in conditional expressions. |
| Early validation and clear errors | `CartService.validate_quantity` rejects invalid quantity, inactive product and insufficient stock with explicit ValueError messages. | Invalid operations fail before subsequent mutations, with understandable feedback. |
| Centralized state rules | `OrderStatusService.TRANSITIONS` defines the allowed lifecycle; `allowed_statuses` supplies UI choices and `change_status` validates them. | A change to the state policy can be made in one place and the UI and service stay consistent. |
| Safe transaction boundaries | `CheckoutService.place_order` and `OrderStatusService.change_status` use `transaction.atomic`. | A failed operation rolls back its database writes rather than leaving a partially applied purchase or cancellation. This is not proof of concurrent-load safety. |
| Readable tests | `test_low_stock_boundary` in `products/test_stock_alerts.py` and `test_invalid_quantities` in `cart/test_services.py` use `subTest`. | Multiple boundary/error inputs can be tested clearly without duplicating complete test methods. |

Some inherited code still has uneven formatting, unused imports, limited docstrings and direct ORM coupling. The standard is an adopted convention, not a guarantee of perfect compliance.

## 3. User-story implementation status (Template A)

The IDs and priorities below follow the submitted Part A backlog, not the inconsistent numbering of older issue titles. **Partly done** denotes a concrete difference from the original acceptance wording, not an absent feature.

| ID | User story (Part A intent) | Priority | Status | Delivered in | Notes / acceptance evidence |
|---|---|---|---|---|---|
| US-01 | As a customer, I want to search for products by keyword so I can find specific items quickly. | Must | Done | [#25](https://github.com/M7mdKurd/EcommerceSE-PR/pull/25), [#36](https://github.com/M7mdKurd/EcommerceSE-PR/pull/36) | Case-insensitive search of name and description, active products only, no-results message. BB-01 and BB-02; `products/test_storefront.py`, `orders/test_integration.py`. |
| US-02 | As a customer, I want to add items to my shopping cart so I can purchase them together. | Must | Done | [#26](https://github.com/M7mdKurd/EcommerceSE-PR/pull/26), [#36](https://github.com/M7mdKurd/EcommerceSE-PR/pull/36), [#41](https://github.com/M7mdKurd/EcommerceSE-PR/pull/41) | Bag counter, disabled out-of-stock button, shared quantity validation and database uniqueness. BB-03 and BB-04; `cart/test_services.py`, `cart/tests.py`. |
| US-03 | As a customer, I want to check out my order so I can buy the selected items. | Must | Done | [#30](https://github.com/M7mdKurd/EcommerceSE-PR/pull/30), [#39](https://github.com/M7mdKurd/EcommerceSE-PR/pull/39) | Shipping form, order confirmation number and field validation for invalid simulated payment. No real payment processing. `orders/test_checkout.py`, `orders/test_payment_validation.py`. |
| US-04 | As a staff member, I want to update product stock quantities so the catalog reflects physical inventory. | Must | Partly done | [#33](https://github.com/M7mdKurd/EcommerceSE-PR/pull/33), [#37](https://github.com/M7mdKurd/EcommerceSE-PR/pull/37) | Inventory page and product API show the exact updated quantity; the public storefront shows in/out-of-stock availability, not the exact number (e.g. 50) specified by the original criterion. Negative stock rejected. BB-09 and BB-10; `products/test_inventory.py`, `products/test_inventory_validation.py`. |
| US-05 | As a staff member, I want to update an order status so customers know when it is shipped. | Must | Partly done | [#31](https://github.com/M7mdKurd/EcommerceSE-PR/pull/31), [#32](https://github.com/M7mdKurd/EcommerceSE-PR/pull/32), [#36](https://github.com/M7mdKurd/EcommerceSE-PR/pull/36), [#38](https://github.com/M7mdKurd/EcommerceSE-PR/pull/38) | Status updates, customer in-app notifications and invalid-transition rejection are implemented. The original criterion permits Pending to Shipped directly, but the actual implementation requires Confirmed and Processing first, consistent with Part A's state machine. BB-07 and BB-08; `orders/test_status.py`, `orders/test_notification_privacy.py`. If the team and lecturer accept this documented criterion change, it may be classified Done against the revised lifecycle. |
| US-06 | As a manager, I want to view a daily sales dashboard so I can monitor store performance. | Should | Done | [#29](https://github.com/M7mdKurd/EcommerceSE-PR/pull/29) | Daily revenue and order count, zero for empty sales, seven-day chart. Revenue means non-cancelled simulated order value. `orders/test_dashboard.py`. |
| US-07 | As a manager, I want to see low-stock alerts so I can reorder items in time. | Should | Done | [#34](https://github.com/M7mdKurd/EcommerceSE-PR/pull/34), [#36](https://github.com/M7mdKurd/EcommerceSE-PR/pull/36) | Dashboard warning links to a dedicated low-stock list, quantities below 5 included, healthy message when no alerts exist. Regression defect #35 fixed. `products/test_stock_alerts.py`, `orders/test_integration.py`. |
| US-08 | As a customer, I want to view my past order history so I can track my previous purchases. | Must | Done | [#27](https://github.com/M7mdKurd/EcommerceSE-PR/pull/27), [#30](https://github.com/M7mdKurd/EcommerceSE-PR/pull/30) | Owner-scoped history, current status, empty-state message and preserved purchase prices. BB-05 and BB-06; `orders/test_history.py`, `orders/test_checkout.py`. |

**Strict original acceptance summary:** 6 Done, 2 Partly done, 0 Not started. All eight functional features exist; two have documented acceptance differences. Customer authentication was also implemented ([#28](https://github.com/M7mdKurd/EcommerceSE-PR/pull/28)); it supports the functional stories and NFR-03 rather than being a separate ninth story in the submitted backlog.

## 4. Non-functional requirements status

| ID | Part A requirement / priority | Status | Evidence and limitation |
|---|---|---|---|
| NFR-01 | 95% of searches within 2 seconds / Should | Not verified | Search functionality is tested; no representative latency benchmark or percentile measurement supplied. |
| NFR-02 | Checkout in under 2 minutes without training / Should | Not verified | Checkout is implemented and tested; no timed usability trial supplied. |
| NFR-03 | Password protection and authorized access / Must | Partly verified | Django password hashing and application-level staff/ownership checks are implemented and tested. Database-level access isolation and a full security audit are not established. The legacy token login path checks passwords directly rather than using the storefront authentication flow; inactive-account testing covers the storefront, not this token-issuance path. |
| NFR-04 | No plaintext payment details stored / Must | Done within simulation scope | Checkout accepts a demonstration code and stores order and delivery details, not card details or the code. Real gateway compliance is outside this implementation; no broad legal compliance claim is made. |
| NFR-05 | 99.9% uptime during peak shopping hours / Should | Not verified | The application was tested locally; no production uptime monitoring supplied. |

## 5. Evidence and verification notes

- The final automated test screenshot supplied by the team coordinator shows 115 tests run in 139.129 seconds with `OK` and no system-check issues. This establishes that recorded run, not independent authorship or ongoing production performance.
- Ten black-box cases have screenshots; the status-update screenshot shows the staff-side notification acknowledgement, and the negative-stock screenshot shows browser-side rejection. Customer-side notification and persisted stock are separately covered by automated tests. Record the exact observed results in the final testing table.
- The low-stock dashboard regression was documented as [issue #35](https://github.com/M7mdKurd/EcommerceSE-PR/issues/35) and resolved by PR #36.
- Updated design diagrams and their change table are in [docs/uml](uml/README.md), merged through PR #42.
- This evidence was prepared with AI assistance from the submitted report and repository source. The team must verify the explanations, acceptance differences and actual contributions before signing its report.

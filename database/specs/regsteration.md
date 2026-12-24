# Spec Document

## 1. Overview

Let new users create a Spendly account with their name, email and password.

This builds on the data layer and is required before login, profile and expense tracking.

---

## 2. Depends on

- Step 1: database setup (`users` table, `get_db()`)

---

## 3. Routes

| Method | Path | Behaviour | Access |
| --- | --- | --- | --- |
| GET | `/register` | Show the registration form | Public |
| POST | `/register` | Validate input and create the user | Public |

---

## 4. Database Schema

No changes. Uses the existing `users` table.

---

## 5. Functions to Implement (`database/db.py`)

### A. `get_user_by_email(email)`

- Returns the matching row, or `None`

### B. `create_user(name, email, password)`

- Hashes the password with `generate_password_hash`
- Inserts the user and returns the new `id`
- Lets `sqlite3.IntegrityError` propagate for a duplicate email
- Closes the connection in all cases

---

## 6. Changes to `app.py`

- Allow `GET` and `POST` on `/register`
- Import `request`, `redirect`, `url_for`, `sqlite3` and `create_user`
- On success, redirect to `/login`
- On failure, render `register.html` again with an `error` message

---

## 7. Form and Validation

| Field | Rules |
| --- | --- |
| name | Required, trimmed, up to 100 characters |
| email | Required, trimmed, lowercased, valid format, unique |
| password | Required, at least 8 characters |

- Validate on the server, even if the browser also validates
- Keep name and email filled in after an error
- Never refill the password

| Case | Message |
| --- | --- |
| Missing field | All fields are required. |
| Name too long | Name must be 100 characters or fewer. |
| Invalid email | Enter a valid email address. |
| Short password | Password must be at least 8 characters. |
| Duplicate email | An account with this email already exists. |

---

## 8. Files to Change

- `database/db.py`
- `app.py`
- `templates/register.html`

---

## 9. Files to Create

- None, if `register.html` already exists

---

## 10. Dependencies

- No new pip packages (`sqlite3`, `werkzeug.security`, Flask)

---

## 11. Rules for Implementation

- No ORMs
- Parameterized queries only
- Never store or log plain-text passwords
- Rely on the `UNIQUE` constraint to catch duplicate emails
- Template extends `base.html` and reuses the existing `auth-*`, `form-*` and `btn-submit` classes
- Use CSS variables, with no hard-coded colours

---

## 12. Out of Scope

- Login, logout and sessions
- Email verification and password reset
- CSRF protection (add before going live)

---

## 13. Definition of Done

- [ ] `/register` shows the form
- [ ] Valid input creates one user and redirects to `/login`
- [ ] Password is stored hashed
- [ ] Each invalid case shows its message
- [ ] Duplicate email is rejected, regardless of letter case
- [ ] Name and email stay filled after an error
- [ ] All queries are parameterized
- [ ] App starts without errors
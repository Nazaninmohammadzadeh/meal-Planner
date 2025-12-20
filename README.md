# Meal Planner Django Project

This is a Django-based web application for planning meals. Users can register, log in, manage their profiles, and browse meal details.

## Getting Started

These instructions will get you a copy of the project up and running on your local machine for development and testing purposes.

### Prerequisites

- Python 3.8+
- pip

### Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repository-url>
    cd mealPlanner
    ```

2.  **Create and activate a virtual environment:**

    - On Windows:
      ```bash
      python -m venv venv
      .\venv\Scripts\activate
      ```

    - On macOS/Linux:
      ```bash
      python3 -m venv venv
      source venv/bin/activate
      ```

3.  **Install the required dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Apply database migrations:**
    ```bash
    python manage.py migrate
    ```

5.  **Run the development server:**
    ```bash
    python manage.py runserver
    ```
    The application will be available at `http://127.0.0.1:8000/`.

## Running Tests

This project uses `pytest` for running tests. To run the test suite, execute the following command in the root directory:

```bash
pytest
```

## Features and Configuration

### Django Silk (Performance Profiling)

This project is configured with `django-silk` for performance profiling and inspection of requests/responses. It is disabled by default.

To enable Silk:

1.  Open the `mealPlanner/settings.py` file.
2.  Find the `MIDDLEWARE` list.
3.  Uncomment the `silk.middleware.SilkyMiddleware` line:

    ```python
    MIDDLEWARE = [
        "silk.middleware.SilkyMiddleware", # <-- Uncomment this line
        'debug_toolbar.middleware.DebugToolbarMiddleware',
        # ... other middleware
    ]
    ```

4.  Once enabled and after you have run the server and made some requests, you can view the profiling results by navigating to `/silk/` in your browser.

### Other Development Tools

-   **Django Debug Toolbar:** Provides detailed debugging information. Accessible on rendered Django pages.
-   **django-cprofile-middleware:** Profiles view performance. Profile data for views is saved to the `mealApp/cProfile/` directory. You can visualize these profiles using a tool like `snakeviz`.
    ```bash
    snakeviz mealApp/cProfile/view.prof
    ```

### Feature Flags

The project includes a simple feature flag system. For example, the `ENABLE_NEW_FEATURE` setting in `mealPlanner/settings.py` can be used to toggle features in templates or views.

import time


class RequestTimingMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.perf_counter()

        response = self.get_response(request)

        duration = time.perf_counter() - start_time
        duration_ms = duration * 1000

        print(
            f"[Middleware] {request.method} {request.path} | "
            f"Status: {response.status_code} | "
            f"Bajarilish vaqti: {duration:.4f} s ({duration_ms:.2f} ms)",
            flush=True,
        )

        return response


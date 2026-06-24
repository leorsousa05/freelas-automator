import functools
import inspect
import logging
import time

logger = logging.getLogger(__name__)


def timed(label: str | None = None, include_args: list[str] | None = None):
    def decorator(func):
        name = label or func.__name__
        is_async = inspect.iscoroutinefunction(func)

        def format_args(*args, **kwargs):
            if not include_args:
                return ""
            bound = inspect.signature(func).bind(*args, **kwargs)
            bound.apply_defaults()
            parts = []
            for arg_name in include_args:
                if arg_name in bound.arguments:
                    value = bound.arguments[arg_name]
                    parts.append(f"{arg_name}={value}")
            return ", ".join(parts)

        if is_async:

            @functools.wraps(func)
            async def async_wrapper(*args, **kwargs):
                args_str = format_args(*args, **kwargs)
                start = time.perf_counter()
                logger.info(
                    "[TIMER] START %s%s", name, f"({args_str})" if args_str else ""
                )
                try:
                    return await func(*args, **kwargs)
                finally:
                    elapsed = time.perf_counter() - start
                    logger.info("[TIMER] END %s %.3fs", name, elapsed)

            return async_wrapper

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            args_str = format_args(*args, **kwargs)
            start = time.perf_counter()
            logger.info(
                "[TIMER] START %s%s", name, f"({args_str})" if args_str else ""
            )
            try:
                return func(*args, **kwargs)
            finally:
                elapsed = time.perf_counter() - start
                logger.info("[TIMER] END %s %.3fs", name, elapsed)

        return sync_wrapper

    return decorator

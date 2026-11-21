from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version
from typing import TYPE_CHECKING, cast

from pydantic import JsonValue

if TYPE_CHECKING:
    from evals.fixtures import Workspace
    from evals.runner import Driver, DriverFactory

SUPPORTED_DRIVERS: tuple[str, ...] = ("codex", "antigravity")


def package_version(name: str) -> str | None:
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def validate_driver_name(driver: str) -> str:
    if driver not in SUPPORTED_DRIVERS:
        supported = ", ".join(SUPPORTED_DRIVERS)
        raise ValueError(f"Unsupported driver: {driver}. Choose from: {supported}.")
    return driver


def check_driver_available(driver: str) -> None:
    validate_driver_name(driver)
    if driver == "codex":
        if package_version("openai-codex") is None:
            raise ValueError(
                "Install Codex evaluation dependencies with uv sync --group eval."
            )
        return
    if driver == "antigravity":
        from evals.antigravity import find_antigravity_executable

        if find_antigravity_executable() is None:
            raise ValueError(
                "Antigravity executable not found. Set ANTIGRAVITY_EXECUTABLE "
                "or install agy / Antigravity."
            )
        return


def driver_metadata(driver: str) -> dict[str, str | None]:
    validate_driver_name(driver)
    if driver == "codex":
        return {
            "sdk": package_version("openai-codex"),
            "bundled_runtime": package_version("openai-codex-cli-bin"),
        }
    from evals.antigravity import find_antigravity_executable

    executable = find_antigravity_executable()
    return {
        "sdk": None,
        "bundled_runtime": str(executable) if executable is not None else None,
    }


def build_driver_factory(
    driver: str,
    *,
    read_only: bool = False,
    instructions: str | None = None,
    output_schema: dict[str, JsonValue] | None = None,
) -> DriverFactory:
    validate_driver_name(driver)
    if driver == "codex":

        def make_codex(
            workspace: Workspace,
            model: str,
            timeout: float,
            max_tokens: int,
        ) -> Driver:
            from evals.codex import CodexDriver

            return cast(
                "Driver",
                CodexDriver(
                    workspace,
                    model,
                    timeout,
                    max_tokens,
                    read_only=read_only,
                    instructions=instructions,
                    output_schema=output_schema,
                ),
            )

        return make_codex

    def make_antigravity(
        workspace: Workspace,
        model: str,
        timeout: float,
        max_tokens: int,
    ) -> Driver:
        from evals.antigravity import AntigravityDriver

        return AntigravityDriver(
            workspace,
            model,
            timeout,
            max_tokens,
            read_only=read_only,
            instructions=instructions,
            output_schema=output_schema,
        )

    return make_antigravity

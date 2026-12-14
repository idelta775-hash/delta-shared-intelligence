# Third-party components used

Dependencies are installed from their respective distributions, not vendored. Licenses below are based on installed distribution metadata and upstream projects. Review transitives and security advisories before production.

| Project | Installed version | License | Source |
|---|---|---|---|
| fastapi | 0.116.1 | MIT (classifier) | https://github.com/fastapi/fastapi |
| uvicorn | 0.35.0 | BSD-3-Clause | https://github.com/Kludex/uvicorn |
| pydantic | 2.13.4 | MIT | https://github.com/pydantic/pydantic |
| pytest | 9.1.1 | MIT | https://github.com/pytest-dev/pytest |
| httpx | 0.28.1 | BSD-3-Clause | https://github.com/encode/httpx |
| starlette | 0.47.3 | BSD-3-Clause | https://github.com/encode/starlette |
| pydantic-core | 2.46.4 | MIT | https://github.com/pydantic/pydantic-core |
| playwright | 1.61.0 | Apache-2.0 | https://github.com/microsoft/playwright-python |

SQLite is public domain: https://sqlite.org/copyright.html. FFmpeg is used as an external installed executable for video conversion, not redistributed. Codex and Meko are external services; the package contains no authentication files. MCP SDK, Promptfoo, LangGraph and PydanticAI were reviewed but not bundled or integrated. Project source licensing and public release require the owner to authorize them separately.

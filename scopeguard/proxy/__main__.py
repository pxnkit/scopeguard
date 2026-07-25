from __future__ import annotations

import argparse

import uvicorn

from scopeguard.config import load_config
from scopeguard.proxy.server import create_app


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local ScopeGuard proxy")
    parser.add_argument("--config", default="configs/proxy_local.yaml")
    args = parser.parse_args()
    config = load_config(args.config)
    uvicorn.run(create_app(config), host=config.host, port=config.port)


if __name__ == "__main__":
    main()


import json
import sys
from urllib.error import HTTPError
import translation


def main():
    cmd = sys.argv[1]
    if cmd == "load":
        print(json.dumps(translation.load()))
        return
    config = json.load(sys.stdin)
    for field in ("key", "url", "model", "language"):
        config[field] = config[field].strip()
    if cmd.startswith("poe-") or cmd == "openrouter-login":
        import poe_account

        print(json.dumps(poe_account.handle(cmd, config)))
        return
    if cmd == "models":
        import model_list

        try:
            names = model_list.fetch(config)
            print(
                json.dumps(names)
                if names
                else "No models returned. Enter a model ID manually."
            )
        except HTTPError as e:
            print(f"HTTP {e.code} · Check API key, URL and access to the model list.")
        except Exception:
            print(
                "Cannot fetch models. Check the connection or enter a model ID manually."
            )
        return
    try:
        if cmd == "save":
            translation.save(config)
        elif cmd == "test":
            print(translation.translate("Доброе утро!", config)[:250])
    except HTTPError as e:
        print(f"HTTP {e.code} · Check the server, model and API key.")
    except ValueError as e:
        print(str(e))
    except Exception:
        print(
            "Cannot save settings."
            if cmd == "save"
            else "Test failed. Check your connection and model."
        )


if __name__ == "__main__":
    main()

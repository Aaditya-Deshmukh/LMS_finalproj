from application import create_app

if __name__ == "__main__":
    try:
        app = create_app()
    except RuntimeError as error:
        raise SystemExit(str(error)) from None
    app.run(host="127.0.0.1", port=5000)

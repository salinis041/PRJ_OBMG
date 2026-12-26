from dotenv import load_dotenv

load_dotenv()

from data_proxy.app import create_app

app = create_app()

if __name__ == "__main__":
    print("Starting OBMG Data Proxy...")
    print("Server URL: http://127.0.0.1:5001")

    app.run(
        host="127.0.0.1",
        port=5001,
        debug=True,
        use_reloader=False
    )


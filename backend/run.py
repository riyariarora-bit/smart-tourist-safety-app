from app import create_app

app = create_app()

if __name__ == '__main__':
    # The 'db.create_all()' is now handled by your 'init-db' command.
    # This file's only job is to run the server.
    app.run(debug=True, port=5000)
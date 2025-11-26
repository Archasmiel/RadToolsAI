from app import create_app

if __name__ == "__main__":
    app = create_app()
    app.config['ENV'] = 'production'
    app.config['DEBUG'] = False
    app.run()
